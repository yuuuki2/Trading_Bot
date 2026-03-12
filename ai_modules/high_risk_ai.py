"""
High Risk AI Module - Aggressive Trading Strategy
Implements momentum trading, technical analysis, and high-volatility opportunities
"""

import numpy as np
import pandas as pd
from ai_modules import indicators as ta
from typing import Dict, List, Tuple
import logging
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta


class HighRiskAI:
    """
    Risikoreiches AI-Modul für aggressives Trading
    Fokus auf kurzfristige Gewinne und hohe Volatilität
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.scaler = StandardScaler()
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
        
        # Trading parameters
        self.min_volatility = 0.02  # Minimum 2% daily volatility
        self.momentum_threshold = 0.05  # 5% momentum threshold
        self.rsi_oversold = 30
        self.rsi_overbought = 70
        
        # Risk parameters
        self.max_position_size = 0.15  # 15% of portfolio per position
        self.stop_loss_percent = 0.08  # 8% stop loss
        self.take_profit_percent = 0.15  # 15% take profit
        
        self.logger.info("High Risk AI Module initialized")
    
    def calculate_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Berechnet technische Indikatoren für die Analyse
        """
        df = data.copy()
        
        # Price-based indicators
        df['sma_20'] = ta.SMA(df['close'], timeperiod=20)
        df['sma_50'] = ta.SMA(df['close'], timeperiod=50)
        df['ema_12'] = ta.EMA(df['close'], timeperiod=12)
        df['ema_26'] = ta.EMA(df['close'], timeperiod=26)
        
        # Momentum indicators
        df['rsi'] = ta.RSI(df['close'], timeperiod=14)
        df['macd'], df['macd_signal'], df['macd_histogram'] = ta.MACD(df['close'])
        df['williams_r'] = ta.WILLR(df['high'], df['low'], df['close'], timeperiod=14)
        df['cci'] = ta.CCI(df['high'], df['low'], df['close'], timeperiod=14)
        
        # Volatility indicators
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = ta.BBANDS(df['close'], timeperiod=20)
        df['atr'] = ta.ATR(df['high'], df['low'], df['close'], timeperiod=14)
        
        # Volume indicators
        df['obv'] = ta.OBV(df['close'], df['volume'])
        df['ad'] = ta.AD(df['high'], df['low'], df['close'], df['volume'])
        
        # Pattern recognition
        df['doji'] = ta.CDLDOJI(df['open'], df['high'], df['low'], df['close'])
        df['hammer'] = ta.CDLHAMMER(df['open'], df['high'], df['low'], df['close'])
        df['engulfing'] = ta.CDLENGULFING(df['open'], df['high'], df['low'], df['close'])
        
        # Custom indicators
        df['price_change'] = df['close'].pct_change()
        df['volatility'] = df['price_change'].rolling(window=20).std()
        df['momentum_5'] = (df['close'] / df['close'].shift(5)) - 1
        df['momentum_10'] = (df['close'] / df['close'].shift(10)) - 1
        
        # Volume analysis
        df['volume_ma'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma']
        
        return df
    
    def identify_high_volatility_stocks(self, market_data: Dict) -> List[str]:
        """
        Identifiziert Aktien mit hoher Volatilität für aggressive Trades
        """
        high_vol_stocks = []
        
        for symbol, data in market_data.items():
            if 'volatility' in data:
                volatility = data.get('volatility', 0)
                if volatility >= self.min_volatility:
                    high_vol_stocks.append(symbol)
        
        # Sort by volatility (highest first)
        high_vol_stocks.sort(key=lambda x: market_data[x].get('volatility', 0), reverse=True)
        
        return high_vol_stocks[:10]  # Top 10 most volatile
    
    def detect_breakout_patterns(self, data: pd.DataFrame) -> Dict:
        """
        Erkennt Breakout-Muster für aggressive Einstiege
        """
        signals = {}
        
        if len(data) < 50:
            return signals
        
        current_price = data['close'].iloc[-1]
        recent_high = data['high'].tail(20).max()
        recent_low = data['low'].tail(20).min()
        
        # Bollinger Band Breakout
        if current_price > data['bb_upper'].iloc[-1]:
            signals['bb_breakout_up'] = True
            signals['bb_strength'] = (current_price - data['bb_upper'].iloc[-1]) / data['bb_upper'].iloc[-1]
        elif current_price < data['bb_lower'].iloc[-1]:
            signals['bb_breakout_down'] = True
            signals['bb_strength'] = (data['bb_lower'].iloc[-1] - current_price) / data['bb_lower'].iloc[-1]
        
        # Volume Breakout
        current_volume = data['volume'].iloc[-1]
        avg_volume = data['volume_ma'].iloc[-1]
        if current_volume > avg_volume * 2:
            signals['volume_breakout'] = True
            signals['volume_strength'] = current_volume / avg_volume
        
        # Price Breakout
        if current_price > recent_high * 1.02:  # 2% above recent high
            signals['price_breakout_up'] = True
        elif current_price < recent_low * 0.98:  # 2% below recent low
            signals['price_breakout_down'] = True
        
        # MACD Signal
        if (data['macd'].iloc[-1] > data['macd_signal'].iloc[-1] and 
            data['macd'].iloc[-2] <= data['macd_signal'].iloc[-2]):
            signals['macd_bullish_cross'] = True
        elif (data['macd'].iloc[-1] < data['macd_signal'].iloc[-1] and 
              data['macd'].iloc[-2] >= data['macd_signal'].iloc[-2]):
            signals['macd_bearish_cross'] = True
        
        return signals
    
    def calculate_momentum_score(self, data: pd.DataFrame) -> float:
        """
        Berechnet einen Momentum-Score für die Aktie
        """
        if len(data) < 20:
            return 0.0
        
        # Short-term momentum (5 days)
        momentum_5 = data['momentum_5'].iloc[-1]
        
        # Medium-term momentum (10 days)
        momentum_10 = data['momentum_10'].iloc[-1]
        
        # RSI momentum
        rsi = data['rsi'].iloc[-1]
        rsi_momentum = 0
        if rsi > 70:
            rsi_momentum = 1  # Overbought - potential reversal
        elif rsi < 30:
            rsi_momentum = -1  # Oversold - potential bounce
        
        # Volume confirmation
        volume_confirmation = min(data['volume_ratio'].iloc[-1], 3.0) / 3.0
        
        # Combine signals
        momentum_score = (
            momentum_5 * 0.4 +
            momentum_10 * 0.3 +
            rsi_momentum * 0.1 +
            volume_confirmation * 0.2
        )
        
        return momentum_score
    
    def generate_signals(self, market_data: Dict, crisis_level: float = 0.0) -> List[Dict]:
        """
        Generiert Trading-Signale basierend auf der aktuellen Marktlage
        """
        signals = []
        
        try:
            # Adjust aggressiveness based on crisis level
            crisis_multiplier = max(0.3, 1.0 - crisis_level * 0.5)
            
            # Get high volatility stocks
            high_vol_stocks = self.identify_high_volatility_stocks(market_data)
            
            for symbol in high_vol_stocks:
                try:
                    # Get historical data for analysis
                    from data.market_data import MarketDataManager
                    data_manager = MarketDataManager()
                    hist_data = data_manager.get_historical_data(symbol, days=100)
                    
                    if hist_data.empty:
                        continue
                    
                    # Calculate technical indicators
                    df = self.calculate_technical_indicators(hist_data)
                    
                    # Detect patterns
                    breakout_signals = self.detect_breakout_patterns(df)
                    
                    # Calculate momentum
                    momentum_score = self.calculate_momentum_score(df)
                    
                    # Generate trading signal
                    signal = self._generate_trading_signal(
                        symbol, df, breakout_signals, momentum_score, crisis_multiplier
                    )
                    
                    if signal:
                        signals.append(signal)
                        
                except Exception as e:
                    self.logger.warning(f"Error analyzing {symbol}: {str(e)}")
            
            # Sort signals by confidence
            signals.sort(key=lambda x: x['confidence'], reverse=True)
            
            self.logger.info(f"Generated {len(signals)} high-risk signals")
            
        except Exception as e:
            self.logger.error(f"Error generating high-risk signals: {str(e)}")
        
        return signals[:5]  # Return top 5 signals
    
    def _generate_trading_signal(self, symbol: str, data: pd.DataFrame, 
                                breakout_signals: Dict, momentum_score: float,
                                crisis_multiplier: float) -> Dict:
        """
        Generiert ein spezifisches Trading-Signal für ein Symbol
        """
        if len(data) < 20:
            return None
        
        current_price = data['close'].iloc[-1]
        rsi = data['rsi'].iloc[-1]
        volatility = data['volatility'].iloc[-1]
        
        # Determine action
        action = 'hold'
        confidence = 0.0
        
        # Buy signals
        buy_score = 0
        if breakout_signals.get('bb_breakout_up', False):
            buy_score += 0.3
        if breakout_signals.get('macd_bullish_cross', False):
            buy_score += 0.2
        if breakout_signals.get('volume_breakout', False):
            buy_score += 0.2
        if momentum_score > self.momentum_threshold:
            buy_score += 0.3
        if rsi < self.rsi_oversold:
            buy_score += 0.2
        
        # Sell signals
        sell_score = 0
        if breakout_signals.get('bb_breakout_down', False):
            sell_score += 0.3
        if breakout_signals.get('macd_bearish_cross', False):
            sell_score += 0.2
        if momentum_score < -self.momentum_threshold:
            sell_score += 0.3
        if rsi > self.rsi_overbought:
            sell_score += 0.2
        
        # Apply crisis adjustment
        buy_score *= crisis_multiplier
        
        # Determine final action
        if buy_score > 0.6:
            action = 'buy'
            confidence = min(buy_score, 1.0)
        elif sell_score > 0.6:
            action = 'sell'
            confidence = min(sell_score, 1.0)
        
        if action == 'hold':
            return None
        
        # Calculate position size
        position_size = self.max_position_size * confidence * crisis_multiplier
        
        # Calculate risk management levels
        if action == 'buy':
            stop_loss = current_price * (1 - self.stop_loss_percent)
            take_profit = current_price * (1 + self.take_profit_percent)
        else:  # sell
            stop_loss = current_price * (1 + self.stop_loss_percent)
            take_profit = current_price * (1 - self.take_profit_percent)
        
        signal = {
            'symbol': symbol,
            'action': action,
            'price': current_price,
            'confidence': confidence,
            'position_size': position_size,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'reasoning': f"Breakout signals: {breakout_signals}, Momentum: {momentum_score:.3f}",
            'ai_module': 'high_risk',
            'timestamp': datetime.now(),
            'volatility': volatility,
            'rsi': rsi
        }
        
        return signal
    
    def train_model(self, training_data: pd.DataFrame):
        """
        Trainiert das ML-Modell mit historischen Daten
        """
        try:
            # TODO: Implement ML model training
            self.logger.info("Training high-risk AI model...")
            self.is_trained = True
            
        except Exception as e:
            self.logger.error(f"Error training model: {str(e)}")


if __name__ == "__main__":
    # Test the high-risk AI module
    ai = HighRiskAI()
    print("High Risk AI Module created successfully")
