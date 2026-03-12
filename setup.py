"""
Setup Script for Trading AI System
Installs dependencies and initializes the system
"""

import os
import sys
import subprocess
import sqlite3
from datetime import datetime


def install_requirements():
    """Installiert alle erforderlichen Python-Pakete"""
    print("Installing required packages...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing packages: {e}")
        return False


def create_directories():
    """Erstellt alle erforderlichen Verzeichnisse"""
    print("Creating directories...")
    
    directories = [
        'data',
        'logs', 
        'ai_modules',
        'trading',
        'utils'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created {directory}/")
    
    return True


def initialize_databases():
    """Initialisiert alle Datenbanken"""
    print("Initializing databases...")
    
    try:
        # Initialize market data database
        from data.market_data import MarketDataManager
        data_manager = MarketDataManager()
        data_manager.initialize_crisis_data()
        print("✓ Market data database initialized")
        
        # Initialize portfolio database
        from trading.portfolio_manager import PortfolioManager
        portfolio_manager = PortfolioManager()
        print("✓ Portfolio database initialized")
        
        return True
    except Exception as e:
        print(f"✗ Error initializing databases: {e}")
        return False


def download_initial_data():
    """Lädt initiale Marktdaten herunter"""
    print("Downloading initial market data (this may take a few minutes)...")
    
    try:
        from data.market_data import MarketDataManager
        data_manager = MarketDataManager()
        
        # Download 1 year of data for faster setup
        data_manager.download_historical_data(years_back=1)
        print("✓ Initial market data downloaded")
        
        return True
    except Exception as e:
        print(f"✗ Error downloading data: {e}")
        print("You can run this manually later with: python -c \"from data.market_data import MarketDataManager; MarketDataManager().download_historical_data()\"")
        return False


def setup_configuration():
    """Überprüft und setzt Konfiguration"""
    print("Setting up configuration...")
    
    env_file = '.env'
    
    if not os.path.exists(env_file):
        print(f"✗ {env_file} not found!")
        print("Please copy the .env file and configure your settings")
        return False
    
    # Check if API keys are set
    with open(env_file, 'r') as f:
        content = f.read()
        
    if 'your_api_key_here' in content:
        print("⚠ Warning: API keys not configured in .env file")
        print("The system will work with limited functionality using only free data sources")
    
    print("✓ Configuration checked")
    return True


def run_tests():
    """Führt grundlegende Tests aus"""
    print("Running basic tests...")
    
    try:
        # Test data manager
        from data.market_data import MarketDataManager
        data_manager = MarketDataManager()
        current_data = data_manager.get_current_data()
        
        if current_data:
            print(f"✓ Data manager working - fetched {len(current_data)} symbols")
        else:
            print("⚠ Data manager returned no data - check internet connection")
        
        # Test AI modules
        from ai_modules.high_risk_ai import HighRiskAI
        from ai_modules.low_risk_ai import LowRiskAI
        
        high_risk_ai = HighRiskAI()
        low_risk_ai = LowRiskAI()
        print("✓ AI modules initialized")
        
        # Test portfolio manager
        from trading.portfolio_manager import PortfolioManager
        portfolio_manager = PortfolioManager()
        summary = portfolio_manager.get_portfolio_summary()
        print(f"✓ Portfolio manager working - balance: {summary.get('total_value', 0)}")
        
        # Test crisis detector
        from utils.crisis_detector import CrisisDetector
        crisis_detector = CrisisDetector()
        crisis_level = crisis_detector.detect_crisis()
        print(f"✓ Crisis detector working - current level: {crisis_level:.3f}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error in tests: {e}")
        return False


def main():
    """Hauptfunktion für Setup"""
    print("=== Trading AI System Setup ===\n")
    
    steps = [
        ("Installing requirements", install_requirements),
        ("Creating directories", create_directories),
        ("Setting up configuration", setup_configuration),
        ("Initializing databases", initialize_databases),
        ("Downloading initial data", download_initial_data),
        ("Running tests", run_tests)
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        print(f"\n{step_name}...")
        if not step_func():
            failed_steps.append(step_name)
    
    print("\n=== Setup Complete ===")
    
    if failed_steps:
        print(f"\n⚠ Some steps failed: {', '.join(failed_steps)}")
        print("You may need to run these manually or check the error messages above.")
    else:
        print("\n✓ All setup steps completed successfully!")
    
    print("\nNext steps:")
    print("1. Configure your API keys in .env file (optional)")
    print("2. Run the system: python main.py")
    print("3. For backtesting: python main.py backtest 2023-01-01 2024-01-01")
    print("4. For single cycle: python main.py single")
    
    print("\nDocumentation:")
    print("- Check README.md for detailed usage instructions")
    print("- Logs will be saved in logs/ directory")
    print("- Portfolio data is stored in data/portfolio.db")
    print("- Market data is stored in data/market_data.db")


if __name__ == "__main__":
    main()