### Modulares KaggleHub Setup

Du kannst mehrere Kaggle-Datasets zentral ueber eine JSON konfigurieren:
- Datei: `data/kaggle/sources.json`
- Vorlage: `data/kaggle/sources.example.json`

Beispiel-Eintrag:
```json
{
  "dataset": "hassanjameelahmed/adobe-daily-stock-prices-20002026",
  "file_path": "",
  "symbol": "ADBE"
}
```

Mehrere Quellen: einfach weitere Objekte in `sources` einfuegen.
Der Loader ist modular und merged die Daten pro Symbol automatisch.
## Multi-Asset Universe + UI

Neu:
- Die KI ist nicht mehr auf wenige Symbole beschraenkt.
- Universum aus `data/universe/tickers.txt` (beliebig erweiterbar).
- `MAX_SYMBOLS=0` bedeutet: keine harte Begrenzung.
- `MAX_ACTIONABLE_TRADES` steuert, wie viele Top-Setups wirklich ausgefuehrt werden.

UI starten:
- `py ui/dashboard.py`
- Danach im Browser: `http://127.0.0.1:8050`
- In der UI: Adaptive Cycle starten, Entscheidungen sehen, Portfolio und letzte Ausfuehrungen beobachten.
## Neue Adaptive KI (Day + Long Trading)

Dieses Projekt enthält jetzt zusätzlich einen adaptiven Modus mit genau deinem Setup:
- Zwei Agenten: `AggressiveAgent` (day trading / risikoreich) und `ConservativeAgent` (long trading / risikoarm)
- Lernbasis aus **Kaggle CSVs** in `data/kaggle/*.csv`
- News-Sentiment (NewsAPI oder lokales CSV)
- Ursachenanalyse für Kursbewegungen (`MarketExplainer`)
- Finale Buy/Sell/Hold-Entscheidung über `TwoAgentCoordinator`
- Direkte Live-Order-Ausfuehrung via Alpaca API (wenn `TRADING_MODE=live`), inklusive Bracket Orders (Entry + Stop-Loss + Take-Profit)

### Schnellstart (Adaptive Modus)

1. Kaggle-Daten ablegen: `data/kaggle/AAPL.csv`, `data/kaggle/TSLA.csv`, ...
2. CSV-Spalten: `date, open, high, low, close, volume`
3. Optional News konfigurieren in `.env`:
   - `NEWS_API_KEY=...` oder
   - `LOCAL_NEWS_CSV=data/news/news_headlines.csv` (Spalten: `symbol,title`)
4. Start:
   - `python main.py adaptive` (ein Zyklus)
   - `python main.py` (automatisch, adaptive Standard)

Hinweis zu Broker: Das System nutzt jetzt standardmaessig Alpaca (`BROKER_NAME=alpaca`) fuer API-basierte Live-Orders.
# Trading AI System

Ein automatisiertes Trading-System mit zwei AI-Modulen (risikoreich und risikoarm) fÃ¼r den Handel mit Aktien, ETFs und anderen Finanzinstrumenten.

## ðŸš€ Features

- **Zwei AI-Module**: Risikoreiches und risikoarmes Trading
- **Automatische Datenbeschaffung**: Historische und Echtzeitdaten
- **Krisenerkennung**: Erkennt MarkteinbrÃ¼che und passt Strategien an
- **Portfolio-Management**: Risikomanagement und Performance-Tracking
- **Paper Trading**: Sichere Simulation vor Live-Trading
- **Umfassendes Logging**: Detaillierte Protokollierung aller AktivitÃ¤ten

## ðŸ“ Projektstruktur

```
Trading_AI/
â”œâ”€â”€ main.py                 # Hauptanwendung
â”œâ”€â”€ setup.py                # Setup-Skript
â”œâ”€â”€ requirements.txt        # Python-AbhÃ¤ngigkeiten
â”œâ”€â”€ .env                    # Konfigurationsdatei
â”œâ”€â”€ README.md              # Diese Datei
â”œâ”€â”€ data/                  # Datenmodule
â”‚   â”œâ”€â”€ __init__.py
â”‚   â””â”€â”€ market_data.py     # Marktdaten-Manager
â”œâ”€â”€ ai_modules/            # AI-Module
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ high_risk_ai.py    # Risikoreiches AI-Modul
â”‚   â”œâ”€â”€ low_risk_ai.py     # Risikoarmes AI-Modul
â”‚   â””â”€â”€ decision_fusion.py # Entscheidungsfusion
â”œâ”€â”€ trading/               # Trading-Module
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ portfolio_manager.py # Portfolio-Verwaltung
â”‚   â””â”€â”€ execution_engine.py  # AusfÃ¼hrung von Trades
â”œâ”€â”€ utils/                 # Hilfsprogramme
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ logger.py          # Logging-Setup
â”‚   â””â”€â”€ crisis_detector.py # Krisenerkennung
â””â”€â”€ logs/                  # Log-Dateien (automatisch erstellt)
```

## ðŸ› ï¸ Installation

### 1. Voraussetzungen

- Python 3.8 oder hÃ¶her
- Internetverbindung fÃ¼r Marktdaten
- 500MB freier Speicherplatz fÃ¼r Daten

### 2. Setup ausfÃ¼hren

```bash
# In das Projektverzeichnis wechseln
cd Trading_AI

# Setup-Skript ausfÃ¼hren
python setup.py
```

Das Setup-Skript wird:
- Alle erforderlichen Pakete installieren
- Datenbanken initialisieren
- Historische Marktdaten herunterladen
- Grundlegende Tests durchfÃ¼hren

### 3. Konfiguration (Optional)

Bearbeiten Sie die `.env` Datei fÃ¼r erweiterte Funktionen:

```env
ALPHA_VANTAGE_API_KEY=your_api_key_here  # FÃ¼r zusÃ¤tzliche Datenquellen
TRADING_MODE=paper                        # paper oder live
PORTFOLIO_INITIAL_BALANCE=10000          # Startkapital
MAX_POSITION_SIZE=0.1                    # Max. 10% pro Position
HIGH_RISK_WEIGHT=0.4                     # Gewichtung risikoreich
LOW_RISK_WEIGHT=0.6                      # Gewichtung risikoarm
```

## ðŸŽ¯ Verwendung

### Automatisiertes Trading starten

```bash
python main.py
```

Dies startet das System im kontinuierlichen Modus mit regelmÃ¤ÃŸigen Trading-Zyklen.

### Einzelnen Trading-Zyklus ausfÃ¼hren

```bash
python main.py single
```

### Backtesting durchfÃ¼hren

```bash
python main.py backtest 2023-01-01 2024-01-01
```

## ðŸ§  AI-Module

### High-Risk AI Modul

**Fokus**: Aggressive Trading-Strategien
- Momentum-Trading
- Technische Indikatoren (RSI, MACD, Bollinger Bands)
- Breakout-Erkennung
- Hohe VolatilitÃ¤t bevorzugt
- Kurzfristige Gewinne

**Strategien**:
- Erkennt AusbrÃ¼che aus Bollinger Bands
- MACD-Signale fÃ¼r Momentum
- Volume-Breakouts
- RSI-Ãœberkauft/Ãœberverkauft-Signale

### Low-Risk AI Modul

**Fokus**: Konservative Investment-Strategien
- Value-Investing
- Blue-Chip Aktien
- Dividenden-fokussiert
- Niedrige VolatilitÃ¤t
- Langfristige StabilitÃ¤t

**Strategien**:
- P/E-Ratio Bewertung
- Marktkapitalisierung-Filter
- Dividendenrendite-Analyse
- Support/Resistance-Levels
- QualitÃ¤tsbewertung

### Decision Fusion Engine

Kombiniert beide AI-Module intelligent:
- Gewichtete Entscheidungsfusion
- KonfliktauflÃ¶sung bei unterschiedlichen Signalen
- Krisensituation-Anpassung
- Portfolio-BeschrÃ¤nkungen
- Risikomanagement

## ðŸ“Š Ãœberwachte Assets

### Aktien
- **US**: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, NFLX
- **Deutsche**: SAP.DE, ASME.DE, SIE.DE, ALV.DE, DTE.DE, BAS.DE
- **Banking**: JPM, BAC, WFC, GS, MS, C

### ETFs
- **US**: SPY, QQQ, VTI, VOO, IWM, EFA, EEM, VNQ
- **Commodities**: GLD, SLV
- **Bonds**: TLT, HYG, LQD
- **Sectors**: XLF, XLE, XLK

### Wirtschaftsindikatoren
- VIX (VolatilitÃ¤tsindex)
- 10-Jahr Treasury Yield
- US Dollar Index
- RohÃ¶l, Gold
- Wichtige Marktindizes

## ðŸ” Krisenerkennung

Das System Ã¼berwacht kontinuierlich:

### Marktindikatoren
- VIX-Niveau (Angstindex)
- MarkteinbrÃ¼che (-10%+)
- Extreme VolatilitÃ¤t
- Volumen-Anomalien

### Wirtschaftsindikatoren
- Zinskurve-Inversion
- USD-StÃ¤rke
- Rohstoffpreise
- Korrelationsanstiege

### Historische Muster
- Bekannte Krisen in der Datenbank
- Mustervergleich
- Schweregrad-Bewertung

### Automatische Anpassungen
- Reduzierte PositionsgrÃ¶ÃŸen
- ErhÃ¶hte Cash-Reserven
- Gewichtungsverschiebung zu Low-Risk
- VerschÃ¤rfte Stop-Loss-Levels

## ðŸ’¼ Portfolio-Management

### Risikomanagement
- Maximale PositionsgrÃ¶ÃŸe: 10% des Portfolios
- Stop-Loss: 5-8% je nach Modul
- Take-Profit: 10-15% je nach Modul
- Cash-Reserve: 5% minimum

### Performance-Tracking
- Gesamtrendite
- Sharpe-Ratio
- Maximum Drawdown
- Win-Rate
- VolatilitÃ¤t

### Automatische AusfÃ¼hrung
- Market-Orders fÃ¼r Geschwindigkeit
- Slippage-Simulation
- Kommissions-Berechnung
- Order-Monitoring

## ðŸ“ˆ Datenquellen

### Kostenlose Quellen (Standard)
- **Yahoo Finance**: Historische und Echtzeitdaten
- **yfinance Python Library**: Einfacher Zugang

### Premium-Quellen (Optional)
- **Alpha Vantage**: Erweiterte Fundamentaldaten
- **API-Key erforderlich**: Kostenlose Limits verfÃ¼gbar

### Daten-Updates
- Automatische Updates alle 5 Minuten
- Historische Daten: 1-5 Jahre
- Krisenereignisse: Vordefiniert und aktualisierbar

## ðŸš¨ Risikomanagement

### Automatische Limits
- Portfolio-Diversifikation
- Sektor-Limits (max. 30% pro Sektor)
- Korrelations-Monitoring
- Value-at-Risk Berechnung

### Krisenschutz
- Trading-Stopp bei extremen Krisen
- Automatische Defensive-Haltung
- Cash-ErhÃ¶hung
- Position-Reduzierung

### Monitoring
- Kontinuierliche Portfolio-Ãœberwachung
- Automatische Rebalancing
- Performance-Alerts
- Risk-Metrics Tracking

## ðŸ“ Logging und Monitoring

### Log-Dateien
- `trading_ai_YYYY-MM-DD.log`: Alle System-AktivitÃ¤ten
- `errors_YYYY-MM-DD.log`: Nur Fehler
- `executions_YYYY-MM-DD.json`: Trade-AusfÃ¼hrungen

### Ãœberwachung
- Real-time Portfolio-Status
- Trading-Signal Protokollierung
- Performance-Metriken
- System-Health Monitoring

## âš ï¸ Wichtige Hinweise

### Paper Trading vs. Live Trading
- **Standard**: Paper Trading (Simulation)
- **Live Trading**: Ueber Alpaca API implementiert (erst mit Paper-Account testen)
- **Sicherheit**: Immer mit Paper Trading beginnen

### Rechtliche Hinweise
- Keine Anlageberatung
- Eigenes Risiko
- Regulatorische Compliance beachten
- Nur fÃ¼r Bildungszwecke

### Performance-Erwartungen
- Historische Performance â‰  Zukunftsgarantie
- Marktrisiken bestehen immer
- Diversifikation reduziert, eliminiert aber nicht alle Risiken

## ðŸ”§ Fehlerbehebung

### HÃ¤ufige Probleme

**Daten nicht verfÃ¼gbar**:
```bash
# Manuell Daten herunterladen
python -c "from data.market_data import MarketDataManager; MarketDataManager().download_historical_data()"
```

**Datenbank-Fehler**:
```bash
# Datenbanken zurÃ¼cksetzen
rm data/*.db
python setup.py
```

**Import-Fehler**:
```bash
# AbhÃ¤ngigkeiten neu installieren
pip install -r requirements.txt
```

### Logs Ã¼berprÃ¼fen
```bash
# Aktuelle Logs anzeigen
tail -f logs/trading_ai_$(date +%Y-%m-%d).log

# Fehler-Logs Ã¼berprÃ¼fen
cat logs/errors_$(date +%Y-%m-%d).log
```

## ðŸ”® ZukÃ¼nftige Erweiterungen

### Geplante Features
- Real-time Dashboard
- Broker-API Integration (Alpaca, IBKR)
- Machine Learning Modell-Training
- Sentiment-Analyse Integration
- Mobile App
- Cloud-Deployment

### MÃ¶gliche Verbesserungen
- Options-Trading
- Forex-Support
- Cryptocurrency-Integration
- Social Trading Features
- Advanced Backtesting
- Multi-Timeframe-Analyse

## ðŸ“š Weitere Ressourcen

### Dokumentation
- Code-Kommentare fÃ¼r Details
- Type-Hints fÃ¼r Entwickler
- Docstrings fÃ¼r API-Referenz

### Lernmaterialien
- Technische Analyse Grundlagen
- Portfolio-Theorie
- Risikomanagement
- Python fÃ¼r Finance

### Community
- GitHub Issues fÃ¼r Bugs
- Diskussionen fÃ¼r Features
- Wiki fÃ¼r erweiterte Dokumentation

## ðŸ“„ Lizenz

Dieses Projekt ist fÃ¼r Bildungszwecke erstellt. Siehe LICENSE-Datei fÃ¼r Details.

---

âš ï¸ **Haftungsausschluss**: Dieses System dient nur zu Bildungs- und Demonstrationszwecken. Es stellt keine Anlageberatung dar. Trading birgt erhebliche Risiken und kann zu Verlusten fÃ¼hren. Verwenden Sie das System nur auf eigene Verantwortung und beginnen Sie immer mit Paper Trading.





