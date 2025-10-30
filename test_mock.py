"""Test script with mock LLM responses (no API keys needed)."""
import sys
import json
from loguru import logger
from typing import Dict, Optional

from config import config
from market_data import MarketDataProvider
from prompt_builder import PromptBuilder
from trading_agent import TradingAgent


class MockLLMClient:
    """Mock LLM client for testing without API keys."""
    
    def __init__(self):
        self.decision_count = 0
        logger.info("Initialized Mock LLM client (no API calls)")
    
    def query(self, system_prompt: str, user_prompt: str) -> Optional[Dict]:
        """Return a mock trading decision."""
        self.decision_count += 1
        
        # Parse current prices from user prompt
        import re
        btc_match = re.search(r'BTC.*?current_price = ([\d.]+)', user_prompt, re.DOTALL)
        eth_match = re.search(r'ETH.*?current_price = ([\d.]+)', user_prompt, re.DOTALL)
        
        btc_price = float(btc_match.group(1)) if btc_match else 100000.0
        eth_price = float(eth_match.group(1)) if eth_match else 3500.0
        
        # Alternate between different strategies
        decisions = [
            {
                "signal": "buy_to_enter",
                "coin": "BTC",
                "quantity": 0.02,  # Smaller position: $2000 notional at 100k BTC
                "leverage": 2,
                "profit_target": btc_price * 1.02,
                "stop_loss": btc_price * 0.99,
                "invalidation_condition": "BTC breaks below $99,000",
                "confidence": 0.65,
                "risk_usd": 40.0,
                "justification": "BTC showing bullish momentum with RSI in neutral zone and price above EMA20. Positive funding rate indicates market confidence."
            },
            {
                "signal": "hold",
                "coin": "BTC",
                "quantity": 0.0,
                "leverage": 1,
                "profit_target": 0.0,
                "stop_loss": 0.0,
                "invalidation_condition": "N/A",
                "confidence": 0.5,
                "risk_usd": 0.0,
                "justification": "Waiting for clearer market signals. Current positions performing as expected."
            },
            {
                "signal": "sell_to_enter",
                "coin": "ETH",
                "quantity": 1.5,
                "leverage": 2,
                "profit_target": eth_price * 0.98,
                "stop_loss": eth_price * 1.015,
                "invalidation_condition": "ETH breaks above $3,600",
                "confidence": 0.55,
                "risk_usd": 105.0,
                "justification": "ETH showing bearish divergence on MACD. RSI approaching overbought. Short-term correction expected."
            },
            {
                "signal": "close",
                "coin": "BTC",
                "quantity": 0.0,
                "leverage": 1,
                "profit_target": 0.0,
                "stop_loss": 0.0,
                "invalidation_condition": "N/A",
                "confidence": 0.7,
                "risk_usd": 0.0,
                "justification": "Profit target reached. Taking profits and waiting for next setup."
            }
        ]
        
        decision = decisions[self.decision_count % len(decisions)]
        logger.info(f"Mock LLM decision #{self.decision_count}: {decision['signal']} {decision['coin']}")
        
        return decision
    
    def validate_decision(self, decision: Dict) -> bool:
        """Validate decision format."""
        required_fields = [
            'signal', 'coin', 'quantity', 'leverage',
            'profit_target', 'stop_loss', 'invalidation_condition',
            'confidence', 'risk_usd', 'justification'
        ]
        
        for field in required_fields:
            if field not in decision:
                logger.error(f"Missing required field: {field}")
                return False
        
        return True


def setup_logging():
    """Configure logging."""
    logger.remove()
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO"
    )


def main():
    """Run mock test."""
    setup_logging()
    
    logger.info("=" * 80)
    logger.info("NOF1.AI TRADING AGENT - MOCK TEST MODE")
    logger.info("=" * 80)
    logger.info("Using mock LLM responses (no API keys required)")
    logger.info("=" * 80)
    
    # Create agent with mock LLM
    agent = TradingAgent()
    agent.llm_client = MockLLMClient()
    
    # Run 5 decision cycles
    logger.info("Starting 5 decision cycles...")
    
    for cycle in range(5):
        logger.info(f"\n{'='*80}")
        logger.info(f"CYCLE {cycle + 1}/5")
        logger.info(f"{'='*80}")
        
        try:
            agent.run_decision_cycle()
        except Exception as e:
            logger.error(f"Error in cycle {cycle + 1}: {e}", exc_info=True)
        
        if cycle < 4:
            logger.info("Waiting 2 seconds before next cycle...")
            import time
            time.sleep(2)
    
    # Print final stats
    agent.print_final_stats()
    
    logger.info("\n" + "=" * 80)
    logger.info("MOCK TEST COMPLETED SUCCESSFULLY!")
    logger.info("=" * 80)
    logger.info("Next steps:")
    logger.info("1. Add your OpenAI or Anthropic API key to .env file")
    logger.info("2. Run: python main.py")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
