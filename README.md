# Lucidity — Portfolio Intelligence Platform

> Institution-grade portfolio analytics. One Python app. One laptop.

Lucidity is a portfolio intelligence platform built to make the kind of analytics used by institutional asset managers accessible to anyone. Load any portfolio, run the numbers, and get a complete picture of risk, performance, and opportunity.

---

## Overview

Most retail investors have no access to the systems that power professional asset management — risk decomposition, scenario modeling, optimization engines. Lucidity is an attempt to change that using open-source tools and publicly available data.

Built in Python. Powered by `streamlit`, `yfinance`, `PyPortfolioOpt`, and `plotly`. No Bloomberg terminal required.

---

## Features

### Portfolio Dashboard
- Annualized return, volatility, Sharpe ratio, beta, alpha
- Portfolio health score with component breakdown
- Cumulative returns vs benchmark
- Allocation pie chart + AI-generated portfolio insights

### Risk Analytics
- Rolling volatility (30-day) and rolling Sharpe (60-day)
- Drawdown series and max drawdown
- Value at Risk (VaR 95%) and Conditional VaR
- Sortino ratio, Calmar ratio
- Correlation heatmap across all holdings
- Risk contribution breakdown per stock

### Portfolio Intelligence
- Efficient frontier with Max Sharpe and Min Variance portfolios
- Monte Carlo simulation (up to 2000 paths, Geometric Brownian Motion)
- Stress testing across market scenarios (bear market, banking crisis, stagflation, etc.)
- Assumption stress tester — model different return/volatility assumptions
- SIP projection tracker

### Diversification & Sectors
- Sector concentration analysis
- Herfindahl-Hirschman Index (HHI)
- Diversification score (0–100)
- Concentration alerts
- Rebalancing suggestions with trade-level detail
- NIFTY 50 opportunity scanner

### AI Insight Engine
- Portfolio weakness detection with severity grading
- Market regime detection (Bull / Bear / High Volatility / Sideways / Recovery)
- Decision analyzer with confidence scoring
- Probability estimator — likelihood of hitting return targets over any horizon

### Benchmark Comparison
- Full metrics table: portfolio vs benchmark side by side
- Monthly returns bar chart comparison
- Monthly win rate, best/worst month
- Information ratio, tracking error

### Reports & Export
- Full markdown portfolio report
- Weekly health summary
- CSV exports: allocation, performance metrics, daily returns, monthly returns, sector exposure, stress test
- Full XLSX workbook (7 sheets)
- Investment thesis notes per holding

### Strategic Intelligence
- Problem decomposition framework for investment decisions
- Trade-off analyzer with radar chart
- Scenario simulator — model portfolio impact under custom market moves

### Watchlist
- Track tickers you're researching
- Live 1M and 6M returns, annualized volatility

---

## Project Structure

```
lucidity/
├── app.py                          # Main Streamlit application
├── requirements.txt
├── setup.sh
├── core/
│   ├── analytics.py                # All quantitative calculations
│   └── data_fetcher.py             # Market data pipeline (yfinance)
├── modules/
│   ├── insight_engine.py           # AI insights, regime detection, weakness analysis
│   └── kpi_explainer.py            # KPI definitions and explainers
├── ui/
│   └── charts.py                   # All Plotly chart builders
├── reports/
│   └── report_generator.py         # Markdown and weekly report generation
└── utils/
    └── portfolio_manager.py        # CSV parsing, validation, SIP, export
```

---

## Getting Started

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
git clone https://github.com/aps-waan/lucidity.git
cd lucidity
pip install -r requirements.txt
streamlit run app.py
```

Or use the setup script:

```bash
chmod +x setup.sh
./setup.sh
```

### Loading a Portfolio

Three input methods are supported:

**Manual Entry** — enter ticker symbols and weights directly in the sidebar.

**CSV Import** — upload a CSV with your holdings. Templates for Zerodha and Groww formats are available inside the app.

**Demo Portfolio** — load a sample NIFTY 50 portfolio instantly to explore all features.

---

## Tech Stack

| Layer | Library |
|---|---|
| App framework | `streamlit` |
| Market data | `yfinance` |
| Portfolio optimization | `PyPortfolioOpt` |
| Quantitative analytics | `numpy`, `scipy`, `pandas` |
| Visualization | `plotly` |
| Reporting | `openpyxl` |

---

## Analytics Reference

| Metric | Description |
|---|---|
| Sharpe Ratio | Risk-adjusted return above the risk-free rate |
| Sortino Ratio | Downside-risk-adjusted return |
| Calmar Ratio | Annualized return divided by max drawdown |
| VaR (95%) | Daily worst-case loss at 95% confidence |
| CVaR (95%) | Expected loss beyond the VaR threshold |
| Beta | Portfolio sensitivity to benchmark moves |
| Alpha | Excess return above what beta predicts |
| Information Ratio | Active return per unit of tracking error |
| HHI | Herfindahl-Hirschman Index — concentration measure |

---

## Development Timeline

| Date | Milestone |
|---|---|
| Nov 2025 | Concept — can institutional portfolio analytics be rebuilt at retail scale? |
| Dec 2025 | Mini Aladdin — first prototype, basic analytics, shipped publicly |
| Jan 2026 | Axiom — rebuilt architecture, added optimization and risk analytics |
| Mar 2026 | Lucidity — full platform, 9 modules, AI insight engine |

---

## License

MIT

---

<div align="center">
Built by <a href="https://linkedin.com/in/aps-waan">Agam</a> · <a href="https://github.com/aps-waan">GitHub</a>
</div>