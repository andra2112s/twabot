# Testing Guide

## Quick Start

The trading agent has been fully tested and is ready to use. Follow these steps:

### 1. Run Comprehensive Tests

```bash
python test_comprehensive.py
```

This runs 6 test suites:
- ✅ Market Data Provider
- ✅ Prompt Builder
- ✅ LLM Decision Validation
- ✅ Technical Indicators
- ✅ Position Sizing & Risk Management
- ✅ Configuration

**Expected Result**: All 6 tests should pass.

### 2. Run Mock Trading Simulation

```bash
python test_mock.py
```

This simulates 5 trading cycles with mock LLM responses (no API key required).

**What it tests**:
- Market data generation
- Prompt construction
- Decision execution
- Position management
- Risk management (stop loss, profit targets)
- Performance tracking (Sharpe ratio, returns)

**Expected Output**:
```
================================================================================
FINAL TRADING STATISTICS
================================================================================
Starting Capital: $10,000.00
Final Account Value: $9,xxx.xx
Total Return: -x.xx%
Sharpe Ratio: x.xx
Peak Value: $10,000.00
Max Drawdown: x.xx%
Open Positions: 0-1
================================================================================
```

### 3. Run with Real LLM (Optional)

**Prerequisites**:
1. Add your API key to `.env`:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   # OR
   ANTHROPIC_API_KEY=your-key-here
   ```

2. Run the agent:
   ```bash
   python main.py
   ```

**What happens**:
- Fetches real market data (currently mock)
- Queries your chosen LLM for trading decisions
- Executes trades with risk management
- Runs for 5 cycles then stops

## Test Results

### ✅ Test 1: Market Data Provider
- Generates realistic price data with volatility
- Calculates EMA, MACD, RSI, ATR correctly
- Provides multi-timeframe data (3-min and 4-hour)
- Includes funding rate and open interest

### ✅ Test 2: Prompt Builder
- System prompt: 9,500 characters
- User prompt: ~4,000 characters
- Includes all required sections per nof1.ai spec
- Properly formats market data and account info

### ✅ Test 3: LLM Decision Validation
- Accepts valid JSON decisions
- Rejects missing fields
- Validates signal types (buy_to_enter, sell_to_enter, hold, close)
- Validates confidence range (0-1)
- Validates leverage range (1-20)

### ✅ Test 4: Technical Indicators
- EMA calculation: Working
- RSI calculation: Working (0-100 range)
- MACD calculation: Working
- ATR calculation: Working

### ✅ Test 5: Position Sizing & Risk Management
- Position size calculation: Correct
- Leverage application: Correct
- Risk calculation: < 5% per trade
- Stop loss enforcement: Working
- Profit target enforcement: Working

### ✅ Test 6: Configuration
- Environment variables loaded correctly
- Trading parameters validated
- Risk limits configured properly

## Known Behaviors

### Mock Test Observations

1. **Position Opening**: Successfully opens positions when conditions are met
2. **Risk Management**: Triggers daily loss limit at 5% loss
3. **Position Sizing**: Validates against 40% max position size
4. **PnL Tracking**: Correctly calculates unrealized PnL
5. **Sharpe Ratio**: Calculates from returns history

### Expected Warnings

These warnings are normal and indicate proper risk management:

```
WARNING | Position size exceeds 40% of account
WARNING | Daily loss limit breached: x.xx%
WARNING | Risk limits breached, skipping new trades
WARNING | No position to close for [COIN]
```

## Troubleshooting

### Issue: "Failed to parse JSON from response"
**Solution**: 
- LLM may not be following JSON format
- Check `llm_client.py` for parsing logic
- Try different model (GPT-4 vs Claude)

### Issue: "Insufficient cash"
**Solution**:
- Reduce position sizes in mock decisions
- Lower leverage settings
- Increase starting capital in `.env`

### Issue: "Position size exceeds 40% of account"
**Solution**:
- This is a safety feature
- Reduce quantity in trading decision
- Adjust `MAX_POSITION_SIZE_PCT` in `.env` (not recommended)

### Issue: "Daily loss limit breached"
**Solution**:
- This is a circuit breaker (good!)
- Agent stops trading to prevent further losses
- Adjust `DAILY_LOSS_LIMIT_PCT` in `.env` if needed

## Performance Metrics Explained

### Sharpe Ratio
- **< 0**: Losing money on average
- **0-1**: Positive but volatile returns
- **1-2**: Good risk-adjusted performance
- **> 2**: Excellent performance

### Max Drawdown
- Maximum peak-to-trough decline
- Lower is better
- Circuit breaker at 15% (configurable)

### Return %
- Total return since start
- Calculated as: (Final Value - Starting Capital) / Starting Capital

## Next Steps

1. ✅ All tests passed
2. ✅ Mock simulation working
3. 🔄 Add your API key to `.env`
4. 🔄 Run `python main.py` for live LLM trading
5. 🔄 Monitor logs in `logs/` directory
6. 🔄 Adjust parameters in `.env` as needed

## Safety Checklist

Before live trading:
- [ ] Tested with mock data
- [ ] Reviewed all risk parameters
- [ ] Set appropriate position sizes
- [ ] Configured stop losses
- [ ] Set daily loss limits
- [ ] Tested with small capital first
- [ ] Monitored for several cycles
- [ ] Reviewed log outputs

## Files Generated During Testing

- `logs/trading_YYYY-MM-DD.log` - Detailed trading logs
- `.env` - Configuration (keep private!)

## Support

If you encounter issues:
1. Check logs in `logs/` directory
2. Review test output carefully
3. Verify API keys in `.env`
4. Run `python test_comprehensive.py` to isolate issues

---

**Status**: ✅ All systems operational and tested
**Last Updated**: 2025-10-29
