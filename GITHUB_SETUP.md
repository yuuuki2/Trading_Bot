# Git Setup Anleitung für Trading AI System

## 🚀 Schritt-für-Schritt Anleitung für GitHub

### 1. Git Installation (falls noch nicht installiert)

**Windows:**
- Herunterladen von: https://git-scm.com/download/win
- Installation mit Standardeinstellungen

**Oder über Chocolatey:**
```powershell
choco install git
```

### 2. Git Konfiguration

```powershell
# Globale Git-Konfiguration
git config --global user.name "Ihr Name"
git config --global user.email "ihre.email@example.com"

# Optional: Standard-Editor setzen
git config --global core.editor "code --wait"  # Für VS Code
```

### 3. GitHub Repository erstellen

**Option A: Über GitHub Website**
1. Gehen Sie zu https://github.com
2. Klicken Sie auf "New repository"
3. Repository Name: `trading-ai-system`
4. Beschreibung: `Automatisiertes Trading-System mit zwei AI-Modulen`
5. Public oder Private wählen
6. NICHT "Initialize with README" wählen (da wir bereits Dateien haben)
7. "Create repository" klicken

**Option B: Über GitHub CLI (falls installiert)**
```powershell
gh repo create trading-ai-system --public --description "Automatisiertes Trading-System mit zwei AI-Modulen"
```

### 4. Lokales Repository initialisieren

Öffnen Sie PowerShell in Ihrem Trading_AI Ordner:

```powershell
# In Ihr Projektverzeichnis wechseln
cd "C:\Users\sasch\OneDrive - HTL-Rankweil\HTL\Ownthinks\Programme\KI\Trading_AI"

# Git Repository initialisieren
git init

# Remote Repository hinzufügen (ersetzen Sie USERNAME mit Ihrem GitHub Username)
git remote add origin https://github.com/USERNAME/trading-ai-system.git

# Überprüfen der Remote-Verbindung
git remote -v
```

### 5. Erste Dateien committen

```powershell
# Alle Dateien zum Staging hinzufügen
git add .

# Ersten Commit erstellen
git commit -m "feat: initial commit - complete trading AI system with dual AI modules"

# Branch in main umbenennen (falls nötig)
git branch -M main

# Zum GitHub Repository pushen
git push -u origin main
```

### 6. .env Datei für GitHub vorbereiten

Erstellen Sie eine `.env.example` Datei mit Beispielwerten:

```powershell
# .env.example erstellen (ohne echte API-Keys)
Copy-Item .env .env.example
```

Dann bearbeiten Sie `.env.example` und ersetzen echte Werte mit Platzhaltern:

```env
# Beispiel-Konfiguration für Trading AI System
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_api_key_here
TRADING_MODE=paper
PORTFOLIO_INITIAL_BALANCE=10000
MAX_POSITION_SIZE=0.1
HIGH_RISK_WEIGHT=0.4
LOW_RISK_WEIGHT=0.6
DATA_UPDATE_INTERVAL=300
LOG_LEVEL=INFO
```

### 7. GitHub Repository verschönern

**README Badge hinzufügen:**
Bearbeiten Sie Ihre README.md und fügen Sie am Anfang hinzu:

```markdown
# Trading AI System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://github.com/USERNAME/trading-ai-system/workflows/Trading%20AI%20System%20Tests/badge.svg)](https://github.com/USERNAME/trading-ai-system/actions)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> ⚠️ **Disclaimer**: Dieses System dient nur zu Bildungszwecken. Trading birgt erhebliche Risiken!
```

### 8. Nützliche Git-Workflows

**Tägliche Entwicklung:**
```powershell
# Änderungen anzeigen
git status

# Spezifische Dateien hinzufügen
git add filename.py

# Commit mit beschreibender Nachricht
git commit -m "fix: improve error handling in portfolio manager"

# Zum Repository pushen
git push
```

**Feature-Entwicklung:**
```powershell
# Neuen Branch für Feature erstellen
git checkout -b feature/neue-funktion

# Entwicklung...
git add .
git commit -m "feat: add neue funktion"

# Branch pushen
git push -u origin feature/neue-funktion

# Auf GitHub Pull Request erstellen
```

**Repository aktualisieren:**
```powershell
# Neueste Änderungen holen
git pull origin main

# Lokale Branches aufräumen
git branch -d feature/alte-funktion
```

### 9. GitHub Actions einrichten

Die CI/CD Pipeline ist bereits konfiguriert (`.github/workflows/ci.yml`). 
Nach dem ersten Push werden automatisch Tests ausgeführt.

### 10. Releases erstellen

**GitHub Release:**
1. Gehen Sie zu Ihrem Repository auf GitHub
2. Klicken Sie auf "Releases" → "Create a new release"
3. Tag: `v1.0.0`
4. Release Title: `v1.0.0 - Initial Release`
5. Beschreibung:
```markdown
## 🚀 Features
- Dual AI trading modules (high-risk & low-risk)
- Comprehensive market data acquisition
- Crisis detection and automatic adjustment
- Complete portfolio management
- Paper trading simulation
- Extensive logging and monitoring

## 📦 Installation
```bash
git clone https://github.com/USERNAME/trading-ai-system.git
cd trading-ai-system
python setup.py
```

## ⚠️ Important Notes
- Start with paper trading mode
- Configure .env file before use
- Educational purposes only
```

### 11. Repository-Einstellungen optimieren

**GitHub Repository Settings:**
1. **General:**
   - Features: Issues, Projects, Wiki aktivieren
   - Pull Requests: "Allow merge commits" deaktivieren
   - "Automatically delete head branches" aktivieren

2. **Branches:**
   - Branch protection rule für `main` erstellen
   - "Require pull request reviews" aktivieren
   - "Require status checks" aktivieren

3. **Security:**
   - Dependabot alerts aktivieren
   - Code scanning aktivieren

### 12. Dokumentation erweitern

**Wiki erstellen:**
```markdown
# Trading AI System Wiki

## Seiten:
- Installation Guide
- Configuration
- API Documentation
- Trading Strategies
- Troubleshooting
- FAQ
```

### 13. Community Features

**Issue Templates erstellen:**
Erstellen Sie `.github/ISSUE_TEMPLATE/`:

```markdown
---
name: Bug Report
about: Report a bug
title: '[BUG] '
labels: bug
---

## Bug Description
Clear description of the bug.

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen.

## Actual Behavior
What actually happens.

## Environment
- OS: 
- Python Version:
- Trading AI Version:
```

### 14. Backup und Synchronisation

```powershell
# Repository klonen (für Backup)
git clone https://github.com/USERNAME/trading-ai-system.git backup-folder

# Mehrere Remotes für Backup
git remote add backup https://gitlab.com/USERNAME/trading-ai-system.git
git push backup main
```

## 🎯 Nächste Schritte nach GitHub Upload

1. **Repository URL teilen**
2. **Contributors einladen** (falls Teamarbeit)
3. **Issues für bekannte TODOs erstellen**
4. **Project Board einrichten** für Task-Management
5. **GitHub Pages aktivieren** für Dokumentation
6. **Dependabot konfigurieren** für automatische Updates
7. **Security Advisories aktivieren**

## 🔧 Zusätzliche Tools

```powershell
# GitHub CLI installieren (optional)
winget install --id GitHub.cli

# Git GUI Tools (optional)
# - GitHub Desktop
# - GitKraken
# - SourceTree
```

## 📞 Support

Bei Problemen:
1. GitHub Issues verwenden
2. Git-Dokumentation: https://git-scm.com/doc
3. GitHub-Hilfe: https://docs.github.com

---

**Viel Erfolg mit Ihrem Trading AI System auf GitHub! 🚀**