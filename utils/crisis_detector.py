"""
Crisis Detector - Detects market downturns and economic indicators
Analyzes economic data to adjust trading strategies during crisis periods
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime, timedelta
import yfinance as yf
import requests


class CrisisDetector:
    """
    Erkennt Wirtschaftskrisen und Markteinbrüche zur Anpassung der Trading-Strategien
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Crisis indicators and thresholds
        self.vix_crisis_threshold = 30  # VIX above 30 indicates high fear
        self.market_drop_threshold = -0.1  # 10% market drop
        self.volatility_threshold = 0.03  # 3% daily volatility
        self.correlation_threshold = 0.8  # High correlation indicates contagion
        
        # Economic indicators to monitor
        self.crisis_indicators = {
            '^VIX': 'Volatility Index',
            '^TNX': '10-Year Treasury Yield', 
            '^DXY': 'US Dollar Index',
            'CL=F': 'Crude Oil',
            'GC=F': 'Gold',
            '^GSPC': 'S&P 500',
            '^IXIC': 'NASDAQ',
            '^DJI': 'Dow Jones'
        }
        
        # Historical crisis patterns
        self.crisis_patterns = {
            'flash_crash': {'duration': 1, 'severity': 3.0, 'recovery_time': 30},
            'correction': {'duration': 30, 'severity': 2.0, 'recovery_time': 90},
            'bear_market': {'duration': 365, 'severity': 2.5, 'recovery_time': 720},
            'financial_crisis': {'duration': 720, 'severity': 3.0, 'recovery_time': 1800}
        }
        
        self.logger.info("Crisis Detector initialized")
    
    def detect_crisis(self) -> float:
        """
        Hauptfunktion zur Krisenerkennung
        Gibt einen Krisenlevel zwischen 0.0 (keine Krise) und 1.0 (schwere Krise) zurück
        """
        try:
            crisis_level = 0.0
            
            # Analyze market indicators
            market_crisis_level = self._analyze_market_indicators()
            crisis_level = max(crisis_level, market_crisis_level)
            
            # Analyze volatility patterns
            volatility_crisis_level = self._analyze_volatility_patterns()
            crisis_level = max(crisis_level, volatility_crisis_level)
            
            # Analyze correlation patterns
            correlation_crisis_level = self._analyze_correlation_patterns()
            crisis_level = max(crisis_level, correlation_crisis_level)
            
            # Analyze economic indicators
            economic_crisis_level = self._analyze_economic_indicators()
            crisis_level = max(crisis_level, economic_crisis_level)
            
            # Check historical crisis patterns
            pattern_crisis_level = self._check_crisis_patterns()
            crisis_level = max(crisis_level, pattern_crisis_level)
            
            # Cap at 1.0
            crisis_level = min(crisis_level, 1.0)
            
            self.logger.info(f"Current crisis level: {crisis_level:.3f}")
            
            return crisis_level
            
        except Exception as e:
            self.logger.error(f"Error detecting crisis: {str(e)}")
            return 0.0
    
    def _analyze_market_indicators(self) -> float:
        """
        Analysiert Marktindikatoren für Krisensignale
        """
        crisis_level = 0.0
        
        try:
            # Get market data
            market_symbols = ['^GSPC', '^IXIC', '^DJI', '^VIX']
            market_data = {}
            
            for symbol in market_symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='30d')
                    if not hist.empty:
                        market_data[symbol] = hist
                except Exception as e:
                    self.logger.warning(f"Could not fetch data for {symbol}: {str(e)}")
            
            # Analyze VIX (Fear Index)
            if '^VIX' in market_data:
                vix_data = market_data['^VIX']
                current_vix = vix_data['Close'].iloc[-1]
                
                if current_vix > self.vix_crisis_threshold:
                    vix_crisis = min((current_vix - self.vix_crisis_threshold) / 50, 1.0)
                    crisis_level = max(crisis_level, vix_crisis)
                    self.logger.info(f"VIX crisis signal: {current_vix:.2f} (threshold: {self.vix_crisis_threshold})")
            
            # Analyze market drops
            for symbol in ['^GSPC', '^IXIC', '^DJI']:
                if symbol in market_data:
                    market = market_data[symbol]
                    
                    # Calculate recent performance
                    current_price = market['Close'].iloc[-1]
                    recent_high = market['Close'].tail(30).max()
                    drop = (current_price - recent_high) / recent_high
                    
                    if drop < self.market_drop_threshold:
                        drop_crisis = min(abs(drop) / 0.3, 1.0)  # Scale up to 30% drop
                        crisis_level = max(crisis_level, drop_crisis)
                        self.logger.info(f"{symbol} drop crisis signal: {drop:.3f}")
            
        except Exception as e:
            self.logger.error(f"Error analyzing market indicators: {str(e)}")
        
        return crisis_level
    
    def _analyze_volatility_patterns(self) -> float:
        """
        Analysiert Volatilitätsmuster
        """
        crisis_level = 0.0
        
        try:
            # Get S&P 500 data for volatility analysis
            sp500 = yf.Ticker('^GSPC')
            hist = sp500.history(period='60d')
            
            if hist.empty:
                return 0.0
            
            # Calculate daily returns and volatility
            returns = hist['Close'].pct_change().dropna()
            
            # Current volatility (20-day rolling)
            current_volatility = returns.tail(20).std()
            
            # Historical average volatility
            avg_volatility = returns.std()
            
            # Volatility spike detection
            if current_volatility > avg_volatility * 2:
                vol_crisis = min(current_volatility / (avg_volatility * 3), 1.0)
                crisis_level = max(crisis_level, vol_crisis)
                self.logger.info(f"Volatility crisis signal: {current_volatility:.4f} vs avg {avg_volatility:.4f}")
            
            # Check for extreme daily moves
            recent_returns = returns.tail(5)
            extreme_moves = (abs(recent_returns) > 0.03).sum()  # 3%+ daily moves
            
            if extreme_moves >= 3:  # 3 or more extreme moves in 5 days
                extreme_crisis = min(extreme_moves / 5, 1.0)
                crisis_level = max(crisis_level, extreme_crisis)
                self.logger.info(f"Extreme moves crisis signal: {extreme_moves} extreme moves in 5 days")
            
        except Exception as e:
            self.logger.error(f"Error analyzing volatility patterns: {str(e)}")
        
        return crisis_level
    
    def _analyze_correlation_patterns(self) -> float:
        """
        Analysiert Korrelationsmuster zwischen Assets
        """
        crisis_level = 0.0
        
        try:
            # Get data for correlation analysis
            symbols = ['^GSPC', '^IXIC', '^DJI', 'GC=F', 'CL=F']
            correlation_data = {}
            
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='30d')
                    if not hist.empty:
                        correlation_data[symbol] = hist['Close'].pct_change().dropna()
                except:
                    continue
            
            if len(correlation_data) >= 3:
                # Create correlation matrix
                df = pd.DataFrame(correlation_data)
                correlation_matrix = df.corr()
                
                # Check for unusually high correlations (crisis contagion)
                avg_correlation = correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].mean()
                
                if avg_correlation > self.correlation_threshold:
                    corr_crisis = min((avg_correlation - self.correlation_threshold) / (1 - self.correlation_threshold), 1.0)
                    crisis_level = max(crisis_level, corr_crisis)
                    self.logger.info(f"Correlation crisis signal: avg correlation {avg_correlation:.3f}")
            
        except Exception as e:
            self.logger.error(f"Error analyzing correlation patterns: {str(e)}")
        
        return crisis_level
    
    def _analyze_economic_indicators(self) -> float:
        """
        Analysiert wirtschaftliche Indikatoren
        """
        crisis_level = 0.0
        
        try:
            # Analyze yield curve (10Y Treasury)
            tnx = yf.Ticker('^TNX')
            tnx_hist = tnx.history(period='60d')
            
            if not tnx_hist.empty:
                current_yield = tnx_hist['Close'].iloc[-1]
                
                # Very low yields can indicate economic stress
                if current_yield < 1.0:  # Below 1%
                    yield_crisis = min((1.0 - current_yield) / 1.0, 1.0)
                    crisis_level = max(crisis_level, yield_crisis * 0.5)  # Lower weight
                    self.logger.info(f"Low yield crisis signal: {current_yield:.3f}%")
            
            # Analyze USD strength (crisis often strengthens USD)
            dxy = yf.Ticker('^DXY')
            dxy_hist = dxy.history(period='30d')
            
            if not dxy_hist.empty:
                current_dxy = dxy_hist['Close'].iloc[-1]
                dxy_change = (current_dxy - dxy_hist['Close'].iloc[0]) / dxy_hist['Close'].iloc[0]
                
                # Rapid USD strengthening can indicate flight to safety
                if dxy_change > 0.05:  # 5% increase in USD
                    usd_crisis = min(dxy_change / 0.1, 1.0) * 0.3  # Lower weight
                    crisis_level = max(crisis_level, usd_crisis)
                    self.logger.info(f"USD strength crisis signal: {dxy_change:.3f}")
            
        except Exception as e:
            self.logger.error(f"Error analyzing economic indicators: {str(e)}")
        
        return crisis_level
    
    def _check_crisis_patterns(self) -> float:
        """
        Überprüft historische Krisenmuster
        """
        crisis_level = 0.0
        
        try:
            # Get historical crisis data from database
            from data.market_data import MarketDataManager
            data_manager = MarketDataManager()
            
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            
            crisis_events = data_manager.get_crisis_events(start_date, end_date)
            
            if not crisis_events.empty:
                # Check if we're currently in a known crisis period
                current_date = datetime.now().date()
                
                for _, event in crisis_events.iterrows():
                    event_start = pd.to_datetime(event['start_date']).date()
                    event_end = pd.to_datetime(event['end_date']).date() if event['end_date'] else current_date
                    
                    if event_start <= current_date <= event_end:
                        # We're in a known crisis period
                        pattern_crisis = event['severity'] / 3.0  # Normalize to 0-1
                        crisis_level = max(crisis_level, pattern_crisis)
                        self.logger.info(f"Historical crisis pattern: {event['event_name']} (severity: {event['severity']})")
            
        except Exception as e:
            self.logger.error(f"Error checking crisis patterns: {str(e)}")
        
        return crisis_level
    
    def get_crisis_details(self) -> Dict:
        """
        Gibt detaillierte Kriseinformationen zurück
        """
        try:
            details = {
                'crisis_level': self.detect_crisis(),
                'indicators': {},
                'recommendations': []
            }
            
            # Get current VIX
            try:
                vix = yf.Ticker('^VIX')
                vix_hist = vix.history(period='5d')
                if not vix_hist.empty:
                    details['indicators']['vix'] = {
                        'current': vix_hist['Close'].iloc[-1],
                        'status': 'high' if vix_hist['Close'].iloc[-1] > 30 else 'normal'
                    }
            except:
                pass
            
            # Get market performance
            try:
                sp500 = yf.Ticker('^GSPC')
                sp500_hist = sp500.history(period='30d')
                if not sp500_hist.empty:
                    current = sp500_hist['Close'].iloc[-1]
                    month_ago = sp500_hist['Close'].iloc[0]
                    change = (current - month_ago) / month_ago
                    
                    details['indicators']['sp500_30d'] = {
                        'change': change,
                        'status': 'down' if change < -0.05 else 'stable'
                    }
            except:
                pass
            
            # Generate recommendations based on crisis level
            crisis_level = details['crisis_level']
            
            if crisis_level > 0.7:
                details['recommendations'] = [
                    'Reduce position sizes significantly',
                    'Increase cash reserves to 20%+',
                    'Focus on defensive assets',
                    'Avoid high-risk trades',
                    'Consider hedging strategies'
                ]
            elif crisis_level > 0.4:
                details['recommendations'] = [
                    'Reduce position sizes moderately',
                    'Increase cash reserves to 10-15%',
                    'Prefer low-risk AI signals',
                    'Tighten stop losses',
                    'Monitor markets closely'
                ]
            elif crisis_level > 0.2:
                details['recommendations'] = [
                    'Maintain normal position sizes',
                    'Keep standard cash reserves',
                    'Balance high and low risk signals',
                    'Stay alert for changes'
                ]
            else:
                details['recommendations'] = [
                    'Normal trading conditions',
                    'Can pursue growth opportunities',
                    'Consider slightly larger positions'
                ]
            
            return details
            
        except Exception as e:
            self.logger.error(f"Error getting crisis details: {str(e)}")
            return {'crisis_level': 0.0, 'indicators': {}, 'recommendations': []}
    
    def should_halt_trading(self) -> bool:
        """
        Bestimmt, ob Trading gestoppt werden sollte
        """
        crisis_level = self.detect_crisis()
        
        # Halt trading if crisis level is extremely high
        if crisis_level > 0.9:
            self.logger.warning(f"Trading halted due to extreme crisis level: {crisis_level:.3f}")
            return True
        
        return False
    
    def get_crisis_adjusted_weights(self) -> Dict[str, float]:
        """
        Gibt an Krise angepasste Gewichtungen für AI-Module zurück
        """
        crisis_level = self.detect_crisis()
        
        # During crisis, increase low-risk weight
        base_high_risk_weight = 0.4
        base_low_risk_weight = 0.6
        
        # Reduce high-risk weight during crisis
        crisis_adjustment = crisis_level * 0.3
        adjusted_high_risk = max(0.1, base_high_risk_weight - crisis_adjustment)
        adjusted_low_risk = 1.0 - adjusted_high_risk
        
        return {
            'high_risk_weight': adjusted_high_risk,
            'low_risk_weight': adjusted_low_risk,
            'crisis_level': crisis_level
        }


if __name__ == "__main__":
    # Test the crisis detector
    detector = CrisisDetector()
    
    crisis_level = detector.detect_crisis()
    print(f"Current crisis level: {crisis_level:.3f}")
    
    details = detector.get_crisis_details()
    print(f"Crisis details: {details}")
    
    should_halt = detector.should_halt_trading()
    print(f"Should halt trading: {should_halt}")
    
    weights = detector.get_crisis_adjusted_weights()
    print(f"Crisis-adjusted weights: {weights}")