"""
Tests for the Portfolio Manager
"""

import unittest
import tempfile
import os
import sqlite3
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading.portfolio_manager import PortfolioManager


class TestPortfolioManager(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures with temporary database"""
        self.temp_dir = tempfile.mkdtemp()
        
        # Override database path for testing
        self.original_db_path = None
        self.pm = PortfolioManager()
        
        # Use temporary database
        self.pm.db_path = os.path.join(self.temp_dir, 'test_portfolio.db')
        self.pm._init_database()
        self.pm._init_portfolio()
    
    def tearDown(self):
        """Clean up test fixtures"""
        # Clean up temporary files
        if os.path.exists(self.pm.db_path):
            os.remove(self.pm.db_path)
        os.rmdir(self.temp_dir)
    
    def test_initialization(self):
        """Test portfolio manager initialization"""
        self.assertIsNotNone(self.pm)
        self.assertEqual(self.pm.initial_balance, 10000)
        self.assertTrue(os.path.exists(self.pm.db_path))
    
    def test_get_portfolio_summary_initial(self):
        """Test initial portfolio summary"""
        summary = self.pm.get_portfolio_summary()
        
        self.assertEqual(summary['total_value'], self.pm.initial_balance)
        self.assertEqual(summary['cash_balance'], self.pm.initial_balance)
        self.assertEqual(summary['invested_amount'], 0)
        self.assertEqual(summary['positions_count'], 0)
        self.assertEqual(len(summary['positions']), 0)
    
    def test_calculate_position_size(self):
        """Test position size calculation"""
        signal = {
            'symbol': 'AAPL',
            'price': 150.0,
            'position_size': 0.1  # 10% of portfolio
        }
        
        portfolio = self.pm.get_portfolio_summary()
        quantity = self.pm.calculate_position_size(signal, portfolio)
        
        expected_value = portfolio['total_value'] * 0.1
        expected_quantity = expected_value / signal['price']
        
        self.assertAlmostEqual(quantity, expected_quantity, places=4)
    
    def test_execute_buy_trade(self):
        """Test buy trade execution"""
        signal = {
            'symbol': 'AAPL',
            'action': 'buy',
            'price': 150.0,
            'position_size': 0.1,
            'ai_module': 'test',
            'reasoning': 'Test buy',
            'stop_loss': 140.0,
            'take_profit': 165.0
        }
        
        success = self.pm.execute_trade(signal)
        self.assertTrue(success)
        
        # Check portfolio after trade
        summary = self.pm.get_portfolio_summary()
        self.assertEqual(len(summary['positions']), 1)
        self.assertEqual(summary['positions'][0]['symbol'], 'AAPL')
    
    def test_execute_sell_trade_no_position(self):
        """Test sell trade without existing position"""
        signal = {
            'symbol': 'AAPL',
            'action': 'sell',
            'price': 150.0,
            'ai_module': 'test',
            'reasoning': 'Test sell'
        }
        
        success = self.pm.execute_trade(signal)
        self.assertFalse(success)
    
    def test_execute_sell_trade_with_position(self):
        """Test sell trade with existing position"""
        # First buy
        buy_signal = {
            'symbol': 'AAPL',
            'action': 'buy',
            'price': 150.0,
            'position_size': 0.1,
            'ai_module': 'test',
            'reasoning': 'Test buy'
        }
        
        self.pm.execute_trade(buy_signal)
        
        # Then sell
        sell_signal = {
            'symbol': 'AAPL',
            'action': 'sell',
            'price': 160.0,
            'ai_module': 'test',
            'reasoning': 'Test sell'
        }
        
        success = self.pm.execute_trade(sell_signal)
        self.assertTrue(success)
        
        # Check that position is removed
        summary = self.pm.get_portfolio_summary()
        self.assertEqual(len(summary['positions']), 0)
    
    def test_get_performance_metrics_empty(self):
        """Test performance metrics with no trades"""
        metrics = self.pm.get_performance_metrics()
        
        # Should return empty or zero metrics
        if metrics:  # Metrics might be empty for new portfolio
            self.assertGreaterEqual(metrics.get('total_return', 0), -1)  # Not less than -100%
    
    def test_get_risk_metrics_empty(self):
        """Test risk metrics with empty portfolio"""
        risk_metrics = self.pm.get_risk_metrics()
        
        self.assertEqual(risk_metrics['total_risk'], 0)
        self.assertEqual(risk_metrics['position_concentration'], 0)
        self.assertEqual(risk_metrics['largest_position_weight'], 0)
    
    def test_portfolio_value_consistency(self):
        """Test that portfolio value calculations are consistent"""
        initial_summary = self.pm.get_portfolio_summary()
        initial_value = initial_summary['total_value']
        
        # Execute a trade
        signal = {
            'symbol': 'AAPL',
            'action': 'buy',
            'price': 100.0,
            'position_size': 0.1,
            'ai_module': 'test'
        }
        
        self.pm.execute_trade(signal)
        
        # Check value conservation (minus commission)
        new_summary = self.pm.get_portfolio_summary()
        trade_cost = signal['position_size'] * initial_value
        commission = trade_cost * 0.001  # 0.1% commission
        
        expected_cash = initial_value - trade_cost - commission
        expected_invested = trade_cost
        
        # Allow for small rounding differences
        self.assertAlmostEqual(new_summary['cash_balance'], expected_cash, places=2)
        self.assertAlmostEqual(new_summary['invested_amount'], expected_invested, places=2)


class TestPortfolioManagerIntegration(unittest.TestCase):
    """Integration tests for Portfolio Manager"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.pm = PortfolioManager()
        self.pm.db_path = os.path.join(self.temp_dir, 'test_portfolio.db')
        self.pm._init_database()
        self.pm._init_portfolio()
    
    def tearDown(self):
        if os.path.exists(self.pm.db_path):
            os.remove(self.pm.db_path)
        os.rmdir(self.temp_dir)
    
    def test_multiple_trades_workflow(self):
        """Test multiple trades in sequence"""
        trades = [
            {'symbol': 'AAPL', 'action': 'buy', 'price': 150.0, 'position_size': 0.05},
            {'symbol': 'GOOGL', 'action': 'buy', 'price': 2500.0, 'position_size': 0.03},
            {'symbol': 'MSFT', 'action': 'buy', 'price': 300.0, 'position_size': 0.04},
        ]
        
        for trade in trades:
            trade.update({
                'ai_module': 'test',
                'reasoning': f'Test trade {trade["symbol"]}'
            })
            
            success = self.pm.execute_trade(trade)
            self.assertTrue(success, f"Trade failed for {trade['symbol']}")
        
        # Check final portfolio state
        summary = self.pm.get_portfolio_summary()
        self.assertEqual(len(summary['positions']), 3)
        
        # Check that we have positions for all symbols
        symbols = [pos['symbol'] for pos in summary['positions']]
        for trade in trades:
            self.assertIn(trade['symbol'], symbols)
    
    def test_database_persistence(self):
        """Test that portfolio data persists in database"""
        # Execute a trade
        signal = {
            'symbol': 'AAPL',
            'action': 'buy',
            'price': 150.0,
            'position_size': 0.1,
            'ai_module': 'test'
        }
        
        self.pm.execute_trade(signal)
        
        # Create new portfolio manager instance with same database
        pm2 = PortfolioManager()
        pm2.db_path = self.pm.db_path
        
        # Should see the same positions
        summary1 = self.pm.get_portfolio_summary()
        summary2 = pm2.get_portfolio_summary()
        
        self.assertEqual(len(summary1['positions']), len(summary2['positions']))


if __name__ == '__main__':
    unittest.main()
