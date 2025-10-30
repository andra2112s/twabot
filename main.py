"""Main entry point for the trading agent."""
import sys
from loguru import logger

from config import config
from trading_agent import TradingAgent


def setup_logging():
    """Configure logging."""
    logger.remove()  # Remove default handler
    
    # Console logging
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=config.log_level
    )
    
    # File logging
    logger.add(
        "logs/trading_{time:YYYY-MM-DD}.log",
        rotation="1 day",
        retention="30 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
    )


def main():
    """Main function."""
    setup_logging()
    
    logger.info("=" * 80)
    logger.info("NOF1.AI TRADING AGENT")
    logger.info("=" * 80)
    logger.info(f"LLM Provider: {config.llm.provider}")
    logger.info(f"LLM Model: {config.llm.model}")
    logger.info(f"Starting Capital: ${config.trading.starting_capital:,.2f}")
    logger.info(f"Decision Interval: {config.trading.decision_interval_seconds}s")
    logger.info(f"Assets: {', '.join(config.trading.assets)}")
    logger.info("=" * 80)
    
    # Validate API keys (DeepSeek / Qwen only)
    if config.llm.provider == "deepseek" and not config.api.deepseek_api_key:
        logger.error("DeepSeek API key not configured. Please set DEEPSEEK_API_KEY in .env file")
        sys.exit(1)
    if config.llm.provider == "qwen" and not config.api.qwen_api_key:
        logger.error("Qwen API key not configured. Please set QWEN_API_KEY in .env file")
        sys.exit(1)
    
    # Create and run trading agent
    agent = TradingAgent()
    
    # Run for 5 cycles in test mode
    agent.run(num_cycles=5)


if __name__ == "__main__":
    main()
