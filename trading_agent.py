"""Main trading agent implementation."""
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from loguru import logger
import numpy as np

from config import config
from market_data import MarketDataProvider
from prompt_builder import PromptBuilder
from llm_client import LLMClient


class Position:
    """Represents an open trading position."""
    
    def __init__(self, symbol: str, quantity: float, entry_price: float,
                 leverage: int, profit_target: float, stop_loss: float,
                 invalidation_condition: str, confidence: float, risk_usd: float):
        self.symbol = symbol
        self.quantity = quantity
        self.entry_price = entry_price
        self.leverage = leverage
        self.profit_target = profit_target
        self.stop_loss = stop_loss
        self.invalidation_condition = invalidation_condition
        self.confidence = confidence
        self.risk_usd = risk_usd
        self.entry_time = datetime.now()
        self.is_long = quantity > 0
    
    def to_dict(self, current_price: float) -> Dict:
        """Convert position to dictionary format."""
        unrealized_pnl = (current_price - self.entry_price) * abs(self.quantity) * self.leverage
        if not self.is_long:
            unrealized_pnl = -unrealized_pnl
        
        notional_usd = abs(self.quantity) * current_price * self.leverage
        
        # Calculate liquidation price (simplified)
        if self.is_long:
            liquidation_price = self.entry_price * (1 - 0.9 / self.leverage)
        else:
            liquidation_price = self.entry_price * (1 + 0.9 / self.leverage)
        
        return {
            'symbol': self.symbol,
            'quantity': self.quantity,
            'entry_price': self.entry_price,
            'current_price': current_price,
            'liquidation_price': liquidation_price,
            'unrealized_pnl': unrealized_pnl,
            'leverage': self.leverage,
            'exit_plan': {
                'profit_target': self.profit_target,
                'stop_loss': self.stop_loss,
                'invalidation_condition': self.invalidation_condition
            },
            'confidence': self.confidence,
            'risk_usd': self.risk_usd,
            'notional_usd': notional_usd
        }


class TradingAgent:
    """Autonomous trading agent using LLM for decision making."""
    
    def __init__(self):
        """Initialize the trading agent."""
        self.market_data_provider = MarketDataProvider()
        self.prompt_builder = PromptBuilder()
        self.llm_client = LLMClient()
        
        # Account state
        self.starting_capital = config.trading.starting_capital
        self.cash_available = self.starting_capital
        self.account_value = self.starting_capital
        self.positions: Dict[str, Position] = {}
        
        # Performance tracking
        self.start_time = datetime.now()
        self.returns_history: List[float] = []
        self.peak_value = self.starting_capital
        self.daily_start_value = self.starting_capital
        
        logger.info(f"Trading agent initialized with ${self.starting_capital:,.2f}")
    
    def get_minutes_elapsed(self) -> int:
        """Get minutes since trading started."""
        return int((datetime.now() - self.start_time).total_seconds() / 60)
    
    def calculate_sharpe_ratio(self) -> float:
        """Calculate Sharpe ratio from returns history."""
        if len(self.returns_history) < 2:
            return 0.0
        
        returns = np.array(self.returns_history)
        if returns.std() == 0:
            return 0.0
        
        # Annualized Sharpe ratio (assuming 252 trading days)
        sharpe = (returns.mean() / returns.std()) * np.sqrt(252)
        return float(sharpe)
    
    def update_account_value(self, market_data: Dict[str, Dict]):
        """Update account value based on current positions."""
        total_unrealized_pnl = 0.0
        
        for symbol, position in list(self.positions.items()):
            if symbol not in market_data:
                continue
            
            current_price = market_data[symbol]['current_price']
            pnl = (current_price - position.entry_price) * abs(position.quantity) * position.leverage
            
            if not position.is_long:
                pnl = -pnl
            
            total_unrealized_pnl += pnl
        
        self.account_value = self.cash_available + total_unrealized_pnl
        
        # Update peak value for drawdown tracking
        if self.account_value > self.peak_value:
            self.peak_value = self.account_value
        
        # Track returns
        return_pct = (self.account_value - self.starting_capital) / self.starting_capital
        self.returns_history.append(return_pct)
        
        # Keep only recent returns (last 100 decisions)
        if len(self.returns_history) > 100:
            self.returns_history = self.returns_history[-100:]
    
    def check_risk_limits(self) -> bool:
        """Check if risk limits are breached."""
        # Check max drawdown
        current_drawdown = (self.peak_value - self.account_value) / self.peak_value
        if current_drawdown > config.trading.max_drawdown_pct:
            logger.warning(f"Max drawdown breached: {current_drawdown:.2%}")
            return False
        
        # Check daily loss limit
        daily_loss = (self.daily_start_value - self.account_value) / self.daily_start_value
        if daily_loss > config.trading.daily_loss_limit_pct:
            logger.warning(f"Daily loss limit breached: {daily_loss:.2%}")
            return False
        
        return True
    
    def get_account_info(self, market_data: Dict[str, Dict]) -> Dict:
        """Get current account information."""
        return_pct = ((self.account_value - self.starting_capital) / self.starting_capital) * 100
        sharpe_ratio = self.calculate_sharpe_ratio()
        
        positions_list = []
        for symbol, position in self.positions.items():
            if symbol in market_data:
                current_price = market_data[symbol]['current_price']
                positions_list.append(position.to_dict(current_price))
        
        return {
            'cash_available': self.cash_available,
            'account_value': self.account_value,
            'return_pct': return_pct,
            'sharpe_ratio': sharpe_ratio,
            'positions': positions_list
        }
    
    def execute_decision(self, decision: Dict, market_data: Dict[str, Dict]) -> bool:
        """
        Execute a trading decision.
        
        Args:
            decision: Trading decision from LLM
            market_data: Current market data
            
        Returns:
            True if execution successful, False otherwise
        """
        signal = decision['signal']
        coin = decision['coin']
        
        logger.info(f"Executing decision: {signal} {coin}")
        
        try:
            if signal == 'hold':
                logger.info("Holding current positions")
                return True
            
            elif signal == 'close':
                if coin in self.positions:
                    position = self.positions[coin]
                    current_price = market_data[coin]['current_price']
                    
                    # Calculate PnL
                    pnl = (current_price - position.entry_price) * abs(position.quantity) * position.leverage
                    if not position.is_long:
                        pnl = -pnl
                    
                    # Return capital
                    self.cash_available += (abs(position.quantity) * position.entry_price + pnl)
                    
                    logger.info(f"Closed {coin} position: PnL = ${pnl:.2f}")
                    del self.positions[coin]
                    return True
                else:
                    logger.warning(f"No position to close for {coin}")
                    return False
            
            elif signal in ['buy_to_enter', 'sell_to_enter']:
                # Check if position already exists
                if coin in self.positions:
                    logger.warning(f"Position already exists for {coin}, cannot open new one")
                    return False
                
                # Validate position size
                current_price = market_data[coin]['current_price']
                quantity = decision['quantity']
                leverage = decision['leverage']
                
                position_size_usd = abs(quantity) * current_price
                
                # Check minimum position size
                if position_size_usd < config.trading.min_position_size_usd:
                    logger.warning(f"Position size ${position_size_usd:.2f} below minimum ${config.trading.min_position_size_usd}")
                    return False
                
                # Check if we have enough cash
                required_cash = position_size_usd / leverage
                if required_cash > self.cash_available:
                    logger.warning(f"Insufficient cash: need ${required_cash:.2f}, have ${self.cash_available:.2f}")
                    return False
                
                # Check max position size
                if position_size_usd > self.account_value * config.trading.max_position_size_pct:
                    logger.warning(f"Position size exceeds {config.trading.max_position_size_pct:.0%} of account")
                    return False
                
                # Create position
                position = Position(
                    symbol=coin,
                    quantity=quantity if signal == 'buy_to_enter' else -quantity,
                    entry_price=current_price,
                    leverage=leverage,
                    profit_target=decision['profit_target'],
                    stop_loss=decision['stop_loss'],
                    invalidation_condition=decision['invalidation_condition'],
                    confidence=decision['confidence'],
                    risk_usd=decision['risk_usd']
                )
                
                # Deduct cash
                self.cash_available -= required_cash
                self.positions[coin] = position
                
                logger.info(f"Opened {signal} position: {coin} @ ${current_price:.2f}, size=${position_size_usd:.2f}, leverage={leverage}x")
                return True
            
            else:
                logger.error(f"Unknown signal: {signal}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing decision: {e}")
            return False
    
    def check_exit_conditions(self, market_data: Dict[str, Dict]):
        """Check if any positions should be closed based on exit conditions."""
        for symbol, position in list(self.positions.items()):
            if symbol not in market_data:
                continue
            
            current_price = market_data[symbol]['current_price']
            
            # Check profit target
            if position.is_long and current_price >= position.profit_target:
                logger.info(f"Profit target hit for {symbol}: ${current_price:.2f} >= ${position.profit_target:.2f}")
                self.execute_decision({'signal': 'close', 'coin': symbol}, market_data)
            elif not position.is_long and current_price <= position.profit_target:
                logger.info(f"Profit target hit for {symbol}: ${current_price:.2f} <= ${position.profit_target:.2f}")
                self.execute_decision({'signal': 'close', 'coin': symbol}, market_data)
            
            # Check stop loss
            if position.is_long and current_price <= position.stop_loss:
                logger.warning(f"Stop loss hit for {symbol}: ${current_price:.2f} <= ${position.stop_loss:.2f}")
                self.execute_decision({'signal': 'close', 'coin': symbol}, market_data)
            elif not position.is_long and current_price >= position.stop_loss:
                logger.warning(f"Stop loss hit for {symbol}: ${current_price:.2f} >= ${position.stop_loss:.2f}")
                self.execute_decision({'signal': 'close', 'coin': symbol}, market_data)
    
    def run_decision_cycle(self):
        """Run a single decision cycle."""
        logger.info("=" * 80)
        logger.info(f"Starting decision cycle at {datetime.now()}")
        
        # Fetch market data
        market_data = self.market_data_provider.get_all_market_data(config.trading.assets)
        
        # Update account value
        self.update_account_value(market_data)
        
        # Check exit conditions for existing positions
        self.check_exit_conditions(market_data)
        
        # Check risk limits
        if not self.check_risk_limits():
            logger.warning("Risk limits breached, skipping new trades")
            return
        
        # Get account info
        account_info = self.get_account_info(market_data)
        
        logger.info(f"Account: ${account_info['account_value']:.2f} | Return: {account_info['return_pct']:.2f}% | Sharpe: {account_info['sharpe_ratio']:.2f}")
        logger.info(f"Cash: ${account_info['cash_available']:.2f} | Positions: {len(self.positions)}")
        
        # Build prompts
        system_prompt = self.prompt_builder.build_system_prompt(config.llm.model)
        user_prompt = self.prompt_builder.build_user_prompt(
            market_data=market_data,
            account_info=account_info,
            minutes_elapsed=self.get_minutes_elapsed()
        )
        
        # Query LLM
        logger.info("Querying LLM for trading decision...")
        decision = self.llm_client.query(system_prompt, user_prompt)
        
        if not decision:
            logger.error("Failed to get valid decision from LLM")
            return
        
        # Validate decision
        if not self.llm_client.validate_decision(decision):
            logger.error("Decision validation failed")
            return
        
        logger.info(f"Decision: {decision['signal']} {decision['coin']} | Confidence: {decision['confidence']:.2f}")
        logger.info(f"Justification: {decision['justification']}")
        
        # Execute decision
        self.execute_decision(decision, market_data)
        
        logger.info("Decision cycle completed")
    
    def run(self, num_cycles: Optional[int] = None):
        """
        Run the trading agent.
        
        Args:
            num_cycles: Number of decision cycles to run (None = infinite)
        """
        logger.info("Starting trading agent...")
        
        cycle_count = 0
        
        try:
            while True:
                self.run_decision_cycle()
                
                cycle_count += 1
                if num_cycles and cycle_count >= num_cycles:
                    logger.info(f"Completed {num_cycles} cycles, stopping")
                    break
                
                # Wait for next decision interval
                logger.info(f"Waiting {config.trading.decision_interval_seconds} seconds until next cycle...")
                time.sleep(config.trading.decision_interval_seconds)
                
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")
        except Exception as e:
            logger.error(f"Fatal error: {e}", exc_info=True)
        finally:
            self.print_final_stats()
    
    def print_final_stats(self):
        """Print final trading statistics."""
        logger.info("=" * 80)
        logger.info("FINAL TRADING STATISTICS")
        logger.info("=" * 80)
        logger.info(f"Starting Capital: ${self.starting_capital:,.2f}")
        logger.info(f"Final Account Value: ${self.account_value:,.2f}")
        logger.info(f"Total Return: {((self.account_value - self.starting_capital) / self.starting_capital * 100):.2f}%")
        logger.info(f"Sharpe Ratio: {self.calculate_sharpe_ratio():.2f}")
        logger.info(f"Peak Value: ${self.peak_value:,.2f}")
        logger.info(f"Max Drawdown: {((self.peak_value - self.account_value) / self.peak_value * 100):.2f}%")
        logger.info(f"Open Positions: {len(self.positions)}")
        logger.info("=" * 80)
