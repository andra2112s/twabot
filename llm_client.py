"""LLM client for querying trading decisions."""
import json
import re
from typing import Dict, Optional
from loguru import logger
import httpx

from config import config


class LLMClient:
    """Client for interacting with LLM providers (DeepSeek, Qwen)."""

    def __init__(self):
        """Initialize LLM client based on configuration."""
        self.provider = config.llm.provider
        self.model = config.llm.model

        # Base URLs (OpenAI-compatible)
        self._endpoints = {
            "deepseek": "https://api.deepseek.com/v1/chat/completions",
            # Qwen via DashScope compatible-mode
            "qwen": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        }

        if self.provider not in self._endpoints:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

        logger.info(f"Initialized LLM client: {self.provider} / {self.model}")
    
    def query(self, system_prompt: str, user_prompt: str) -> Optional[Dict]:
        """
        Query the LLM and parse the JSON response.
        
        Args:
            system_prompt: System instructions
            user_prompt: User query with market data
            
        Returns:
            Parsed trading decision as dictionary, or None if parsing fails
        """
        try:
            if self.provider == "deepseek":
                response = self._query_deepseek(system_prompt, user_prompt)
            elif self.provider == "qwen":
                response = self._query_qwen(system_prompt, user_prompt)
            else:
                logger.error(f"Unknown provider: {self.provider}")
                return None
            
            # Parse JSON from response
            decision = self._parse_json_response(response)
            
            if decision:
                logger.info(f"LLM decision: {decision.get('signal')} {decision.get('coin')} @ {decision.get('confidence', 0):.2f} confidence")
            
            return decision
            
        except Exception as e:
            logger.error(f"Error querying LLM: {e}")
            return None
    
    def _query_deepseek(self, system_prompt: str, user_prompt: str) -> str:
        """Query DeepSeek API (OpenAI-compatible)."""
        try:
            headers = {
                "Authorization": f"Bearer {config.api.deepseek_api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": config.llm.temperature,
                "max_tokens": config.llm.max_tokens,
                "response_format": {"type": "json_object"},
            }
            with httpx.Client(timeout=60) as client:
                resp = client.post(self._endpoints["deepseek"], headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            raise

    def _query_qwen(self, system_prompt: str, user_prompt: str) -> str:
        """Query Qwen via DashScope compatible-mode (OpenAI-compatible)."""
        try:
            headers = {
                "Authorization": f"Bearer {config.api.qwen_api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": config.llm.temperature,
                "max_tokens": config.llm.max_tokens,
                "response_format": {"type": "json_object"},
            }
            with httpx.Client(timeout=60) as client:
                resp = client.post(self._endpoints["qwen"], headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Qwen API error: {e}")
            raise
    
    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """
        Parse JSON from LLM response.
        Handles cases where JSON is wrapped in markdown code blocks.
        """
        try:
            # Try direct JSON parse first
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        matches = re.findall(json_pattern, response, re.DOTALL)
        
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass
        
        # Try to find any JSON object in the response
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        matches = re.findall(json_pattern, response, re.DOTALL)
        
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue
        
        logger.error(f"Failed to parse JSON from response: {response[:200]}...")
        return None
    
    def validate_decision(self, decision: Dict) -> bool:
        """
        Validate that the decision contains all required fields.
        
        Args:
            decision: Trading decision dictionary
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = [
            'signal', 'coin', 'quantity', 'leverage',
            'profit_target', 'stop_loss', 'invalidation_condition',
            'confidence', 'risk_usd', 'justification'
        ]
        
        for field in required_fields:
            if field not in decision:
                logger.error(f"Missing required field: {field}")
                return False
        
        # Validate signal
        if decision['signal'] not in ['buy_to_enter', 'sell_to_enter', 'hold', 'close']:
            logger.error(f"Invalid signal: {decision['signal']}")
            return False
        
        # Validate coin
        if decision['coin'] not in ['BTC', 'ETH', 'SOL', 'BNB', 'DOGE', 'XRP']:
            logger.error(f"Invalid coin: {decision['coin']}")
            return False
        
        # Validate numeric fields
        try:
            float(decision['quantity'])
            int(decision['leverage'])
            float(decision['profit_target'])
            float(decision['stop_loss'])
            float(decision['confidence'])
            float(decision['risk_usd'])
        except (ValueError, TypeError) as e:
            logger.error(f"Invalid numeric field: {e}")
            return False
        
        # Validate confidence range
        if not 0 <= decision['confidence'] <= 1:
            logger.error(f"Confidence out of range: {decision['confidence']}")
            return False
        
        # Validate leverage range
        if not 1 <= decision['leverage'] <= 20:
            logger.error(f"Leverage out of range: {decision['leverage']}")
            return False
        
        return True
