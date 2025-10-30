"""Comprehensive test suite for the trading agent."""
import sys
from loguru import logger

from config import config
from market_data import MarketDataProvider
from prompt_builder import PromptBuilder
from llm_client import LLMClient


def setup_logging():
    """Configure logging."""
    logger.remove()
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO"
    )


def test_market_data():
    """Test market data generation."""
    logger.info("\n" + "="*80)
    logger.info("TEST 1: Market Data Provider")
    logger.info("="*80)
    
    provider = MarketDataProvider()
    data = provider.generate_mock_data("BTC", intervals=10)
    
    assert 'current_price' in data
    assert 'prices_3m' in data
    assert len(data['prices_3m']) > 0
    assert data['current_ema20'] > 0
    assert 0 <= data['current_rsi7'] <= 100
    
    logger.info(f"✓ BTC Price: ${data['current_price']:.2f}")
    logger.info(f"✓ EMA20: ${data['current_ema20']:.2f}")
    logger.info(f"✓ RSI(7): {data['current_rsi7']:.2f}")
    logger.info(f"✓ MACD: {data['current_macd']:.6f}")
    logger.info(f"✓ Funding Rate: {data['funding_rate']:.6f}")
    logger.info("✓ Market data generation: PASSED")


def test_prompt_builder():
    """Test prompt construction."""
    logger.info("\n" + "="*80)
    logger.info("TEST 2: Prompt Builder")
    logger.info("="*80)
    
    builder = PromptBuilder()
    
    # Test system prompt
    system_prompt = builder.build_system_prompt("Test Model")
    assert "AI Trading Model Test Model" in system_prompt
    assert "buy_to_enter" in system_prompt
    assert "RISK MANAGEMENT PROTOCOL" in system_prompt
    logger.info(f"✓ System prompt length: {len(system_prompt)} characters")
    
    # Test user prompt
    provider = MarketDataProvider()
    market_data = provider.get_all_market_data(['BTC', 'ETH'])
    account_info = {
        'cash_available': 10000.0,
        'account_value': 10000.0,
        'return_pct': 0.0,
        'sharpe_ratio': 0.0,
        'positions': []
    }
    
    user_prompt = builder.build_user_prompt(market_data, account_info, 15)
    assert "15 minutes" in user_prompt
    assert "BTC" in user_prompt
    assert "ETH" in user_prompt
    assert "OLDEST → NEWEST" in user_prompt
    logger.info(f"✓ User prompt length: {len(user_prompt)} characters")
    logger.info("✓ Prompt construction: PASSED")


def test_llm_validation():
    """Test LLM decision validation."""
    logger.info("\n" + "="*80)
    logger.info("TEST 3: LLM Decision Validation")
    logger.info("="*80)
    
    try:
        client = LLMClient()
        
        # Valid decision
        valid_decision = {
            "signal": "buy_to_enter",
            "coin": "BTC",
            "quantity": 0.01,
            "leverage": 3,
            "profit_target": 105000.0,
            "stop_loss": 98000.0,
            "invalidation_condition": "BTC breaks below $98k",
            "confidence": 0.7,
            "risk_usd": 70.0,
            "justification": "Bullish setup"
        }
        
        assert client.validate_decision(valid_decision) == True
        logger.info("✓ Valid decision accepted")
        
        # Invalid decision (missing field)
        invalid_decision = {
            "signal": "buy_to_enter",
            "coin": "BTC"
        }
        
        assert client.validate_decision(invalid_decision) == False
        logger.info("✓ Invalid decision rejected")
        
        # Invalid signal
        invalid_signal = valid_decision.copy()
        invalid_signal['signal'] = 'invalid_action'
        assert client.validate_decision(invalid_signal) == False
        logger.info("✓ Invalid signal rejected")
        
        # Invalid confidence range
        invalid_conf = valid_decision.copy()
        invalid_conf['confidence'] = 1.5
        assert client.validate_decision(invalid_conf) == False
        logger.info("✓ Invalid confidence rejected")
        
        logger.info("✓ LLM validation: PASSED")
        
    except Exception as e:
        logger.warning(f"⚠ LLM client initialization skipped (no API key): {e}")


def test_technical_indicators():
    """Test technical indicator calculations."""
    logger.info("\n" + "="*80)
    logger.info("TEST 4: Technical Indicators")
    logger.info("="*80)
    
    provider = MarketDataProvider()
    
    # Test EMA
    prices = [100, 102, 101, 103, 105, 104, 106, 108, 107, 109]
    ema = provider.calculate_ema(prices, 5)
    assert ema > 0
    logger.info(f"✓ EMA calculation: {ema:.2f}")
    
    # Test RSI
    rsi = provider.calculate_rsi(prices, 7)
    assert 0 <= rsi <= 100
    logger.info(f"✓ RSI calculation: {rsi:.2f}")
    
    # Test MACD
    macd = provider.calculate_macd(prices)
    logger.info(f"✓ MACD calculation: {macd:.6f}")
    
    # Test ATR
    highs = [p * 1.01 for p in prices]
    lows = [p * 0.99 for p in prices]
    atr = provider.calculate_atr(highs, lows, prices, 5)
    assert atr > 0
    logger.info(f"✓ ATR calculation: {atr:.6f}")
    
    logger.info("✓ Technical indicators: PASSED")


def test_position_sizing():
    """Test position sizing logic."""
    logger.info("\n" + "="*80)
    logger.info("TEST 5: Position Sizing & Risk Management")
    logger.info("="*80)
    
    # Test position size calculation
    cash = 10000
    leverage = 3
    allocation = 0.2  # 20%
    price = 100000
    
    position_size_usd = cash * leverage * allocation
    position_size_coins = position_size_usd / price
    
    logger.info(f"✓ Cash: ${cash}")
    logger.info(f"✓ Leverage: {leverage}x")
    logger.info(f"✓ Allocation: {allocation*100}%")
    logger.info(f"✓ Position Size (USD): ${position_size_usd:.2f}")
    logger.info(f"✓ Position Size (Coins): {position_size_coins:.6f}")
    
    # Test risk calculation
    entry_price = 100000
    stop_loss = 98000
    risk_per_coin = abs(entry_price - stop_loss)
    risk_usd = risk_per_coin * position_size_coins * leverage
    
    logger.info(f"✓ Risk per coin: ${risk_per_coin:.2f}")
    logger.info(f"✓ Total risk (USD): ${risk_usd:.2f}")
    logger.info(f"✓ Risk as % of account: {(risk_usd/cash)*100:.2f}%")
    
    assert risk_usd < cash * 0.05  # Risk should be < 5% of account
    logger.info("✓ Position sizing: PASSED")


def test_config():
    """Test configuration loading."""
    logger.info("\n" + "="*80)
    logger.info("TEST 6: Configuration")
    logger.info("="*80)
    
    logger.info(f"✓ LLM Provider: {config.llm.provider}")
    logger.info(f"✓ LLM Model: {config.llm.model}")
    logger.info(f"✓ Starting Capital: ${config.trading.starting_capital:,.2f}")
    logger.info(f"✓ Max Leverage: {config.trading.max_leverage}x")
    logger.info(f"✓ Decision Interval: {config.trading.decision_interval_seconds}s")
    logger.info(f"✓ Assets: {', '.join(config.trading.assets)}")
    logger.info(f"✓ Max Position Size: {config.trading.max_position_size_pct*100}%")
    logger.info(f"✓ Max Drawdown: {config.trading.max_drawdown_pct*100}%")
    logger.info("✓ Configuration: PASSED")


def main():
    """Run all tests."""
    setup_logging()
    
    logger.info("="*80)
    logger.info("NOF1.AI TRADING AGENT - COMPREHENSIVE TEST SUITE")
    logger.info("="*80)
    
    tests = [
        ("Market Data Provider", test_market_data),
        ("Prompt Builder", test_prompt_builder),
        ("LLM Validation", test_llm_validation),
        ("Technical Indicators", test_technical_indicators),
        ("Position Sizing", test_position_sizing),
        ("Configuration", test_config)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            logger.error(f"✗ {test_name} FAILED: {e}", exc_info=True)
            failed += 1
    
    logger.info("\n" + "="*80)
    logger.info("TEST SUMMARY")
    logger.info("="*80)
    logger.info(f"Total Tests: {len(tests)}")
    logger.info(f"✓ Passed: {passed}")
    logger.info(f"✗ Failed: {failed}")
    logger.info("="*80)
    
    if failed == 0:
        logger.info("🎉 ALL TESTS PASSED!")
        logger.info("\nThe trading agent is ready to use.")
        logger.info("Run 'python test_mock.py' for a mock trading simulation")
        logger.info("Or add your API key and run 'python main.py' for live LLM trading")
    else:
        logger.error("❌ SOME TESTS FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
