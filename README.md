## New Adaptive AI (Day + Long Trading)

This project now also includes an adaptive mode with exactly your setup:
- Two agents: `AggressiveAgent` (day trading / high risk) and `ConservativeAgent` (long trading / lower risk)
- Learning base from **Kaggle CSVs** in `data/kaggle/*.csv`
- News sentiment (NewsAPI or local CSV)
- Causal analysis of price movements (`MarketExplainer`)
- Final Buy/Sell/Hold decision via `TwoAgentCoordinator`
- Export of an eToro overlay plan as CSV in `logs/etoro_overlay_*.csv`

### Quick Start (Adaptive Mode)

1. Place Kaggle data in: `data/kaggle/AAPL.csv`, `data/kaggle/TSLA.csv`, ...
2. CSV columns: `date, open, high, low, close, volume`
3. Optional news config in `.env`:
   - `NEWS_API_KEY=...` or
   - `LOCAL_NEWS_CSV=data/news/news_headlines.csv` (columns: `symbol,title`)
4. Start:
   - `python main.py adaptive` (single cycle)
   - `python main.py` (automatic, adaptive by default)

Note on eToro: There is no official, stable public trading API for fully automated retail execution. Therefore, the system currently generates an overlay plan (CSV) for manual/semi-automated execution.

# Trading AI System

An automated trading system with two AI modules (high-risk and low-risk) for trading stocks, ETFs, and other financial instruments.

## 🚀 Features

- **Two AI modules**: High-risk and low-risk trading
- **Automatic data acquisition**: Historical and real-time data
- **Crisis detection**: Detects market downturns and adapts strategies
- **Portfolio management**: Risk management and performance tracking
- **Paper trading**: Safe simulation before live trading
- **Comprehensive logging**: Detailed logging of all activities

## 📁 Project Structure

```text
Trading_AI/
├── main.py                 # Main application
├── setup.py                # Setup script
├── requirements.txt        # Python dependencies
├── .env                    # Configuration file
├── README.md               # This file
├── data/                   # Data modules
│   ├── __init__.py
│   └── market_data.py      # Market data manager
├── ai_modules/             # AI modules
│   ├── __init__.py
│   ├── high_risk_ai.py     # High-risk AI module
│   ├── low_risk_ai.py      # Low-risk AI module
│   └── decision_fusion.py  # Decision fusion
├── trading/                # Trading modules
│   ├── __init__.py
│   ├── portfolio_manager.py # Portfolio management
│   └── execution_engine.py  # Trade execution
├── utils/                  # Utilities
│   ├── __init__.py
│   ├── logger.py           # Logging setup
│   └── crisis_detector.py  # Crisis detection
└── logs/                   # Log files (created automatically)
```

## 🛠️ Installation

### 1. Requirements

- Python 3.8 or higher
- Internet connection for market data
- 500MB free storage for data

### 2. Run setup

```bash
# Change to project directory
cd Trading_AI

# Run setup script
python setup.py
```

The setup script will:
- Install all required packages
- Initialize databases
- Download historical market data
- Run basic tests

### 3. Configuration (Optional)

Edit the `.env` file for advanced features:

```env
ALPHA_VANTAGE_API_KEY=your_api_key_here  # For additional data sources
TRADING_MODE=paper                        # paper or live
PORTFOLIO_INITIAL_BALANCE=10000           # Starting capital
MAX_POSITION_SIZE=0.1                     # Max. 10% per position
HIGH_RISK_WEIGHT=0.4                      # High-risk weighting
LOW_RISK_WEIGHT=0.6                       # Low-risk weighting
```

## 🎯 Usage

### Start automated trading

```bash
python main.py
```

This starts the system in continuous mode with regular trading cycles.

### Run a single trading cycle

```bash
python main.py single
```

### Run backtesting

```bash
python main.py backtest 2023-01-01 2024-01-01
```

## 🧠 AI Modules

### High-Risk AI Module

**Focus**: Aggressive trading strategies
- Momentum trading
- Technical indicators (RSI, MACD, Bollinger Bands)
- Breakout detection
- Prefers high volatility
- Short-term profits

**Strategies**:
- Detects breakouts from Bollinger Bands
- MACD signals for momentum
- Volume breakouts
- RSI overbought/oversold signals

### Low-Risk AI Module

**Focus**: Conservative investment strategies
- Value investing
- Blue-chip stocks
- Dividend-focused
- Low volatility
- Long-term stability

**Strategies**:
- P/E ratio evaluation
- Market cap filtering
- Dividend yield analysis
- Support/resistance levels
- Quality scoring

### Decision Fusion Engine

Combines both AI modules intelligently:
- Weighted decision fusion
- Conflict resolution for differing signals
- Crisis condition adjustments
- Portfolio constraints
- Risk management

## 📊 Monitored Assets

### Stocks
- **US**: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, NFLX
- **German**: SAP.DE, ASME.DE, SIE.DE, ALV.DE, DTE.DE, BAS.DE
- **Banking**: JPM, BAC, WFC, GS, MS, C

### ETFs
- **US**: SPY, QQQ, VTI, VOO, IWM, EFA, EEM, VNQ
- **Commodities**: GLD, SLV
- **Bonds**: TLT, HYG, LQD
- **Sectors**: XLF, XLE, XLK

### Economic Indicators
- VIX (Volatility Index)
- 10-Year Treasury Yield
- US Dollar Index
- Crude oil, gold
- Major market indices

## 🔍 Crisis Detection

The system continuously monitors:

### Market Indicators
- VIX level (fear index)
- Market downturns (-10%+)
- Extreme volatility
- Volume anomalies

### Economic Indicators
- Yield curve inversion
- USD strength
- Commodity prices
- Correlation spikes

### Historical Patterns
- Known crises in the database
- Pattern matching
- Severity scoring

### Automatic Adjustments
- Reduced position sizes
- Increased cash reserves
- Weight shift toward low-risk
- Tighter stop-loss levels

## 💼 Portfolio Management

### Risk Management
- Maximum position size: 10% of portfolio
- Stop-loss: 5-8% depending on module
- Take-profit: 10-15% depending on module
- Cash reserve: 5% minimum

### Performance Tracking
- Total return
- Sharpe ratio
- Maximum drawdown
- Win rate
- Volatility

### Automatic Execution
- Market orders for speed
- Slippage simulation
- Commission calculation
- Order monitoring

## 📈 Data Sources

### Free Sources (Default)
- **Yahoo Finance**: Historical and real-time data
- **yfinance Python library**: Easy access

### Premium Sources (Optional)
- **Alpha Vantage**: Extended fundamental data
- **API key required**: Free limits available

### Data Updates
- Automatic updates every 5 minutes
- Historical data: 1-5 years
- Crisis events: Predefined and updatable

## 🚨 Risk Management

### Automatic Limits
- Portfolio diversification
- Sector limits (max. 30% per sector)
- Correlation monitoring
- Value-at-risk calculation

### Crisis Protection
- Trading stop during extreme crises
- Automatic defensive posture
- Increased cash
- Position reduction

### Monitoring
- Continuous portfolio monitoring
- Automatic rebalancing
- Performance alerts
- Risk metrics tracking

## 📝 Logging and Monitoring

### Log Files
- `trading_ai_YYYY-MM-DD.log`: All system activities
- `errors_YYYY-MM-DD.log`: Errors only
- `executions_YYYY-MM-DD.json`: Trade executions

### Monitoring
- Real-time portfolio status
- Trading signal logging
- Performance metrics
- System health monitoring

## ⚠️ Important Notes

### Paper Trading vs. Live Trading
- **Default**: Paper trading (simulation)
- **Live trading**: Requires broker integration (not implemented)
- **Safety**: Always start with paper trading

### Legal Notes
- Not investment advice
- Use at your own risk
- Follow regulatory compliance
- For educational purposes only

### Performance Expectations
- Historical performance ≠ future guarantee
- Market risks always exist
- Diversification reduces, but does not eliminate all risk

## 🔧 Troubleshooting

### Common Issues

**Data not available**:
```bash
# Download data manually
python -c "from data.market_data import MarketDataManager; MarketDataManager().download_historical_data()"
```

**Database errors**:
```bash
# Reset databases
rm data/*.db
python setup.py
```

**Import errors**:
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Check logs
```bash
# Show current logs
tail -f logs/trading_ai_$(date +%Y-%m-%d).log

# Check error logs
cat logs/errors_$(date +%Y-%m-%d).log
```

## 🔮 Future Extensions

### Planned Features
- Real-time dashboard
- Broker API integration (Alpaca, IBKR)
- Machine learning model training
- Sentiment analysis integration
- Mobile app
- Cloud deployment

### Possible Improvements
- Options trading
- Forex support
- Cryptocurrency integration
- Social trading features
- Advanced backtesting
- Multi-timeframe analysis

## 📚 Additional Resources

### Documentation
- Code comments for details
- Type hints for developers
- Docstrings for API reference

### Learning Materials
- Technical analysis fundamentals
- Portfolio theory
- Risk management
- Python for finance

### Community
- GitHub issues for bugs
- Discussions for features
- Wiki for extended documentation

## 📄 License

This project is created for educational purposes. See the LICENSE file for details.

---

⚠️ **Disclaimer**: This system is for educational and demonstration purposes only. It is not investment advice. Trading carries substantial risk and can lead to losses. Use at your own responsibility and always start with paper trading.
