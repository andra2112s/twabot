"""Market data fetching and technical indicator calculation."""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import ta
from loguru import logger


class MarketDataProvider:
    """Provides market data and technical indicators for trading decisions."""
    
    def __init__(self):
        """Initialize the market data provider."""
        self.cache = {}
        
    def calculate_ema(self, prices: List[float], period: int = 20) -> float:
        """Calculate Exponential Moving Average."""
        if len(prices) < period:
            return prices[-1] if prices else 0.0
        
        df = pd.DataFrame({'price': prices})
        ema = ta.trend.EMAIndicator(df['price'], window=period)
        return float(ema.ema_indicator().iloc[-1])
    
    def calculate_macd(self, prices: List[float]) -> float:
        """Calculate MACD (Moving Average Convergence Divergence)."""
        if len(prices) < 26:
            return 0.0
        
        df = pd.DataFrame({'price': prices})
        macd = ta.trend.MACD(df['price'])
        return float(macd.macd().iloc[-1])
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """Calculate Relative Strength Index."""
        if len(prices) < period + 1:
            return 50.0
        
        df = pd.DataFrame({'price': prices})
        rsi = ta.momentum.RSIIndicator(df['price'], window=period)
        return float(rsi.rsi().iloc[-1])
    
    def calculate_atr(self, highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> float:
        """Calculate Average True Range."""
        if len(closes) < period + 1:
            return 0.0
        
        df = pd.DataFrame({
            'high': highs,
            'low': lows,
            'close': closes
        })
        atr = ta.volatility.AverageTrueRange(df['high'], df['low'], df['close'], window=period)
        return float(atr.average_true_range().iloc[-1])
    
    def generate_mock_data(self, symbol: str, intervals: int = 10, base_price: float = None) -> Dict:
        """
        Generate mock market data for testing.
        In production, this would fetch real data from Hyperliquid API.
        """
        if base_price is None:
            base_prices = {
                'BTC': 100000.0,
                'ETH': 3500.0,
                'SOL': 150.0,
                'BNB': 600.0,
                'DOGE': 0.15,
                'XRP': 0.60
            }
            base_price = base_prices.get(symbol, 100.0)
        
        # Generate price series with some volatility
        np.random.seed(hash(symbol + str(datetime.now().hour)) % 2**32)
        returns = np.random.normal(0.0001, 0.01, intervals)
        prices = [base_price]
        
        for ret in returns:
            prices.append(prices[-1] * (1 + ret))
        
        # Generate OHLC data
        highs = [p * (1 + abs(np.random.normal(0, 0.005))) for p in prices]
        lows = [p * (1 - abs(np.random.normal(0, 0.005))) for p in prices]
        volumes = [np.random.uniform(1000000, 5000000) for _ in prices]
        
        # Calculate indicators
        ema20_values = [self.calculate_ema(prices[:i+1], 20) for i in range(len(prices))]
        macd_values = [self.calculate_macd(prices[:i+1]) for i in range(len(prices))]
        rsi7_values = [self.calculate_rsi(prices[:i+1], 7) for i in range(len(prices))]
        rsi14_values = [self.calculate_rsi(prices[:i+1], 14) for i in range(len(prices))]
        
        current_price = prices[-1]
        
        return {
            'symbol': symbol,
            'current_price': current_price,
            'current_ema20': ema20_values[-1],
            'current_macd': macd_values[-1],
            'current_rsi7': rsi7_values[-1],
            'current_rsi14': rsi14_values[-1],
            
            # 3-minute interval data
            'prices_3m': prices,
            'ema20_3m': ema20_values,
            'macd_3m': macd_values,
            'rsi7_3m': rsi7_values,
            'rsi14_3m': rsi14_values,
            
            # 4-hour timeframe data (simulated)
            'ema20_4h': self.calculate_ema(prices, 20),
            'ema50_4h': self.calculate_ema(prices, 50) if len(prices) >= 50 else ema20_values[-1],
            'atr3_4h': self.calculate_atr(highs, lows, prices, 3),
            'atr14_4h': self.calculate_atr(highs, lows, prices, 14),
            'macd_4h': macd_values[-5:] if len(macd_values) >= 5 else macd_values,
            'rsi14_4h': rsi14_values[-5:] if len(rsi14_values) >= 5 else rsi14_values,
            
            # Volume and OI data
            'volume_current': volumes[-1],
            'volume_avg': np.mean(volumes),
            'open_interest_latest': np.random.uniform(50000000, 200000000),
            'open_interest_avg': np.random.uniform(50000000, 200000000),
            'funding_rate': np.random.uniform(-0.0001, 0.0001)
        }
    
    def get_all_market_data(self, symbols: List[str]) -> Dict[str, Dict]:
        """Get market data for all symbols."""
        logger.info(f"Fetching market data for {len(symbols)} symbols")
        
        market_data = {}
        for symbol in symbols:
            try:
                data = self.generate_mock_data(symbol)
                market_data[symbol] = data
                logger.debug(f"Fetched data for {symbol}: price={data['current_price']:.2f}")
            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {e}")
                continue
        
        return market_data
