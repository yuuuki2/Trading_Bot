"""
Market Data Manager - Handles all market data acquisition and storage
Provides historical and real-time data for stocks, ETFs, and economic indicators
"""

import os
import pandas as pd
import numpy as np
import yfinance as yf
import requests
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.fundamentaldata import FundamentalData


class MarketDataManager:
    """
    Verwaltet alle Marktdaten fÃ¼r das Trading System
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        self.db_path = os.path.join(self.data_dir, 'market_data.db')
        
        # API keys
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        
        # Initialize database
        self._init_database()
        
        # Common symbols to track
        self.stock_symbols = [
            # US Stocks
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX',
            'DIS', 'PYPL', 'ADBE', 'CRM', 'ORCL', 'IBM', 'INTC', 'AMD',
            # German Stocks (DAX)
            'SAP.DE', 'ASME.DE', 'SIE.DE', 'ALV.DE', 'DTE.DE', 'BAS.DE',
            # Banking
            'JPM', 'BAC', 'WFC', 'GS', 'MS', 'C'
        ]
        
        self.etf_symbols = [
            # US ETFs
            'SPY', 'QQQ', 'VTI', 'VOO', 'IWM', 'EFA', 'EEM', 'VNQ',
            'GLD', 'SLV', 'TLT', 'HYG', 'LQD', 'XLF', 'XLE', 'XLK',
            # European ETFs
            'EXS1.DE', 'XMEU.DE', 'DBXD.DE'
        ]
        
        self.economic_indicators = [
            '^VIX',      # Volatility Index
            '^TNX',      # 10-Year Treasury Yield
            '^DXY',      # US Dollar Index
            'CL=F',      # Crude Oil
            'GC=F',      # Gold
            '^GSPC',     # S&P 500
            '^IXIC',     # NASDAQ
            '^DJI',      # Dow Jones
            '^GDAXI',    # DAX
            'EURUSD=X',  # EUR/USD
        ]
    
    def _init_database(self):
        """
        Initialisiert die SQLite Datenbank fÃ¼r historische Daten
        """
        os.makedirs(self.data_dir, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                date DATE NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                adj_close REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS economic_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                indicator TEXT NOT NULL,
                date DATE NOT NULL,
                value REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(indicator, date)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crisis_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name TEXT NOT NULL,
                start_date DATE,
                end_date DATE,
                severity REAL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        self.logger.info("Database initialized successfully")
    
    def download_historical_data(self, years_back: int = 5):
        """
        LÃ¤dt historische Daten fÃ¼r alle verfolgten Symbole herunter
        """
        self.logger.info(f"Starting historical data download for {years_back} years")
        
        start_date = (datetime.now() - timedelta(days=years_back * 365)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        all_symbols = self.stock_symbols + self.etf_symbols + self.economic_indicators
        
        for symbol in all_symbols:
            try:
                self.logger.info(f"Downloading data for {symbol}")
                
                # Download data using yfinance
                ticker = yf.Ticker(symbol)
                hist_data = ticker.history(start=start_date, end=end_date)
                
                if not hist_data.empty:
                    self._save_to_database(symbol, hist_data)
                    self.logger.info(f"Successfully saved {len(hist_data)} records for {symbol}")
                else:
                    self.logger.warning(f"No data found for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error downloading data for {symbol}: {str(e)}")
    
    def _save_to_database(self, symbol: str, data: pd.DataFrame):
        """
        Speichert Daten in der SQLite Datenbank
        """
        conn = sqlite3.connect(self.db_path)
        
        # Prepare data for insertion
        data_records = []
        for date, row in data.iterrows():
            record = (
                symbol,
                date.strftime('%Y-%m-%d'),
                float(row['Open']) if not pd.isna(row['Open']) else None,
                float(row['High']) if not pd.isna(row['High']) else None,
                float(row['Low']) if not pd.isna(row['Low']) else None,
                float(row['Close']) if not pd.isna(row['Close']) else None,
                int(row['Volume']) if not pd.isna(row['Volume']) else None,
                float(row['Close']) if not pd.isna(row['Close']) else None  # Using Close as Adj Close
            )
            data_records.append(record)
        
        # Insert data
        cursor = conn.cursor()
        cursor.executemany('''
            INSERT OR REPLACE INTO stock_data 
            (symbol, date, open, high, low, close, volume, adj_close)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', data_records)
        
        conn.commit()
        conn.close()
    
    def get_historical_data(self, symbol: str, days: int = 252) -> pd.DataFrame:
        """
        Holt historische Daten fÃ¼r ein Symbol aus der Datenbank
        """
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT date, open, high, low, close, volume, adj_close
            FROM stock_data
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT ?
        '''
        
        df = pd.read_sql_query(query, conn, params=(symbol, days))
        conn.close()
        
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            df = df.sort_index()  # Sort by date ascending
        
        return df
    
    def get_current_data(self) -> Dict:
        """
        Holt aktuelle Marktdaten fÃ¼r alle verfolgten Symbole
        """
        current_data = {}
        
        all_symbols = self.stock_symbols + self.etf_symbols + self.economic_indicators
        
        try:
            # Get current prices using yfinance
            tickers = yf.Tickers(' '.join(all_symbols))
            
            for symbol in all_symbols:
                try:
                    ticker = tickers.tickers[symbol]
                    info = ticker.info
                    hist = ticker.history(period='1d')
                    
                    if not hist.empty:
                        current_data[symbol] = {
                            'price': float(hist['Close'].iloc[-1]),
                            'volume': int(hist['Volume'].iloc[-1]),
                            'change_percent': info.get('regularMarketChangePercent', 0),
                            'market_cap': info.get('marketCap', 0),
                            'pe_ratio': info.get('trailingPE', 0),
                            'timestamp': datetime.now()
                        }
                except Exception as e:
                    self.logger.warning(f"Could not get current data for {symbol}: {str(e)}")
                    
        except Exception as e:
            self.logger.error(f"Error getting current market data: {str(e)}")
        
        return current_data
    
    def update_data(self):
        """
        Aktualisiert alle Daten (wird regelmÃ¤ÃŸig aufgerufen)
        """
        self.logger.info("Updating market data...")
        
        # Update recent data (last 30 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        all_symbols = self.stock_symbols + self.etf_symbols + self.economic_indicators
        
        for symbol in all_symbols[:5]:  # Limit to avoid API rate limits
            try:
                ticker = yf.Ticker(symbol)
                hist_data = ticker.history(start=start_date.strftime('%Y-%m-%d'))
                
                if not hist_data.empty:
                    self._save_to_database(symbol, hist_data)
                    
            except Exception as e:
                self.logger.warning(f"Error updating data for {symbol}: {str(e)}")
    

    def download_symbol_history(self, symbol: str, days: int = 400) -> bool:
        """
        Downloads and stores historical data for a single symbol.
        """
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            ticker = yf.Ticker(symbol)
            hist_data = ticker.history(start=start_date.strftime('%Y-%m-%d'), end=end_date.strftime('%Y-%m-%d'))

            if hist_data.empty:
                self.logger.warning(f"No downloadable history for {symbol}")
                return False

            self._save_to_database(symbol, hist_data)
            return True
        except Exception as e:
            self.logger.warning(f"Failed to download {symbol}: {str(e)}")
            return False

    def get_or_download_historical_data(self, symbol: str, days: int = 252) -> pd.DataFrame:
        """
        Returns data from DB, downloads it if missing/insufficient.
        """
        df = self.get_historical_data(symbol, days=days)
        if len(df) >= min(80, days):
            return df

        ok = self.download_symbol_history(symbol, days=max(400, days + 50))
        if not ok:
            return df

        return self.get_historical_data(symbol, days=days)

    def add_crisis_event(self, event_name: str, start_date: str, end_date: str = None, severity: float = 1.0, description: str = ""):
        """
        FÃ¼gt ein Krisenereignis zur Datenbank hinzu
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO crisis_events (event_name, start_date, end_date, severity, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (event_name, start_date, end_date, severity, description))
        
        conn.commit()
        conn.close()
        
        self.logger.info(f"Added crisis event: {event_name}")
    
    def get_crisis_events(self, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        Holt Krisenereignisse aus der Datenbank
        """
        conn = sqlite3.connect(self.db_path)
        
        query = 'SELECT * FROM crisis_events'
        params = []
        
        if start_date and end_date:
            query += ' WHERE start_date >= ? AND start_date <= ?'
            params = [start_date, end_date]
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def initialize_crisis_data(self):
        """
        Initialisiert historische Krisendaten
        """
        crisis_events = [
            ("COVID-19 Pandemic", "2020-02-20", "2020-06-30", 3.0, "Global pandemic causing market crash"),
            ("2008 Financial Crisis", "2007-10-01", "2009-03-01", 3.0, "Subprime mortgage crisis"),
            ("Dot-com Bubble Burst", "2000-03-01", "2002-10-01", 2.5, "Internet bubble collapse"),
            ("Russian Invasion of Ukraine", "2022-02-24", "2022-06-01", 2.0, "War causing energy and commodity crisis"),
            ("China Trade War", "2018-01-01", "2020-01-01", 1.5, "US-China trade tensions"),
            ("European Debt Crisis", "2010-01-01", "2012-12-31", 2.0, "Sovereign debt crisis in Europe"),
            ("Brexit Referendum", "2016-06-23", "2016-12-31", 1.5, "UK Brexit uncertainty"),
        ]
        
        for event in crisis_events:
            try:
                self.add_crisis_event(*event)
            except Exception as e:
                self.logger.warning(f"Crisis event {event[0]} already exists or error: {str(e)}")


# Initialize __init__.py files
def create_init_files():
    """Create __init__.py files for all packages"""
    init_content = ""
    
    directories = [
        'data',
        'ai_modules', 
        'trading',
        'utils'
    ]
    
    base_path = os.path.dirname(__file__)
    
    for directory in directories:
        init_path = os.path.join(base_path, '..', directory, '__init__.py')
        os.makedirs(os.path.dirname(init_path), exist_ok=True)
        
        if not os.path.exists(init_path):
            with open(init_path, 'w') as f:
                f.write(init_content)


if __name__ == "__main__":
    # Test the market data manager
    manager = MarketDataManager()
    manager.initialize_crisis_data()
    manager.download_historical_data(years_back=2)  # Download 2 years of data for testing

