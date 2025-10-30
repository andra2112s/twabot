# NOF1.AI Trading Agent

An autonomous cryptocurrency trading agent based on the nof1.ai Alpha Arena architecture. Uses LLMs (DeepSeek, Qwen) for zero-shot trading decisions on perpetual futures.

## Features

- **Zero-shot LLM trading**: No fine-tuning required
- **Multi-asset support**: BTC, ETH, SOL, BNB, DOGE, XRP
- **Risk management**: Built-in stop loss, profit targets, position sizing
- **Multiple LLM providers**: OpenAI (GPT-4), Anthropic (Claude), and DeepSeek
- **Technical indicators**: EMA, MACD, RSI, ATR, Volume, Open Interest
- **Performance tracking**: Sharpe ratio, returns, drawdown monitoring

## Installation

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

3. **Required API Keys**:
- OpenAI API key (for GPT-4) OR Anthropic API key (for Claude) OR DeepSeek API key
- Hyperliquid API credentials (optional for live trading)

## Configuration

Edit `.env` file:

```env
# LLM Provider (choose one)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
DEEPSEEK_API_KEY=sk-...

LLM_PROVIDER=deepseek  # Options: openai, anthropic, deepseek
LLM_MODEL=deepseek-chat  # or gpt-4-turbo-preview, claude-3-5-sonnet-20241022

# Trading Parameters
STARTING_CAPITAL=10000
MAX_LEVERAGE=20
DECISION_INTERVAL_SECONDS=180

# Risk Management
MAX_POSITION_SIZE_PCT=0.40
MIN_POSITION_SIZE_USD=500
MAX_DRAWDOWN_PCT=0.15
DAILY_LOSS_LIMIT_PCT=0.05
```

## Usage

### Test Mode (Mock Data)

Run the agent with simulated market data:

```bash
python main.py
```

This will:
- Generate mock market data for all assets
- Make 5 trading decisions
- Display performance metrics

### Live Trading

⚠️ **WARNING**: Live trading uses real money. Test thoroughly first!

1. Set up Hyperliquid API credentials in `.env`
2. Set `HYPERLIQUID_TESTNET=false` for mainnet
3. Run the agent

## Project Structure

```
nof/
├── main.py                 # Entry point
├── config.py              # Configuration management
├── trading_agent.py       # Main trading logic
├── market_data.py         # Market data & indicators
├── prompt_builder.py      # LLM prompt construction
├── llm_client.py          # LLM API integration
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## How It Works

1. **Market Data Collection**: Fetches price, volume, technical indicators
2. **Prompt Construction**: Builds System + User prompts per nof1.ai spec
3. **LLM Decision**: Queries LLM for trading decision (JSON output)
4. **Validation**: Validates decision format and risk parameters
5. **Execution**: Executes trade with position sizing and risk management
6. **Monitoring**: Tracks performance, checks stop loss/profit targets

## System Prompt Architecture

Based on nof1.ai Alpha Arena reverse-engineered prompts:

- **Role Definition**: Autonomous trading agent identity
- **Environment Specs**: Market parameters, leverage, fees
- **Action Space**: buy_to_enter, sell_to_enter, hold, close
- **Risk Protocol**: Mandatory profit targets, stop losses, confidence scores
- **Output Format**: Structured JSON with validation rules
- **Data Interpretation**: Technical indicator guidelines
- **Trading Philosophy**: Capital preservation, discipline, quality over quantity

## User Prompt Structure

Dynamic prompt with:
- Real-time market snapshots (current price, indicators)
- Intraday series (3-minute intervals, oldest → newest)
- Longer-term context (4-hour timeframe)
- Perpetual futures metrics (funding rate, open interest)
- Account information (cash, positions, PnL, Sharpe ratio)

## Risk Management

Built-in safeguards:
- **Position sizing**: Based on confidence and leverage limits
- **Stop losses**: Mandatory for every trade
- **Profit targets**: Minimum 2:1 reward-to-risk
- **Max drawdown**: Circuit breaker at 15% loss from peak
- **Daily loss limit**: Stops trading at 5% daily loss
- **Diversification**: Max 40% in single position

## Testing

Run a quick test:

```bash
python main.py
```

Expected output:
- 5 decision cycles
- Market data for 6 assets
- LLM trading decisions
- Position management
- Final performance stats

## Model-Specific Optimization

### GPT-4
- Tends to be conservative
- May need encouragement to take calculated risks

### Claude
- Highly risk-aware
- May prefer holding cash
- Excellent at following structured output

### DeepSeek
- Cost-effective option
- Good at technical analysis
- Strong reasoning capabilities
- Compatible with OpenAI API format

### Customization

Edit `prompt_builder.py` to add model-specific instructions:

```python
# For GPT-4
"Don't be overly cautious; calculated risks are necessary for returns."

# For Claude
"Balance safety with opportunity; holding cash has opportunity cost."
```

## Performance Metrics

Tracked metrics:
- **Total Return**: Percentage gain/loss
- **Sharpe Ratio**: Risk-adjusted performance
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Average PnL**: Mean profit/loss per trade

## Limitations

Current version limitations:
- **Mock data**: Uses simulated market data (no real Hyperliquid integration yet)
- **Stateless**: No memory between decisions
- **No news**: Pure technical analysis only
- **Market orders only**: No limit order support
- **Single timeframe**: 3-minute decisions

## Future Enhancements

Planned features:
- Real Hyperliquid API integration
- Memory mechanism (recent trade history)
- Multi-agent collaboration (analyst + trader + risk)
- News sentiment integration
- Backtesting framework
- Web dashboard for monitoring

## Troubleshooting

### "OpenAI API key not configured"
- Add your API key to `.env` file
- Ensure `.env` is in the same directory as `main.py`

### "Failed to parse JSON from response"
- LLM may not be following JSON format
- Try adding `response_format={"type": "json_object"}` for OpenAI
- Check `llm_client.py` for parsing logic

### "Insufficient cash"
- Reduce position sizes
- Lower leverage settings
- Increase starting capital in config

## Safety Notes

⚠️ **IMPORTANT**:
- This is experimental software
- Test thoroughly before live trading
- Start with small capital
- Monitor closely
- Use stop losses
- Never risk more than you can afford to lose

## License

MIT License - See LICENSE file

## Credits

Based on nof1.ai Alpha Arena prompt engineering architecture.

## Support

For issues or questions:
- Check logs in `logs/` directory
- Review prompt outputs
- Validate API keys and configuration
- Test with mock data first

---

**Disclaimer**: This software is for educational purposes. Trading cryptocurrencies involves substantial risk. Past performance does not guarantee future results.
