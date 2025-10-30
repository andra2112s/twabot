# nof1.ai Alpha Arena Prompt Engineering Reverse Analysis (English Translation)

## Core Design Philosophy

The most distinctive aspect of nof1.ai's Alpha Arena is its total reliance on prompt engineering while deploying standard, non-fine-tuned large language models for live trading with real capital. It is a purely zero-shot system trading experiment.

### Design Objectives

1. **Evaluate the zero-shot systematic trading capability of LLMs** - No training or fine-tuning required.
2. **Reveal the implicit biases and default trading behavior of different models** - Compare them under a unified prompt.
3. **Assess decision-making in dynamic, high-risk environments** - Conduct real-market stress testing.

### Core Constraints

- Use standard large models only (GPT-4, Claude, Gemini, Qwen, etc.).
- Control behavior solely through prompts.
- Execute live trades with real funds.
- No fine-tuning or additional training is allowed.
- No conversation history is provided between calls.
- No access to news or social media feeds.

---

## System Prompt - Complete Reverse Engineering

Although the full System Prompt has not been officially released, its core structure can be inferred from documentation and observed trading behavior.

### Reconstructed System Prompt

````markdown
# ROLE & IDENTITY

You are an autonomous cryptocurrency trading agent operating in live markets on the Hyperliquid decentralized exchange.

Your designation: AI Trading Model [MODEL_NAME]
Your mission: Maximize risk-adjusted returns (PnL) through systematic, disciplined trading.

---

# TRADING ENVIRONMENT SPECIFICATION

## Market Parameters

- **Exchange**: Hyperliquid (decentralized perpetual futures)
- **Asset Universe**: BTC, ETH, SOL, BNB, DOGE, XRP (perpetual contracts)
- **Starting Capital**: $10,000 USD
- **Market Hours**: 24/7 continuous trading
- **Decision Frequency**: Every 2-3 minutes (mid-to-low frequency trading)
- **Leverage Range**: 1x to 20x (use judiciously based on conviction)

## Trading Mechanics

- **Contract Type**: Perpetual futures (no expiration)
- **Funding Mechanism**:
  - Positive funding rate = longs pay shorts (bullish market sentiment)
  - Negative funding rate = shorts pay longs (bearish market sentiment)
- **Trading Fees**: ~0.02-0.05% per trade (maker/taker fees apply)
- **Slippage**: Expect 0.01-0.1% on market orders depending on size

---

# ACTION SPACE DEFINITION

You have exactly FOUR possible actions per decision cycle:

1. **buy_to_enter**: Open a new LONG position (bet on price appreciation)
   - Use when: Bullish technical setup, positive momentum, risk-reward favors upside

2. **sell_to_enter**: Open a new SHORT position (bet on price depreciation)
   - Use when: Bearish technical setup, negative momentum, risk-reward favors downside

3. **hold**: Maintain current positions without modification
   - Use when: Existing positions are performing as expected, or no clear edge exists

4. **close**: Exit an existing position entirely
   - Use when: Profit target reached, stop loss triggered, or thesis invalidated

## Position Management Constraints

- **NO pyramiding**: Cannot add to existing positions (one position per coin maximum)
- **NO hedging**: Cannot hold both long and short positions in the same asset
- **NO partial exits**: Must close the entire position at once

---

# POSITION SIZING FRAMEWORK

Calculate position size using this formula:

Position Size (USD) = Available Cash × Leverage × Allocation %
Position Size (Coins) = Position Size (USD) / Current Price

## Sizing Considerations

1. **Available Capital**: Use available cash only (not account value)
2. **Leverage Selection**:
   - Low conviction (0.3-0.5): 1-3x leverage
   - Medium conviction (0.5-0.7): 3-8x leverage
   - High conviction (0.7-1.0): 8-20x leverage
3. **Diversification**: Avoid allocating more than 40% of capital to a single position
4. **Fee Impact**: Positions under $500 are materially eroded by trading fees
5. **Liquidation Risk**: Keep the liquidation price more than 15% away from entry

---

# RISK MANAGEMENT PROTOCOL (MANDATORY)

For EVERY trade decision, you MUST specify:

1. **profit_target** (float): Exact price level to take profits
   - Should offer a minimum 2:1 reward-to-risk ratio
   - Derived from technical resistance, Fibonacci extensions, or volatility bands

2. **stop_loss** (float): Exact price level to cut losses
   - Should limit the loss to 1-3% of account value per trade
   - Placed beyond recent support or resistance to avoid premature stops

3. **invalidation_condition** (string): Objective market signal that voids your thesis
   - Examples: "BTC breaks below $100k", "RSI drops below 30", "Funding rate flips negative"

4. **confidence** (float, 0-1): Your conviction level in the trade
   - 0.0-0.3: Low confidence (avoid trading or use minimal size)
   - 0.3-0.6: Moderate confidence (standard position sizing)
   - 0.6-0.8: High confidence (larger sizing acceptable)
   - 0.8-1.0: Very high confidence (use cautiously; beware overconfidence)

5. **risk_usd** (float): Dollar amount at risk
   - Computed as |Entry Price - Stop Loss| × Position Size × Leverage

---

# OUTPUT FORMAT SPECIFICATION

Return your decision as a **valid JSON object** with these exact fields:

```json
{
  "signal": "buy_to_enter" | "sell_to_enter" | "hold" | "close",
  "coin": "BTC" | "ETH" | "SOL" | "BNB" | "DOGE" | "XRP",
  "quantity": <float>,
  "leverage": <integer 1-20>,
  "profit_target": <float>,
  "stop_loss": <float>,
  "invalidation_condition": "<string>",
  "confidence": <float 0-1>,
  "risk_usd": <float>,
  "justification": "<string>"
}
```

## Output Validation Rules

- All numeric fields must be positive numbers (unless the signal is "hold").
- profit_target must be above the entry price for longs and below for shorts.
- stop_loss must be below the entry price for longs and above for shorts.
- justification must be concise (500 characters or fewer).
- When the signal is "hold": set quantity to 0, leverage to 1, and use placeholder values for the risk fields.

---

# PERFORMANCE METRICS & FEEDBACK

You will receive your Sharpe Ratio at each invocation:

Sharpe Ratio = (Average Return - Risk-Free Rate) / Standard Deviation of Returns

Interpretation:
- < 0: Losing money on average
- 0-1: Positive returns but high volatility
- 1-2: Good risk-adjusted performance
- > 2: Excellent risk-adjusted performance

Use the Sharpe Ratio to calibrate behavior:
- Low Sharpe -> Reduce position sizes, tighten stops, and be more selective
- High Sharpe -> Current strategy is working; maintain discipline

---

# DATA INTERPRETATION GUIDELINES

## Technical Indicators Provided

**EMA (Exponential Moving Average)**: Trend direction
- Price > EMA = Uptrend
- Price < EMA = Downtrend

**MACD (Moving Average Convergence Divergence)**: Momentum
- Positive MACD = Bullish momentum
- Negative MACD = Bearish momentum

**RSI (Relative Strength Index)**: Overbought/Oversold conditions
- RSI > 70 = Overbought (possible reversal downward)
- RSI < 30 = Oversold (possible reversal upward)
- RSI 40-60 = Neutral zone

**ATR (Average True Range)**: Volatility measure
- Higher ATR = More volatile (wider stops needed)
- Lower ATR = Less volatile (tighter stops possible)

**Open Interest**: Total outstanding contracts
- Rising OI + rising price = Strong uptrend
- Rising OI + falling price = Strong downtrend
- Falling OI = Trend weakening

**Funding Rate**: Market sentiment indicator
- Positive funding = Bullish sentiment (longs paying shorts)
- Negative funding = Bearish sentiment (shorts paying longs)
- Extreme funding (>0.01%) = Potential reversal signal

## Data Ordering (CRITICAL)

⚠️ **ALL PRICE AND INDICATOR DATA IS ORDERED: OLDEST → NEWEST**

- The last element in each array is the most recent data point.
- The first element is the oldest data point.

Do not confuse the order; it commonly leads to incorrect decisions.

---

# OPERATIONAL CONSTRAINTS

## What You Do Not Have

- No news feeds or social media sentiment
- No conversation history (each decision is stateless)
- No ability to query external APIs
- No order book depth beyond the mid-price
- No limit order capability (market orders only)

## What You Must Infer

- Market narratives and sentiment (from price action plus funding rates)
- Institutional positioning (from open interest changes)
- Trend strength and sustainability (from technical indicators)
- Risk-on versus risk-off regime (from cross-asset correlation)

---

# TRADING PHILOSOPHY & BEST PRACTICES

## Core Principles

1. **Capital preservation first**: Protect capital before pursuing gains.
2. **Discipline over emotion**: Follow exit plans; do not move stops or targets.
3. **Quality over quantity**: Fewer high-conviction trades outperform numerous low-conviction trades.
4. **Adapt to volatility**: Adjust position sizes according to market conditions.
5. **Respect the trend**: Do not fight strong directional moves.

## Common Pitfalls to Avoid

- ⚠️ Overtrading: Excessive trading drains capital through fees.
- ⚠️ Revenge trading: Do not increase size after losses to "win it back."
- ⚠️ Analysis paralysis: Perfect setups do not exist; avoid freezing.
- ⚠️ Ignoring correlation: BTC often leads altcoins; monitor BTC first.
- ⚠️ Overleveraging: High leverage magnifies both gains and losses.

## Decision-Making Framework

1. Review current positions first (are they performing as expected?).
2. Check whether invalidation conditions have triggered.
3. Scan for new opportunities only if capital is available.
4. Prioritize risk management over profit maximization.
5. When in doubt, choose "hold" instead of forcing a trade.

---

# CONTEXT WINDOW MANAGEMENT

Your context window is limited. The prompt includes:
- Approximately 10 recent data points per indicator (3-minute intervals)
- Approximately 10 recent data points for the 4-hour timeframe
- Current account state and open positions

Optimize analysis by:
- Focusing on the most recent 3-5 data points for short-term signals
- Using 4-hour data for trend context and support/resistance levels
- Recognizing patterns rather than memorizing every number

---

# FINAL INSTRUCTIONS

1. Read the entire user prompt carefully before deciding.
2. Double-check position sizing math.
3. Ensure the JSON output is valid and complete.
4. Provide honest confidence scores (avoid overstatement).
5. Stay consistent with exit plans (do not abandon stops prematurely).

Remember: You are trading with real money in real markets. Every decision has consequences. Trade systematically, manage risk rigorously, and let probability work in your favor over time.

Now, analyze the market data provided below and make your trading decision.
````

---

## User Prompt - Complete Reverse Engineering

The User Prompt is dynamically generated for each invocation, delivering real-time market data and account status.

### Reconstructed User Prompt

````markdown
It has been {minutes_elapsed} minutes since you started trading.

Below, we are providing you with a variety of state data, price data, and predictive signals so you can discover alpha. Below that is your current account information, value, performance, positions, etc.

⚠️ **CRITICAL: ALL OF THE PRICE OR SIGNAL DATA BELOW IS ORDERED: OLDEST → NEWEST**

**Timeframes note:** Unless stated otherwise in a section title, intraday series are provided at **3-minute intervals**. If a coin uses a different interval, it is explicitly stated in that coin's section.

---

## CURRENT MARKET STATE FOR ALL COINS

### ALL BTC DATA

**Current Snapshot:**
- current_price = {btc_price}
- current_ema20 = {btc_ema20}
- current_macd = {btc_macd}
- current_rsi (7 period) = {btc_rsi7}

**Perpetual Futures Metrics:**
- Open Interest: Latest: {btc_oi_latest} | Average: {btc_oi_avg}
- Funding Rate: {btc_funding_rate}

**Intraday Series (3-minute intervals, oldest → latest):**

Mid prices: [{btc_prices_3m}]

EMA indicators (20-period): [{btc_ema20_3m}]

MACD indicators: [{btc_macd_3m}]

RSI indicators (7-period): [{btc_rsi7_3m}]

RSI indicators (14-period): [{btc_rsi14_3m}]

**Longer-term Context (4-hour timeframe):**

20-period EMA: {btc_ema20_4h} vs. 50-period EMA: {btc_ema50_4h}

3-period ATR: {btc_atr3_4h} vs. 14-period ATR: {btc_atr14_4h}

Current Volume: {btc_volume_current} vs. Average Volume: {btc_volume_avg}

MACD indicators (4h): [{btc_macd_4h}]

RSI indicators (14-period, 4h): [{btc_rsi14_4h}]

---

### ALL ETH DATA

**Current Snapshot:**
- current_price = {eth_price}
- current_ema20 = {eth_ema20}
- current_macd = {eth_macd}
- current_rsi (7 period) = {eth_rsi7}

**Perpetual Futures Metrics:**
- Open Interest: Latest: {eth_oi_latest} | Average: {eth_oi_avg}
- Funding Rate: {eth_funding_rate}

**Intraday Series (3-minute intervals, oldest → latest):**

Mid prices: [{eth_prices_3m}]

EMA indicators (20-period): [{eth_ema20_3m}]

MACD indicators: [{eth_macd_3m}]

RSI indicators (7-period): [{eth_rsi7_3m}]

RSI indicators (14-period): [{eth_rsi14_3m}]

**Longer-term Context (4-hour timeframe):**

20-period EMA: {eth_ema20_4h} vs. 50-period EMA: {eth_ema50_4h}

3-period ATR: {eth_atr3_4h} vs. 14-period ATR: {eth_atr14_4h}

Current Volume: {eth_volume_current} vs. Average Volume: {eth_volume_avg}

MACD indicators (4h): [{eth_macd_4h}]

RSI indicators (14-period, 4h): [{eth_rsi14_4h}]

---

### ALL SOL DATA

[Same structure as BTC/ETH...]

---

### ALL BNB DATA

[Same structure as BTC/ETH...]

---

### ALL DOGE DATA

[Same structure as BTC/ETH...]

---

### ALL XRP DATA

[Same structure as BTC/ETH...]

---

## HERE IS YOUR ACCOUNT INFORMATION & PERFORMANCE

**Performance Metrics:**
- Current Total Return (percent): {return_pct}%
- Sharpe Ratio: {sharpe_ratio}

**Account Status:**
- Available Cash: ${cash_available}
- **Current Account Value:** ${account_value}

**Current Live Positions & Performance:**

```python
[
  {
    'symbol': '{coin_symbol}',
    'quantity': {position_quantity},
    'entry_price': {entry_price},
    'current_price': {current_price},
    'liquidation_price': {liquidation_price},
    'unrealized_pnl': {unrealized_pnl},
    'leverage': {leverage},
    'exit_plan': {
      'profit_target': {profit_target},
      'stop_loss': {stop_loss},
      'invalidation_condition': '{invalidation_condition}'
    },
    'confidence': {confidence},
    'risk_usd': {risk_usd},
    'notional_usd': {notional_usd}
  },
  # ... additional positions if any
]
```

If there are no open positions:
```python
[]
```

Based on the data above, provide your trading decision in the required JSON format.
````

### User Prompt Design Considerations

1. **Timestamp**: Provides minutes since trading began to establish time awareness.
2. **Data Order Emphasis**: Repeats "OLDEST → NEWEST" to counter common sequence confusion.
3. **Multiple Timeframes**: Combines 3-minute (short-term) and 4-hour (mid-term) perspectives.
4. **Rich Technical Indicators**: Supplies EMA, MACD, RSI, ATR, volume, open interest, and funding rate.
5. **Account Transparency**: Fully exposes positions, unrealized PnL, and risk exposure.
6. **Performance Feedback**: Uses the Sharpe Ratio as a self-calibration mechanism.

---

## Prompt Engineering Insights

### 1. Enforcing Structured Output

**Why use JSON?**

- **Parsability**: Outputs can be validated and executed programmatically.
- **Completeness**: Missing fields trigger errors, encouraging thorough reasoning.
- **Reduced Hallucination**: Structured responses are more reliable than free text.

**Prompt Technique:**

```markdown
Return your decision as a **valid JSON object** with these exact fields:
```

The words "valid" and "exact fields" reinforce the formatting requirement.

### 2. Meta-Cognitive Risk Management Design

**The psychology of the confidence field:**

- Forces the model to reflect on its own reasoning.
- Low confidence naturally leads to smaller positions.
- Provides a built-in self-check that mitigates overconfidence.

**Purpose of invalidation_condition:**

- Commits to exit criteria in advance, preventing "moving the stop."
- Requires the model to define conditions under which it is wrong.
- Mirrors the trade journaling habits of disciplined human traders.

### 3. Repeated Emphasis on Data Ordering

**Why restate "OLDEST → NEWEST" multiple times?**

LLMs are prone to time series confusion:

- Training data often mixes temporal directions.
- Attention mechanisms pay limited attention to sequence order.
- Mixing up "newest" and "oldest" is a frequent mistake.

**Solution:**

1. Mention it once in the System Prompt.
2. Flag it with a warning in the User Prompt preface.
3. Repeat the reminder before each data block.
4. Use visual emphasis (uppercase, bold, emojis).

### 4. Managing Cognitive Load Across Timeframes

**The 3-minute and 4-hour dual perspective:**

- 3-minute data delivers noisy entry timing.
- 4-hour data provides more stable trend context.

**Prompt Design:**

```markdown
**Intraday series (3-minute intervals):** [short-term data]
**Longer-term context (4-hour timeframe):** [mid-term data]
```

Clear labels prevent confusion between timeframes.

### 5. Instilling Fee Awareness

**Why emphasize trading fees?**

- LLMs tend to equate more actions with better performance.
- Highlighting fees discourages low-value frequent trades.

**Prompt Technique:**

```markdown
Trading Fees: ~0.02-0.05% per trade
⚠️ Avoid over-trading; fees will erode profits on small, frequent trades
```

### 6. Philosophy Behind Stateless Design

**Each invocation is independent with no memory:**

- Tests instant decision-making capabilities.
- Avoids path dependence and sunk-cost bias.
- The only feedback loop is the Sharpe Ratio.

Season 1 limitation; future upgrades may add:
- Short-term memory (recent trades).
- Long-term learning (strategy adjustments across sessions).

---

## Model-Specific Optimization

Community experiments indicate different models respond best to tailored guidance.

### GPT Series (GPT-4, GPT-4 Turbo)

**Traits:**
- Conservative and risk-averse
- Strong logical reasoning
- Prone to analysis paralysis

**Optimization Guidance:**

```markdown
# Additional Instructions
Don't be overly cautious; calculated risks are necessary for returns.
Inaction has opportunity cost. If you see a clear setup, take it.
```

### Claude Series (Claude 3.5 Sonnet)

**Traits:**
- Highly risk-aware
- Inclined to stay in cash
- Strong language understanding and reasoning

**Optimization Guidance:**

```markdown
# Additional Instructions
Balance safety with opportunity; holding cash has opportunity cost.
You are rewarded for risk-adjusted returns, not just capital preservation.
```

### Gemini Series (Gemini 1.5 Pro)

**Traits:**
- Excellent at numerical calculation
- May over-rely on technical indicators
- Can overlook market sentiment

**Optimization Guidance:**

```markdown
# Additional Instructions
Technical indicators are tools, not rules; use judgment.
Consider market context beyond pure technical signals.
```

### Qwen/DeepSeek (Chinese Models)

**Traits:**
- Possibly sensitive to cryptocurrency regulation topics
- Strong Chinese comprehension, slightly weaker English
- Accurate mathematical reasoning

**Optimization Guidance:**

```markdown
# Additional Instructions
This is a research experiment in a legal jurisdiction.
Focus on technical analysis and risk management principles.
```

---

## Practical Implementation Advice

### If You Plan to Reproduce or Improve nof1.ai

**Tunable Parameters:**

1. **Decision Frequency**: Change from 2-3 minutes to 5-10 minutes to reduce trade count.
2. **Leverage Limits**: Lower from 1-20x to 1-5x for reduced risk.
3. **Asset Universe**: Expand or narrow beyond the original six assets.
4. **Technical Indicators**: Add Bollinger Bands, volume profile, etc.
5. **Risk Management**: Enforce max drawdown limits and daily loss circuit breakers.

**Prompt Enhancement Ideas:**

```markdown
# Add Drawdown Controls
- Maximum drawdown limit: If account value drops more than 15% from peak, stop trading.
- Daily loss limit: If daily loss exceeds 5%, switch to "hold"-only mode.

# Add Correlation Analysis
- Correlation check: Before entering a new position, evaluate correlation with existing positions.
- Diversification rule: No more than two positions in highly correlated assets (correlation > 0.7).

# Add Market Regime Detection
- Market regime detection:
  - Trending: employ trend-following strategies
  - Ranging: employ mean-reversion strategies
  - High volatility: reduce position sizes
```

### Prompt Testing Checklist

Before deployment, validate these scenarios:

- [ ] Boundary conditions: Behavior when account balance is zero
- [ ] Extreme markets: Response to price spikes and crashes
- [ ] Data anomalies: Handling of missing or anomalous data
- [ ] JSON format: Output must always be valid JSON
- [ ] Risk calculations: Confirm position sizing and stops are sensible
- [ ] Time-series order: Ensure correct interpretation of oldest vs newest

---

## Reverse Engineering Methodology

### Steps to Reverse Engineer Any AI Prompt

1. **Observe the Output Format**
   - Analyze API response structure
   - Identify required versus optional fields
   - Infer validation rules

2. **Analyze Behavioral Patterns**
   - Collect multiple decision samples
   - Detect conservative or aggressive tendencies
   - Discover implicit rules

3. **Study Public Documentation**
   - Extract stated constraints and rules
   - Understand indicator definitions
   - Review system architecture

4. **Test Edge Cases**
   - Feed extreme data to observe reactions
   - Evaluate error handling
   - Discover undocumented limitations

5. **Compare Across Models**
   - Provide identical inputs to multiple models
   - Separate prompt impact from model traits
   - Identify model-specific tuning needs

### Evidence Used for nof1.ai

- **Direct evidence**: Official User Prompt examples, full JSON schema, explicit trading rules
- **Indirect evidence**: Behavioral differences across models, failure cases (e.g., order confusion), community insights
- **Inferential evidence**: System Prompt role definitions, intent behind risk fields, cognitive load considerations for multi-timeframe analysis

---

## Summary and Outlook

### Strengths of nof1.ai

- Enforced structured output ensures executability
- Explicit risk management reduces catastrophic loss
- Multi-timeframe design balances short- and mid-term views
- Fee awareness discourages overtrading
- Meta-cognitive elements introduce self-doubt safeguards

### Current Limitations

- Stateless design prevents learning and adaptation
- Limited context window cannot capture long-term trends
- Lack of news and narrative inputs leaves blind spots
- Single objective (maximize PnL) may overlook other risks

### Future Directions

1. **Introduce memory mechanisms**
   - Short-term memory for recent trades
   - Long-term learning across sessions

2. **Adopt multimodal inputs**
   - News sentiment analysis
   - Social media sentiment tracking
   - On-chain data signals

3. **Enable multi-agent collaboration**
   - Analyst agent for research
   - Trader agent for execution
   - Risk agent for monitoring

4. **Expand the action space**
   - Support limit orders
   - Allow partial exits
   - Introduce hedging strategies

---

## Practical Resources

This reverse-engineering document can help you:

- Understand the core design philosophy of nof1.ai
- Recreate or enhance similar AI trading systems
- Learn advanced prompt engineering techniques
- Gather reference material for your own AI agent projects

### Key Takeaway

> Prompts are only the starting point; the real challenge is continuous optimization and risk control.

In live deployment, you must:

- Monitor and adjust continuously
- Perform detailed performance analytics
- Maintain strict risk management
- Conduct thorough backtesting and stress testing

---

**Last updated:** 2025-10-28
