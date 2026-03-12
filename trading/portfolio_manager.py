"""
Portfolio Manager - Handles portfolio tracking, position sizing, and risk management
Manages the trading portfolio and tracks performance metrics
"""

import os
import sqlite3
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
import json


class PortfolioManager:
    """
    Verwaltet das Trading-Portfolio mit Risikomanagement und Performance-Tracking
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Database setup
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        self.db_path = os.path.join(self.data_dir, 'portfolio.db')
        
        # Portfolio configuration
        self.initial_balance = float(os.getenv('PORTFOLIO_INITIAL_BALANCE', 10000))
        self.max_position_size = float(os.getenv('MAX_POSITION_SIZE', 0.1))
        self.cash_reserve = 0.05  # 5% cash reserve
        
        # Risk management parameters
        self.max_portfolio_risk = 0.02  # 2% VaR
        self.max_sector_exposure = 0.3  # 30% per sector
        self.max_correlation = 0.7  # Maximum correlation between positions
        
        # Initialize database and portfolio
        self._init_database()
        self._init_portfolio()
        
        self.logger.info("Portfolio Manager initialized")
    
    def _init_database(self):
        """
        Initialisiert die Portfolio-Datenbank
        """
        os.makedirs(self.data_dir, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Portfolio summary table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolio_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_value REAL,
                cash_balance REAL,
                invested_amount REAL,
                total_return REAL,
                daily_return REAL,
                positions_count INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date)
            )
        ''')
        
        # Current positions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS current_positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL UNIQUE,
                quantity REAL,
                entry_price REAL,
                current_price REAL,
                entry_date DATE,
                position_value REAL,
                unrealized_pnl REAL,
                sector TEXT,
                ai_module TEXT,
                stop_loss REAL,
                take_profit REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Trade history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trade_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                action TEXT NOT NULL,
                quantity REAL,
                price REAL,
                total_amount REAL,
                commission REAL,
                trade_date TIMESTAMP,
                ai_module TEXT,
                reasoning TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Performance metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_return REAL,
                sharpe_ratio REAL,
                max_drawdown REAL,
                volatility REAL,
                win_rate REAL,
                avg_trade_return REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        self.logger.info("Portfolio database initialized")
    
    def _init_portfolio(self):
        """
        Initialisiert das Portfolio mit Startkapital
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if portfolio already exists
        cursor.execute('SELECT COUNT(*) FROM portfolio_summary')
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Initialize with starting balance
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute('''
                INSERT INTO portfolio_summary 
                (date, total_value, cash_balance, invested_amount, total_return, daily_return, positions_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (today, self.initial_balance, self.initial_balance, 0, 0, 0, 0))
            
            self.logger.info(f"Portfolio initialized with {self.initial_balance} starting balance")
        
        conn.commit()
        conn.close()
    
    def get_portfolio_summary(self) -> Dict:
        """
        Gibt eine Zusammenfassung des aktuellen Portfolios zurück
        """
        conn = sqlite3.connect(self.db_path)
        
        # Get latest portfolio summary
        summary_query = '''
            SELECT total_value, cash_balance, invested_amount, total_return, positions_count
            FROM portfolio_summary
            ORDER BY date DESC
            LIMIT 1
        '''
        summary_df = pd.read_sql_query(summary_query, conn)
        
        # Get current positions
        positions_query = '''
            SELECT symbol, quantity, entry_price, current_price, position_value, 
                   unrealized_pnl, sector, ai_module
            FROM current_positions
        '''
        positions_df = pd.read_sql_query(positions_query, conn)
        
        conn.close()
        
        # Calculate additional metrics
        if not summary_df.empty:
            portfolio_summary = {
                'total_value': summary_df.iloc[0]['total_value'],
                'cash_balance': summary_df.iloc[0]['cash_balance'],
                'invested_amount': summary_df.iloc[0]['invested_amount'],
                'total_return': summary_df.iloc[0]['total_return'],
                'total_return_pct': summary_df.iloc[0]['total_return'] / self.initial_balance,
                'positions_count': summary_df.iloc[0]['positions_count'],
                'positions': positions_df.to_dict('records') if not positions_df.empty else []
            }
        else:
            portfolio_summary = {
                'total_value': self.initial_balance,
                'cash_balance': self.initial_balance,
                'invested_amount': 0,
                'total_return': 0,
                'total_return_pct': 0,
                'positions_count': 0,
                'positions': []
            }
        
        return portfolio_summary
    
    def calculate_position_size(self, signal: Dict, current_portfolio: Dict) -> float:
        """
        Berechnet die optimale Positionsgröße basierend auf Risikomanagement
        """
        # Base position size from signal
        base_position_size = signal.get('position_size', 0.05)
        
        # Available cash for investment
        available_cash = current_portfolio['cash_balance'] * (1 - self.cash_reserve)
        
        # Maximum position value based on portfolio constraints
        max_position_value = current_portfolio['total_value'] * self.max_position_size
        
        # Calculate actual position value
        signal_price = signal['price']
        base_position_value = base_position_size * current_portfolio['total_value']
        
        # Apply constraints
        constrained_position_value = min(
            base_position_value,
            max_position_value,
            available_cash
        )
        
        # Calculate quantity
        if signal_price > 0:
            quantity = constrained_position_value / signal_price
        else:
            quantity = 0
        
        return quantity
    
    def execute_trade(self, signal: Dict) -> bool:
        """
        Führt einen Trade aus und aktualisiert das Portfolio
        """
        try:
            symbol = signal['symbol']
            action = signal['action']
            price = signal['price']
            
            portfolio = self.get_portfolio_summary()
            
            if action == 'buy':
                return self._execute_buy_order(signal, portfolio)
            elif action == 'sell':
                return self._execute_sell_order(signal, portfolio)
            else:
                self.logger.warning(f"Unknown action: {action}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error executing trade for {signal.get('symbol', 'unknown')}: {str(e)}")
            return False
    
    def _execute_buy_order(self, signal: Dict, portfolio: Dict) -> bool:
        """
        Führt eine Kauforder aus
        """
        symbol = signal['symbol']
        price = signal['price']
        
        # Calculate position size
        quantity = self.calculate_position_size(signal, portfolio)
        
        if quantity <= 0:
            self.logger.warning(f"Invalid quantity {quantity} for buy order {symbol}")
            return False
        
        total_cost = quantity * price
        commission = total_cost * 0.001  # 0.1% commission
        total_amount = total_cost + commission
        
        # Check if we have enough cash
        if total_amount > portfolio['cash_balance']:
            self.logger.warning(f"Insufficient cash for {symbol}: need {total_amount}, have {portfolio['cash_balance']}")
            return False
        
        # Execute the trade
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Add or update position
            cursor.execute('''
                INSERT OR REPLACE INTO current_positions 
                (symbol, quantity, entry_price, current_price, entry_date, position_value, 
                 unrealized_pnl, sector, ai_module, stop_loss, take_profit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol, quantity, price, price, datetime.now().strftime('%Y-%m-%d'),
                total_cost, 0, signal.get('sector', 'unknown'), 
                signal.get('ai_module', 'unknown'),
                signal.get('stop_loss', price * 0.95),
                signal.get('take_profit', price * 1.1)
            ))
            
            # Record trade
            cursor.execute('''
                INSERT INTO trade_history 
                (symbol, action, quantity, price, total_amount, commission, trade_date, ai_module, reasoning)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol, 'buy', quantity, price, total_amount, commission, 
                datetime.now(), signal.get('ai_module', 'unknown'),
                signal.get('reasoning', 'No reasoning provided')
            ))
            
            conn.commit()
            
            self.logger.info(f"Executed buy order: {quantity:.4f} shares of {symbol} at {price:.2f}")
            return True
            
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Database error executing buy order: {str(e)}")
            return False
        finally:
            conn.close()
    
    def _execute_sell_order(self, signal: Dict, portfolio: Dict) -> bool:
        """
        Führt eine Verkaufsorder aus
        """
        symbol = signal['symbol']
        price = signal['price']
        
        # Check if we have the position
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT quantity, entry_price FROM current_positions WHERE symbol = ?', (symbol,))
        position = cursor.fetchone()
        
        if not position:
            self.logger.warning(f"No position found for {symbol} to sell")
            conn.close()
            return False
        
        quantity, entry_price = position
        
        total_proceeds = quantity * price
        commission = total_proceeds * 0.001  # 0.1% commission
        net_proceeds = total_proceeds - commission
        
        # Calculate P&L
        pnl = (price - entry_price) * quantity - commission
        
        try:
            # Remove position
            cursor.execute('DELETE FROM current_positions WHERE symbol = ?', (symbol,))
            
            # Record trade
            cursor.execute('''
                INSERT INTO trade_history 
                (symbol, action, quantity, price, total_amount, commission, trade_date, ai_module, reasoning)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol, 'sell', quantity, price, net_proceeds, commission,
                datetime.now(), signal.get('ai_module', 'unknown'),
                signal.get('reasoning', 'No reasoning provided')
            ))
            
            conn.commit()
            
            self.logger.info(f"Executed sell order: {quantity:.4f} shares of {symbol} at {price:.2f}, P&L: {pnl:.2f}")
            return True
            
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Database error executing sell order: {str(e)}")
            return False
        finally:
            conn.close()
    
    def update_portfolio(self):
        """
        Aktualisiert das Portfolio mit aktuellen Marktpreisen
        """
        try:
            # Get current positions
            conn = sqlite3.connect(self.db_path)
            positions_df = pd.read_sql_query('SELECT * FROM current_positions', conn)
            
            if positions_df.empty:
                self._update_portfolio_summary(conn, {})
                conn.close()
                return
            
            # Get current market prices
            from data.market_data import MarketDataManager
            data_manager = MarketDataManager()
            current_market_data = data_manager.get_current_data()
            
            total_position_value = 0
            
            # Update each position
            for _, position in positions_df.iterrows():
                symbol = position['symbol']
                
                if symbol in current_market_data:
                    current_price = current_market_data[symbol]['price']
                    quantity = position['quantity']
                    entry_price = position['entry_price']
                    
                    position_value = quantity * current_price
                    unrealized_pnl = (current_price - entry_price) * quantity
                    
                    # Update position in database
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE current_positions 
                        SET current_price = ?, position_value = ?, unrealized_pnl = ?, updated_at = ?
                        WHERE symbol = ?
                    ''', (current_price, position_value, unrealized_pnl, datetime.now(), symbol))
                    
                    total_position_value += position_value
            
            # Update portfolio summary
            self._update_portfolio_summary(conn, current_market_data, total_position_value)
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Error updating portfolio: {str(e)}")
    
    def _update_portfolio_summary(self, conn, market_data: Dict, total_position_value: float = 0):
        """
        Aktualisiert die Portfolio-Zusammenfassung
        """
        # Get latest summary
        cursor = conn.cursor()
        cursor.execute('''
            SELECT total_value, cash_balance FROM portfolio_summary 
            ORDER BY date DESC LIMIT 1
        ''')
        last_summary = cursor.fetchone()
        
        if last_summary:
            last_total_value, cash_balance = last_summary
        else:
            last_total_value, cash_balance = self.initial_balance, self.initial_balance
        
        # Calculate new values
        invested_amount = total_position_value
        new_total_value = cash_balance + invested_amount
        total_return = new_total_value - self.initial_balance
        daily_return = (new_total_value - last_total_value) / last_total_value if last_total_value > 0 else 0
        
        # Count positions
        cursor.execute('SELECT COUNT(*) FROM current_positions')
        positions_count = cursor.fetchone()[0]
        
        # Update summary
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT OR REPLACE INTO portfolio_summary 
            (date, total_value, cash_balance, invested_amount, total_return, daily_return, positions_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (today, new_total_value, cash_balance, invested_amount, total_return, daily_return, positions_count))
    
    def get_performance_metrics(self) -> Dict:
        """
        Berechnet und gibt Performance-Metriken zurück
        """
        conn = sqlite3.connect(self.db_path)
        
        # Get portfolio history
        history_df = pd.read_sql_query('''
            SELECT date, total_value, daily_return 
            FROM portfolio_summary 
            ORDER BY date
        ''', conn)
        
        # Get trade history
        trades_df = pd.read_sql_query('''
            SELECT symbol, action, price, total_amount, trade_date
            FROM trade_history
            ORDER BY trade_date
        ''', conn)
        
        conn.close()
        
        if history_df.empty:
            return {}
        
        # Calculate metrics
        current_value = history_df.iloc[-1]['total_value']
        total_return = (current_value - self.initial_balance) / self.initial_balance
        
        if len(history_df) > 1:
            returns = history_df['daily_return'].dropna()
            volatility = returns.std() * np.sqrt(252)  # Annualized
            sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
            max_drawdown = self._calculate_max_drawdown(history_df['total_value'])
        else:
            volatility = 0
            sharpe_ratio = 0
            max_drawdown = 0
        
        # Trade statistics
        if not trades_df.empty:
            buy_trades = trades_df[trades_df['action'] == 'buy']
            sell_trades = trades_df[trades_df['action'] == 'sell']
            
            total_trades = len(sell_trades)  # Completed trades
            win_rate = 0  # TODO: Calculate based on profitable trades
        else:
            total_trades = 0
            win_rate = 0
        
        metrics = {
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'current_value': current_value,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'days_active': len(history_df)
        }
        
        return metrics
    
    def _calculate_max_drawdown(self, values: pd.Series) -> float:
        """
        Berechnet den maximalen Drawdown
        """
        if len(values) < 2:
            return 0.0
        
        running_max = values.expanding().max()
        drawdown = (values - running_max) / running_max
        return abs(drawdown.min())
    
    def get_risk_metrics(self) -> Dict:
        """
        Berechnet aktuelle Risiko-Metriken
        """
        portfolio = self.get_portfolio_summary()
        
        if not portfolio['positions']:
            return {'total_risk': 0, 'position_concentration': 0, 'sector_concentration': {}}
        
        positions_df = pd.DataFrame(portfolio['positions'])
        total_value = portfolio['total_value']
        
        # Position concentration
        position_weights = positions_df['position_value'] / total_value
        position_concentration = (position_weights ** 2).sum()  # Herfindahl index
        
        # Sector concentration
        sector_exposure = positions_df.groupby('sector')['position_value'].sum() / total_value
        
        # VaR estimation (simplified)
        total_risk = position_concentration * 0.1  # Simplified risk measure
        
        return {
            'total_risk': total_risk,
            'position_concentration': position_concentration,
            'sector_concentration': sector_exposure.to_dict(),
            'largest_position_weight': position_weights.max() if len(position_weights) > 0 else 0
        }


if __name__ == "__main__":
    # Test the portfolio manager
    pm = PortfolioManager()
    summary = pm.get_portfolio_summary()
    print(f"Portfolio summary: {summary}")
    
    metrics = pm.get_performance_metrics()
    print(f"Performance metrics: {metrics}")
    
    risk = pm.get_risk_metrics()
    print(f"Risk metrics: {risk}")