"""
Low Risk AI Module - Conservative Trading Strategy
Implements value investing, dividend focus, and risk-minimized approaches
"""

import numpy as np
import pandas as pd
from ai_modules import indicators as ta
from typing import Dict, List, Tuple
import logging
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta


class LowRiskAI:
    """
    Risikoarmes AI-Modul für konservatives Trading
    Fokus auf langfristige Stabilität und Kapitalerhaltung
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.scaler = StandardScaler()
        self.model = GradientBoostingClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
        
        # Conservative trading parameters
        self.max_volatility = 0.025  # Maximum 2.5% daily volatility
        self.min_market_cap = 5e9  # Minimum 5B market cap
        self.min_pe_ratio = 5  # Minimum P/E ratio
        self.max_pe_ratio = 25  # Maximum P/E ratio
        self.min_dividend_yield = 0.02  # Minimum 2% dividend yield
        
        # Risk parameters
        self.max_position_size = 0.08  # 8% of portfolio per position
        self.stop_loss_percent = 0.05  # 5% stop loss
        self.take_profit_percent = 0.10  # 10% take profit
        
        # Preferred sectors for conservative investing
        self.safe_sectors = [
            'utilities', 'consumer_staples', 'healthcare', 
            'telecommunications', 'real_estate'
        ]
        
        # Blue chip stocks (examples)
        self.blue_chip_stocks = [
            'AAPL', 'MSFT', 'JNJ', 'PG', 'KO', 'PEP', 'WMT', 'VZ',
            'T', 'XOM', 'CVX', 'JPM', 'BAC', 'DIS', 'IBM'
        ]
        
        # Safe ETFs
        self.safe_etfs = [
            'SPY', 'VOO', 'VTI', 'VXUS', 'BND', 'VTEB', 'VYM', 'SCHD'
        ]
        
        self.logger.info("Low Risk AI Module initialized")
    
    def calculate_fundamental_indicators(self, symbol: str, market_data: Dict) -> Dict:
        """
        Berechnet fundamentale Kennzahlen für die Bewertung
        """
        indicators = {}
        
        if symbol not in market_data:
            return indicators
        
        data = market_data[symbol]
        
        # Basic valuation metrics
        indicators['pe_ratio'] = data.get('pe_ratio', 0)
        indicators['market_cap'] = data.get('market_cap', 0)
        indicators['price'] = data.get('price', 0)
        
        # Calculate additional metrics if possible
        # Note: In a real implementation, you would fetch these from financial APIs
        indicators['pb_ratio'] = data.get('pb_ratio', 0)  # Price-to-Book
        indicators['dividend_yield'] = data.get('dividend_yield', 0)
        indicators['debt_to_equity'] = data.get('debt_to_equity', 0)
        indicators['roe'] = data.get('roe', 0)  # Return on Equity
        indicators['current_ratio'] = data.get('current_ratio', 0)
        
        return indicators
    
    def calculate_quality_score(self, symbol: str, fundamental_data: Dict, 
                               technical_data: pd.DataFrame) -> float:
        """
        Berechnet einen Qualitätsscore für konservative Investments
        """
        score = 0.0
        
        # Fundamental quality checks
        pe_ratio = fundamental_data.get('pe_ratio', 0)
        market_cap = fundamental_data.get('market_cap', 0)
        dividend_yield = fundamental_data.get('dividend_yield', 0)
        
        # Market cap score (larger is better for stability)
        if market_cap > 50e9:  # > 50B
            score += 0.2
        elif market_cap > 10e9:  # > 10B
            score += 0.15
        elif market_cap > 5e9:  # > 5B
            score += 0.1
        
        # P/E ratio score (moderate is better)
        if 10 <= pe_ratio <= 20:
            score += 0.2
        elif 8 <= pe_ratio <= 25:
            score += 0.15
        elif 5 <= pe_ratio <= 30:
            score += 0.1
        
        # Dividend yield score
        if dividend_yield >= 0.04:  # >= 4%
            score += 0.2
        elif dividend_yield >= 0.02:  # >= 2%
            score += 0.15
        elif dividend_yield >= 0.01:  # >= 1%
            score += 0.1
        
        # Technical stability checks
        if len(technical_data) >= 50:
            volatility = technical_data['close'].pct_change().std()
            
            # Low volatility is preferred
            if volatility < 0.015:  # < 1.5%
                score += 0.2
            elif volatility < 0.025:  # < 2.5%
                score += 0.15
            elif volatility < 0.035:  # < 3.5%
                score += 0.1
            
            # Trend stability
            sma_50 = technical_data['close'].tail(50).mean()
            sma_200 = technical_data['close'].tail(min(200, len(technical_data))).mean()
            current_price = technical_data['close'].iloc[-1]
            
            # Price above long-term average
            if current_price > sma_200:
                score += 0.1
            
            # Upward trend
            if sma_50 > sma_200:
                score += 0.1
        
        # Blue chip bonus
        if symbol in self.blue_chip_stocks:
            score += 0.1
        
        # Safe ETF bonus
        if symbol in self.safe_etfs:
            score += 0.15
        
        return min(score, 1.0)  # Cap at 1.0
    
    def identify_safe_investments(self, market_data: Dict) -> List[str]:
        """
        Identifiziert sichere Investments basierend auf konservativen Kriterien
        """
        safe_investments = []
        
        for symbol, data in market_data.items():
            # Basic safety filters
            market_cap = data.get('market_cap', 0)
            pe_ratio = data.get('pe_ratio', 0)
            
            # Apply conservative filters
            if (market_cap >= self.min_market_cap and
                self.min_pe_ratio <= pe_ratio <= self.max_pe_ratio):
                safe_investments.append(symbol)
            
            # Always include safe ETFs and blue chips
            if symbol in self.safe_etfs or symbol in self.blue_chip_stocks:
                if symbol not in safe_investments:
                    safe_investments.append(symbol)
        
        return safe_investments
    
    def calculate_value_metrics(self, data: pd.DataFrame) -> Dict:
        """
        Berechnet Value-Investment Metriken
        """
        metrics = {}
        
        if len(data) < 50:
            return metrics
        
        current_price = data['close'].iloc[-1]
        
        # Support and resistance levels
        recent_data = data.tail(50)
        metrics['support_level'] = recent_data['low'].min()
        metrics['resistance_level'] = recent_data['high'].max()
        
        # Long-term averages
        metrics['sma_50'] = data['close'].tail(50).mean()
        metrics['sma_200'] = data['close'].tail(min(200, len(data))).mean()
        
        # Price position relative to ranges
        price_range = metrics['resistance_level'] - metrics['support_level']
        if price_range > 0:
            metrics['price_position'] = (current_price - metrics['support_level']) / price_range
        else:
            metrics['price_position'] = 0.5
        
        # Volatility metrics
        returns = data['close'].pct_change().dropna()
        metrics['volatility_30d'] = returns.tail(30).std()
        metrics['max_drawdown'] = self._calculate_max_drawdown(data['close'].tail(100))
        
        return metrics
    
    def _calculate_max_drawdown(self, prices: pd.Series) -> float:
        """
        Berechnet den maximalen Drawdown
        """
        if len(prices) < 2:
            return 0.0
        
        running_max = prices.expanding().max()
        drawdown = (prices - running_max) / running_max
        return abs(drawdown.min())
    
    def assess_entry_timing(self, data: pd.DataFrame, fundamentals: Dict) -> Dict:
        """
        Bewertet den optimalen Einstiegszeitpunkt
        """
        timing = {'score': 0.0, 'signals': []}
        
        if len(data) < 50:
            return timing
        
        current_price = data['close'].iloc[-1]
        sma_20 = data['close'].tail(20).mean()
        sma_50 = data['close'].tail(50).mean()
        
        # Technical timing signals
        if current_price < sma_20 * 0.98:  # Price below SMA20 (potential value)
            timing['score'] += 0.2
            timing['signals'].append('price_below_sma20')
        
        if current_price < sma_50 * 0.95:  # Price significantly below SMA50
            timing['score'] += 0.3
            timing['signals'].append('price_below_sma50')
        
        # RSI oversold condition
        if len(data) >= 14:
            rsi_series = pd.Series(ta.RSI(data['close'], timeperiod=14), index=data.index)
            rsi = rsi_series.iloc[-1]
            if rsi < 40:  # Conservative oversold level
                timing['score'] += 0.2
                timing['signals'].append('rsi_oversold')
        
        # Volume confirmation
        if 'volume' in data.columns and len(data) >= 20:
            avg_volume = data['volume'].tail(20).mean()
            current_volume = data['volume'].iloc[-1]
            if current_volume > avg_volume * 1.2:  # Above average volume
                timing['score'] += 0.1
                timing['signals'].append('volume_confirmation')
        
        # Fundamental value check
        pe_ratio = fundamentals.get('pe_ratio', 0)
        if 0 < pe_ratio < 15:  # Undervalued P/E
            timing['score'] += 0.2
            timing['signals'].append('undervalued_pe')
        
        return timing
    
    def generate_signals(self, market_data: Dict, crisis_level: float = 0.0) -> List[Dict]:
        """
        Generiert konservative Trading-Signale
        """
        signals = []
        
        try:
            # Increase conservatism during crisis
            crisis_adjustment = 1.0 + crisis_level * 0.5  # More conservative during crisis
            
            # Get safe investments
            safe_investments = self.identify_safe_investments(market_data)
            
            for symbol in safe_investments:
                try:
                    # Get historical data
                    from data.market_data import MarketDataManager
                    data_manager = MarketDataManager()
                    hist_data = data_manager.get_historical_data(symbol, days=252)  # 1 year
                    
                    if hist_data.empty:
                        continue
                    
                    # Calculate fundamental indicators
                    fundamentals = self.calculate_fundamental_indicators(symbol, market_data)
                    
                    # Calculate quality score
                    quality_score = self.calculate_quality_score(symbol, fundamentals, hist_data)
                    
                    # Calculate value metrics
                    value_metrics = self.calculate_value_metrics(hist_data)
                    
                    # Assess entry timing
                    timing = self.assess_entry_timing(hist_data, fundamentals)
                    
                    # Generate signal if quality and timing are good
                    signal = self._generate_conservative_signal(
                        symbol, hist_data, fundamentals, quality_score, 
                        value_metrics, timing, crisis_adjustment
                    )
                    
                    if signal:
                        signals.append(signal)
                        
                except Exception as e:
                    self.logger.warning(f"Error analyzing {symbol}: {str(e)}")
            
            # Sort by quality score and timing
            signals.sort(key=lambda x: x['quality_score'] * x['timing_score'], reverse=True)
            
            self.logger.info(f"Generated {len(signals)} low-risk signals")
            
        except Exception as e:
            self.logger.error(f"Error generating low-risk signals: {str(e)}")
        
        return signals[:5]  # Return top 5 signals
    
    def _generate_conservative_signal(self, symbol: str, data: pd.DataFrame,
                                    fundamentals: Dict, quality_score: float,
                                    value_metrics: Dict, timing: Dict,
                                    crisis_adjustment: float) -> Dict:
        """
        Generiert ein konservatives Trading-Signal
        """
        # Minimum thresholds for conservative trading
        min_quality_score = 0.6 * crisis_adjustment
        min_timing_score = 0.4 * crisis_adjustment
        
        if quality_score < min_quality_score or timing['score'] < min_timing_score:
            return None
        
        current_price = data['close'].iloc[-1]
        
        # Calculate position size (more conservative during crisis)
        base_position_size = self.max_position_size * quality_score
        position_size = base_position_size / crisis_adjustment
        
        # Conservative risk management
        stop_loss = current_price * (1 - self.stop_loss_percent * crisis_adjustment)
        take_profit = current_price * (1 + self.take_profit_percent / crisis_adjustment)
        
        # Build reasoning
        reasoning_parts = [
            f"Quality score: {quality_score:.2f}",
            f"Timing signals: {', '.join(timing['signals'])}",
            f"Max drawdown: {value_metrics.get('max_drawdown', 0):.3f}"
        ]
        
        if fundamentals.get('dividend_yield', 0) > 0:
            reasoning_parts.append(f"Dividend yield: {fundamentals['dividend_yield']:.2%}")
        
        signal = {
            'symbol': symbol,
            'action': 'buy',  # Conservative module primarily suggests buys
            'price': current_price,
            'confidence': (quality_score + timing['score']) / 2,
            'position_size': position_size,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'reasoning': '; '.join(reasoning_parts),
            'ai_module': 'low_risk',
            'timestamp': datetime.now(),
            'quality_score': quality_score,
            'timing_score': timing['score'],
            'pe_ratio': fundamentals.get('pe_ratio', 0),
            'market_cap': fundamentals.get('market_cap', 0),
            'dividend_yield': fundamentals.get('dividend_yield', 0),
            'volatility': value_metrics.get('volatility_30d', 0)
        }
        
        return signal
    
    def evaluate_hold_decisions(self, current_positions: List[Dict]) -> List[Dict]:
        """
        Bewertet bestehende Positionen für Hold/Sell Entscheidungen
        """
        hold_signals = []
        
        for position in current_positions:
            symbol = position['symbol']
            entry_price = position['entry_price']
            current_price = position['current_price']
            
            # Calculate return
            return_pct = (current_price - entry_price) / entry_price
            
            # Conservative hold/sell logic
            action = 'hold'
            
            # Take profit at conservative levels
            if return_pct > 0.15:  # 15% profit
                action = 'sell'
                reasoning = "Conservative profit taking at 15%"
            
            # Stop loss
            elif return_pct < -0.05:  # 5% loss
                action = 'sell'
                reasoning = "Stop loss triggered"
            
            # Hold for dividend stocks
            elif position.get('dividend_yield', 0) > 0.03:  # 3%+ dividend
                action = 'hold'
                reasoning = "Holding for dividend income"
            
            else:
                reasoning = "Maintaining position"
            
            if action != 'hold':
                signal = {
                    'symbol': symbol,
                    'action': action,
                    'price': current_price,
                    'confidence': 0.8,
                    'reasoning': reasoning,
                    'ai_module': 'low_risk',
                    'timestamp': datetime.now()
                }
                hold_signals.append(signal)
        
        return hold_signals
    
    def train_model(self, training_data: pd.DataFrame):
        """
        Trainiert das ML-Modell mit historischen Daten
        """
        try:
            # TODO: Implement ML model training for conservative strategies
            self.logger.info("Training low-risk AI model...")
            self.is_trained = True
            
        except Exception as e:
            self.logger.error(f"Error training model: {str(e)}")


if __name__ == "__main__":
    # Test the low-risk AI module
    ai = LowRiskAI()
    print("Low Risk AI Module created successfully")

