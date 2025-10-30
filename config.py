"""Configuration management for the trading agent."""
import os
from typing import Literal
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class APIConfig(BaseModel):
    """API credentials configuration."""
    deepseek_api_key: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", ""))
    qwen_api_key: str = Field(default_factory=lambda: os.getenv("QWEN_API_KEY", ""))
    hyperliquid_api_key: str = Field(default_factory=lambda: os.getenv("HYPERLIQUID_API_KEY", ""))
    hyperliquid_secret: str = Field(default_factory=lambda: os.getenv("HYPERLIQUID_SECRET", ""))
    hyperliquid_testnet: bool = Field(default_factory=lambda: os.getenv("HYPERLIQUID_TESTNET", "true").lower() == "true")


class TradingConfig(BaseModel):
    """Trading parameters configuration."""
    starting_capital: float = Field(default_factory=lambda: float(os.getenv("STARTING_CAPITAL", "10000")))
    max_leverage: int = Field(default_factory=lambda: int(os.getenv("MAX_LEVERAGE", "20")))
    decision_interval_seconds: int = Field(default_factory=lambda: int(os.getenv("DECISION_INTERVAL_SECONDS", "180")))
    
    # Asset universe
    assets: list[str] = ["BTC", "ETH", "SOL", "BNB", "DOGE", "XRP"]
    
    # Risk management
    max_position_size_pct: float = Field(default_factory=lambda: float(os.getenv("MAX_POSITION_SIZE_PCT", "0.40")))
    min_position_size_usd: float = Field(default_factory=lambda: float(os.getenv("MIN_POSITION_SIZE_USD", "500")))
    max_drawdown_pct: float = Field(default_factory=lambda: float(os.getenv("MAX_DRAWDOWN_PCT", "0.15")))
    daily_loss_limit_pct: float = Field(default_factory=lambda: float(os.getenv("DAILY_LOSS_LIMIT_PCT", "0.05")))


class LLMConfig(BaseModel):
    """LLM provider configuration."""
    provider: Literal["deepseek", "qwen"] = Field(default_factory=lambda: os.getenv("LLM_PROVIDER", "deepseek"))
    model: str = Field(default_factory=lambda: os.getenv("LLM_MODEL", "deepseek-chat"))
    temperature: float = 0.7
    max_tokens: int = 2000


class Config(BaseModel):
    """Main configuration container."""
    api: APIConfig = Field(default_factory=APIConfig)
    trading: TradingConfig = Field(default_factory=TradingConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


# Global config instance
config = Config()
