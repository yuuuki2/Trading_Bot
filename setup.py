"""
Setup Script for Trading AI System
Installs dependencies and initializes the system
"""

import os
import sys
import subprocess


def install_requirements():
    """Installs all required Python packages."""
    print("Installing required packages...")

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("[OK] All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Error installing packages: {e}")
        return False


def create_directories():
    """Creates all required project directories."""
    print("Creating directories...")

    directories = ["data", "logs", "ai_modules", "trading", "utils", "ui"]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"[OK] Created {directory}/")

    return True


def initialize_databases():
    """Initializes project databases."""
    print("Initializing databases...")

    try:
        from data.market_data import MarketDataManager
        from trading.portfolio_manager import PortfolioManager

        data_manager = MarketDataManager()
        data_manager.initialize_crisis_data()
        print("[OK] Market data database initialized")

        PortfolioManager()
        print("[OK] Portfolio database initialized")

        return True
    except Exception as e:
        print(f"[ERROR] Error initializing databases: {e}")
        return False


def download_initial_data():
    """Downloads initial market history for faster first run."""
    print("Downloading initial market data (this may take a few minutes)...")

    try:
        from data.market_data import MarketDataManager

        data_manager = MarketDataManager()
        data_manager.download_historical_data(years_back=1)
        print("[OK] Initial market data downloaded")
        return True
    except Exception as e:
        print(f"[ERROR] Error downloading data: {e}")
        print(
            "You can run this manually later with: "
            "python -c \"from data.market_data import MarketDataManager; "
            "MarketDataManager().download_historical_data()\""
        )
        return False


def setup_configuration():
    """Validates local configuration."""
    print("Setting up configuration...")

    env_file = ".env"

    if not os.path.exists(env_file):
        print(f"[ERROR] {env_file} not found")
        print("Please copy .env.example to .env and adjust your settings")
        return False

    with open(env_file, "r", encoding="utf-8") as f:
        content = f.read()

    if "your_alpaca_api_key" in content or "your_news_api_key_here" in content:
        print("[WARN] API keys seem to be unconfigured in .env")

    print("[OK] Configuration checked")
    return True


def run_tests():
    """Runs basic sanity checks for core modules."""
    print("Running basic checks...")

    try:
        from data.market_data import MarketDataManager
        from ai_modules.high_risk_ai import HighRiskAI
        from ai_modules.low_risk_ai import LowRiskAI
        from trading.portfolio_manager import PortfolioManager
        from utils.crisis_detector import CrisisDetector

        data_manager = MarketDataManager()
        current_data = data_manager.get_current_data()
        if current_data:
            print(f"[OK] Data manager works - fetched {len(current_data)} symbols")
        else:
            print("[WARN] Data manager returned no data (check internet connection)")

        HighRiskAI()
        LowRiskAI()
        print("[OK] AI modules initialized")

        portfolio_manager = PortfolioManager()
        summary = portfolio_manager.get_portfolio_summary()
        print(f"[OK] Portfolio manager works - balance: {summary.get('total_value', 0)}")

        crisis_detector = CrisisDetector()
        crisis_level = crisis_detector.detect_crisis()
        print(f"[OK] Crisis detector works - current level: {crisis_level:.3f}")

        return True
    except Exception as e:
        print(f"[ERROR] Error in checks: {e}")
        return False


def main():
    """Main setup entry point."""
    print("=== Trading AI System Setup ===\n")

    steps = [
        ("Installing requirements", install_requirements),
        ("Creating directories", create_directories),
        ("Setting up configuration", setup_configuration),
        ("Initializing databases", initialize_databases),
        ("Downloading initial data", download_initial_data),
        ("Running checks", run_tests),
    ]

    failed_steps = []
    for step_name, step_func in steps:
        print(f"\n{step_name}...")
        if not step_func():
            failed_steps.append(step_name)

    print("\n=== Setup Complete ===")

    if failed_steps:
        print(f"\n[WARN] Some steps failed: {', '.join(failed_steps)}")
        print("You may need to run these manually or inspect the errors above.")
    else:
        print("\n[OK] All setup steps completed successfully")

    print("\nNext steps:")
    print("1. Configure API keys in .env")
    print("2. Run adaptive cycle: py main.py adaptive")
    print("3. Start UI: py ui/dashboard.py")


if __name__ == "__main__":
    main()
