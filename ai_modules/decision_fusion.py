"""
Decision Fusion Engine - Combines recommendations from both AI modules
Implements intelligent fusion of high-risk and low-risk trading signals
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import logging
from datetime import datetime
import os


class DecisionFusion:
    """
    Fusioniert Entscheidungen von beiden AI-Modulen zu finalen Trading-Signalen
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Fusion weights from environment variables
        self.high_risk_weight = float(os.getenv('HIGH_RISK_WEIGHT', 0.4))
        self.low_risk_weight = float(os.getenv('LOW_RISK_WEIGHT', 0.6))
        
        # Ensure weights sum to 1
        total_weight = self.high_risk_weight + self.low_risk_weight
        self.high_risk_weight /= total_weight
        self.low_risk_weight /= total_weight
        
        # Decision thresholds
        self.min_confidence_threshold = 0.6
        self.max_portfolio_risk = 0.3  # 30% of portfolio in risky positions
        self.max_daily_trades = 10
        
        # Position sizing parameters
        self.max_total_position_size = 0.95  # 95% of portfolio invested
        self.cash_reserve = 0.05  # 5% cash reserve
        
        self.logger.info(f"Decision Fusion initialized with weights: HR={self.high_risk_weight:.2f}, LR={self.low_risk_weight:.2f}")
    
    def fuse_decisions(self, high_risk_signals: List[Dict], 
                      low_risk_signals: List[Dict], crisis_level: float = 0.0) -> List[Dict]:
        """
        Hauptfunktion zur Fusion der beiden AI-Module
        """
        try:
            self.logger.info(f"Fusing {len(high_risk_signals)} high-risk and {len(low_risk_signals)} low-risk signals")
            
            # Adjust weights based on crisis level
            adjusted_weights = self._adjust_weights_for_crisis(crisis_level)
            
            # Combine and deduplicate signals
            combined_signals = self._combine_signals(high_risk_signals, low_risk_signals, adjusted_weights)
            
            # Apply portfolio constraints
            final_signals = self._apply_portfolio_constraints(combined_signals, crisis_level)
            
            # Rank and prioritize
            prioritized_signals = self._prioritize_signals(final_signals)
            
            # Apply final filters
            filtered_signals = self._apply_final_filters(prioritized_signals)
            
            self.logger.info(f"Generated {len(filtered_signals)} fused trading signals")
            
            return filtered_signals
            
        except Exception as e:
            self.logger.error(f"Error in decision fusion: {str(e)}")
            return []
    
    def _adjust_weights_for_crisis(self, crisis_level: float) -> Dict[str, float]:
        """
        Passt die Gewichtung basierend auf der Krisensituation an
        """
        # During crisis, increase low-risk weight
        crisis_adjustment = crisis_level * 0.3  # Max 30% adjustment
        
        adjusted_low_risk = min(0.9, self.low_risk_weight + crisis_adjustment)
        adjusted_high_risk = 1.0 - adjusted_low_risk
        
        return {
            'high_risk': adjusted_high_risk,
            'low_risk': adjusted_low_risk
        }
    
    def _combine_signals(self, high_risk_signals: List[Dict], 
                        low_risk_signals: List[Dict], weights: Dict) -> List[Dict]:
        """
        Kombiniert Signale von beiden Modulen
        """
        combined_signals = []
        processed_symbols = set()
        
        # Create lookup for easier access
        hr_signals_by_symbol = {signal['symbol']: signal for signal in high_risk_signals}
        lr_signals_by_symbol = {signal['symbol']: signal for signal in low_risk_signals}
        
        # Get all unique symbols
        all_symbols = set(hr_signals_by_symbol.keys()) | set(lr_signals_by_symbol.keys())
        
        for symbol in all_symbols:
            hr_signal = hr_signals_by_symbol.get(symbol)
            lr_signal = lr_signals_by_symbol.get(symbol)
            
            fused_signal = self._fuse_single_symbol(symbol, hr_signal, lr_signal, weights)
            
            if fused_signal:
                combined_signals.append(fused_signal)
                processed_symbols.add(symbol)
        
        return combined_signals
    
    def _fuse_single_symbol(self, symbol: str, hr_signal: Dict, 
                           lr_signal: Dict, weights: Dict) -> Dict:
        """
        Fusioniert Signale für ein einzelnes Symbol
        """
        # Both modules have signals
        if hr_signal and lr_signal:
            return self._fuse_conflicting_signals(symbol, hr_signal, lr_signal, weights)
        
        # Only high-risk signal
        elif hr_signal and not lr_signal:
            return self._process_single_module_signal(hr_signal, weights['high_risk'])
        
        # Only low-risk signal
        elif lr_signal and not hr_signal:
            return self._process_single_module_signal(lr_signal, weights['low_risk'])
        
        return None
    
    def _fuse_conflicting_signals(self, symbol: str, hr_signal: Dict, 
                                 lr_signal: Dict, weights: Dict) -> Dict:
        """
        Fusioniert widersprüchliche Signale von beiden Modulen
        """
        # Check if actions agree
        if hr_signal['action'] == lr_signal['action']:
            # Actions agree - combine with weights
            fused_confidence = (
                hr_signal['confidence'] * weights['high_risk'] +
                lr_signal['confidence'] * weights['low_risk']
            )
            
            fused_position_size = (
                hr_signal['position_size'] * weights['high_risk'] +
                lr_signal['position_size'] * weights['low_risk']
            )
            
            # Use more conservative risk management
            if hr_signal['action'] == 'buy':
                stop_loss = max(hr_signal['stop_loss'], lr_signal['stop_loss'])
                take_profit = min(hr_signal['take_profit'], lr_signal['take_profit'])
            else:  # sell
                stop_loss = min(hr_signal['stop_loss'], lr_signal['stop_loss'])
                take_profit = max(hr_signal['take_profit'], lr_signal['take_profit'])
            
            reasoning = f"Fusion: HR({hr_signal['reasoning'][:50]}...) + LR({lr_signal['reasoning'][:50]}...)"
            
            return {
                'symbol': symbol,
                'action': hr_signal['action'],
                'price': (hr_signal['price'] + lr_signal['price']) / 2,
                'confidence': fused_confidence,
                'position_size': fused_position_size,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'reasoning': reasoning,
                'ai_module': 'fused',
                'timestamp': datetime.now(),
                'hr_confidence': hr_signal['confidence'],
                'lr_confidence': lr_signal['confidence'],
                'fusion_type': 'agreement'
            }
        
        else:
            # Actions disagree - resolve conflict
            return self._resolve_conflicting_actions(symbol, hr_signal, lr_signal, weights)
    
    def _resolve_conflicting_actions(self, symbol: str, hr_signal: Dict, 
                                   lr_signal: Dict, weights: Dict) -> Dict:
        """
        Löst widersprüchliche Aktionen auf
        """
        # Calculate weighted confidence for each action
        hr_weighted_confidence = hr_signal['confidence'] * weights['high_risk']
        lr_weighted_confidence = lr_signal['confidence'] * weights['low_risk']
        
        # Choose action with higher weighted confidence
        if hr_weighted_confidence > lr_weighted_confidence:
            dominant_signal = hr_signal
            confidence_ratio = hr_weighted_confidence / (hr_weighted_confidence + lr_weighted_confidence)
        else:
            dominant_signal = lr_signal
            confidence_ratio = lr_weighted_confidence / (hr_weighted_confidence + lr_weighted_confidence)
        
        # Reduce position size due to disagreement
        reduced_position_size = dominant_signal['position_size'] * confidence_ratio * 0.7
        
        # More conservative risk management due to uncertainty
        if dominant_signal['action'] == 'buy':
            conservative_stop_loss = dominant_signal['price'] * 0.97  # 3% stop loss
            conservative_take_profit = dominant_signal['price'] * 1.06  # 6% take profit
        else:
            conservative_stop_loss = dominant_signal['price'] * 1.03
            conservative_take_profit = dominant_signal['price'] * 0.94
        
        reasoning = f"Conflict resolved: {dominant_signal['ai_module']} dominant (HR: {hr_signal['action']}, LR: {lr_signal['action']})"
        
        return {
            'symbol': symbol,
            'action': dominant_signal['action'],
            'price': dominant_signal['price'],
            'confidence': confidence_ratio * 0.8,  # Reduce confidence due to disagreement
            'position_size': reduced_position_size,
            'stop_loss': conservative_stop_loss,
            'take_profit': conservative_take_profit,
            'reasoning': reasoning,
            'ai_module': 'fused',
            'timestamp': datetime.now(),
            'hr_confidence': hr_signal['confidence'],
            'lr_confidence': lr_signal['confidence'],
            'fusion_type': 'conflict_resolved'
        }
    
    def _process_single_module_signal(self, signal: Dict, weight: float) -> Dict:
        """
        Verarbeitet Signal von nur einem Modul
        """
        # Adjust confidence based on module weight
        adjusted_confidence = signal['confidence'] * weight
        
        # Reduce position size for single-module signals
        adjusted_position_size = signal['position_size'] * weight * 0.8
        
        if adjusted_confidence < self.min_confidence_threshold:
            return None
        
        fused_signal = signal.copy()
        fused_signal.update({
            'confidence': adjusted_confidence,
            'position_size': adjusted_position_size,
            'ai_module': f"fused_{signal['ai_module']}",
            'fusion_type': 'single_module'
        })
        
        return fused_signal
    
    def _apply_portfolio_constraints(self, signals: List[Dict], crisis_level: float) -> List[Dict]:
        """
        Wendet Portfolio-Beschränkungen an
        """
        # Adjust max risk based on crisis
        max_risk = self.max_portfolio_risk * (1.0 - crisis_level * 0.5)
        
        # Separate buy and sell signals
        buy_signals = [s for s in signals if s['action'] == 'buy']
        sell_signals = [s for s in signals if s['action'] == 'sell']
        
        # Apply position size constraints to buy signals
        total_position_size = sum(s['position_size'] for s in buy_signals)
        
        if total_position_size > self.max_total_position_size:
            # Scale down all positions proportionally
            scale_factor = self.max_total_position_size / total_position_size
            for signal in buy_signals:
                signal['position_size'] *= scale_factor
                signal['reasoning'] += f" (Scaled by {scale_factor:.2f})"
        
        # Calculate risk allocation
        high_risk_allocation = sum(s['position_size'] for s in buy_signals 
                                 if 'high_risk' in s.get('ai_module', ''))
        
        if high_risk_allocation > max_risk:
            # Reduce high-risk positions
            scale_factor = max_risk / high_risk_allocation if high_risk_allocation > 0 else 1.0
            for signal in buy_signals:
                if 'high_risk' in signal.get('ai_module', ''):
                    signal['position_size'] *= scale_factor
                    signal['reasoning'] += f" (Risk-adjusted by {scale_factor:.2f})"
        
        return buy_signals + sell_signals
    
    def _prioritize_signals(self, signals: List[Dict]) -> List[Dict]:
        """
        Priorisiert Signale basierend auf verschiedenen Faktoren
        """
        def calculate_priority_score(signal):
            base_score = signal['confidence']
            
            # Bonus for agreement signals
            if signal.get('fusion_type') == 'agreement':
                base_score += 0.2
            
            # Bonus for low-risk signals during high volatility
            if 'low_risk' in signal.get('ai_module', ''):
                base_score += 0.1
            
            # Penalty for conflict-resolved signals
            if signal.get('fusion_type') == 'conflict_resolved':
                base_score -= 0.1
            
            # Position size factor
            base_score += signal['position_size'] * 0.5
            
            return base_score
        
        # Sort by priority score
        signals.sort(key=calculate_priority_score, reverse=True)
        
        return signals
    
    def _apply_final_filters(self, signals: List[Dict]) -> List[Dict]:
        """
        Wendet finale Filter an
        """
        filtered_signals = []
        
        # Limit number of daily trades
        buy_count = 0
        sell_count = 0
        
        for signal in signals:
            # Check confidence threshold
            if signal['confidence'] < self.min_confidence_threshold:
                continue
            
            # Check trade limits
            if signal['action'] == 'buy' and buy_count >= self.max_daily_trades:
                continue
            elif signal['action'] == 'sell' and sell_count >= self.max_daily_trades:
                continue
            
            # Check position size
            if signal['position_size'] < 0.01:  # Minimum 1% position
                continue
            
            filtered_signals.append(signal)
            
            if signal['action'] == 'buy':
                buy_count += 1
            else:
                sell_count += 1
        
        return filtered_signals
    
    def analyze_fusion_performance(self, historical_signals: List[Dict], 
                                 actual_returns: Dict) -> Dict:
        """
        Analysiert die Performance der Fusion-Entscheidungen
        """
        performance_metrics = {
            'total_signals': len(historical_signals),
            'agreement_signals': 0,
            'conflict_signals': 0,
            'single_module_signals': 0,
            'avg_confidence': 0.0,
            'successful_trades': 0,
            'total_return': 0.0
        }
        
        if not historical_signals:
            return performance_metrics
        
        # Analyze signal types
        for signal in historical_signals:
            fusion_type = signal.get('fusion_type', 'unknown')
            
            if fusion_type == 'agreement':
                performance_metrics['agreement_signals'] += 1
            elif fusion_type == 'conflict_resolved':
                performance_metrics['conflict_signals'] += 1
            elif fusion_type == 'single_module':
                performance_metrics['single_module_signals'] += 1
        
        # Calculate average confidence
        performance_metrics['avg_confidence'] = np.mean([s['confidence'] for s in historical_signals])
        
        # TODO: Implement actual return analysis based on historical performance
        
        return performance_metrics
    
    def get_fusion_statistics(self) -> Dict:
        """
        Gibt aktuelle Fusion-Statistiken zurück
        """
        return {
            'high_risk_weight': self.high_risk_weight,
            'low_risk_weight': self.low_risk_weight,
            'min_confidence_threshold': self.min_confidence_threshold,
            'max_portfolio_risk': self.max_portfolio_risk,
            'max_daily_trades': self.max_daily_trades,
            'cash_reserve': self.cash_reserve
        }


if __name__ == "__main__":
    # Test the decision fusion engine
    fusion = DecisionFusion()
    print("Decision Fusion Engine created successfully")
    print(f"Fusion statistics: {fusion.get_fusion_statistics()}")