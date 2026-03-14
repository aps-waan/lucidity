"""
Lucidity - Data Layer
Handles market data acquisition for Indian and global equities
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')


# ── Indian Market Tickers ──────────────────────────────────────────────────────
NIFTY50_TICKER = "^NSEI"
SENSEX_TICKER = "^BSESN"
NIFTY_BANK_TICKER = "^NSEBANK"
NIFTY_IT_TICKER = "^CNXIT"

NIFTY50_STOCKS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFOSYS.NS",
    "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
    "LT.NS", "BAJFINANCE.NS", "ASIANPAINT.NS", "AXISBANK.NS", "MARUTI.NS",
    "WIPRO.NS", "ULTRACEMCO.NS", "NESTLEIND.NS", "TECHM.NS", "TITAN.NS",
    "POWERGRID.NS", "NTPC.NS", "ONGC.NS", "COALINDIA.NS", "HCLTECH.NS",
    "SUNPHARMA.NS", "DIVISLAB.NS", "DRREDDY.NS", "CIPLA.NS", "BAJAJFINSV.NS",
    "M&M.NS", "JSWSTEEL.NS", "TATASTEEL.NS", "ADANIENT.NS", "ADANIPORTS.NS",
    "BPCL.NS", "GRASIM.NS", "HEROMOTOCO.NS", "HINDALCO.NS", "INDUSINDBK.NS",
    "TATAMOTORS.NS", "EICHERMOT.NS", "SBILIFE.NS", "HDFCLIFE.NS",
    "BRITANNIA.NS", "APOLLOHOSP.NS", "TATACONSUM.NS", "BAJAJ-AUTO.NS",
    "UPL.NS", "SHREECEM.NS"
]

SECTOR_MAP = {
    "RELIANCE.NS": "Energy", "ONGC.NS": "Energy", "BPCL.NS": "Energy",
    "TCS.NS": "IT", "INFOSYS.NS": "IT", "WIPRO.NS": "IT", "HCLTECH.NS": "IT",
    "TECHM.NS": "IT",
    "HDFCBANK.NS": "Banking", "ICICIBANK.NS": "Banking", "SBIN.NS": "Banking",
    "KOTAKBANK.NS": "Banking", "AXISBANK.NS": "Banking", "INDUSINDBK.NS": "Banking",
    "BAJFINANCE.NS": "NBFC", "BAJAJFINSV.NS": "NBFC",
    "HINDUNILVR.NS": "FMCG", "ITC.NS": "FMCG", "NESTLEIND.NS": "FMCG",
    "BRITANNIA.NS": "FMCG", "TATACONSUM.NS": "FMCG",
    "SUNPHARMA.NS": "Pharma", "DIVISLAB.NS": "Pharma", "DRREDDY.NS": "Pharma",
    "CIPLA.NS": "Pharma", "APOLLOHOSP.NS": "Healthcare",
    "LT.NS": "Capital Goods", "POWERGRID.NS": "Utilities", "NTPC.NS": "Utilities",
    "COALINDIA.NS": "Mining",
    "MARUTI.NS": "Auto", "TATAMOTORS.NS": "Auto", "M&M.NS": "Auto",
    "HEROMOTOCO.NS": "Auto", "EICHERMOT.NS": "Auto", "BAJAJ-AUTO.NS": "Auto",
    "JSWSTEEL.NS": "Metals", "TATASTEEL.NS": "Metals", "HINDALCO.NS": "Metals",
    "ASIANPAINT.NS": "Paints",
    "ADANIENT.NS": "Conglomerate", "ADANIPORTS.NS": "Infrastructure",
    "GRASIM.NS": "Cement", "ULTRACEMCO.NS": "Cement", "SHREECEM.NS": "Cement",
    "TITAN.NS": "Consumer", "UPL.NS": "Agrochemicals",
    "BHARTIARTL.NS": "Telecom",
    "SBILIFE.NS": "Insurance", "HDFCLIFE.NS": "Insurance",
}


def fetch_price_data(tickers: List[str], period: str = "1y",
                     start: Optional[str] = None,
                     end: Optional[str] = None) -> pd.DataFrame:
    """
    Fetch historical closing prices for given tickers.
    Returns a DataFrame with dates as index, tickers as columns.
    """
    try:
        if start and end:
            data = yf.download(tickers, start=start, end=end,
                               auto_adjust=True, progress=False)
        else:
            data = yf.download(tickers, period=period,
                               auto_adjust=True, progress=False)

        if isinstance(data.columns, pd.MultiIndex):
            prices = data["Close"]
        else:
            prices = data[["Close"]] if "Close" in data.columns else data

        # Drop columns that are entirely NaN
        prices = prices.dropna(axis=1, how="all")
        prices = prices.ffill().bfill()

        # Rename columns to remove .NS suffix for display
        prices.columns = [c.replace(".NS", "").replace(".BO", "")
                          for c in prices.columns]
        return prices

    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()


def fetch_benchmark(benchmark: str = "NIFTY50",
                    period: str = "1y") -> pd.Series:
    """Fetch benchmark index data."""
    ticker_map = {
        "NIFTY50": NIFTY50_TICKER,
        "SENSEX": SENSEX_TICKER,
        "NIFTY_BANK": NIFTY_BANK_TICKER,
        "NIFTY_IT": NIFTY_IT_TICKER,
        "SP500": "^GSPC",
        "NASDAQ": "^IXIC",
    }
    ticker = ticker_map.get(benchmark, NIFTY50_TICKER)
    try:
        data = yf.download(ticker, period=period,
                           auto_adjust=True, progress=False)
        return data["Close"].squeeze()
    except Exception as e:
        print(f"Error fetching benchmark {benchmark}: {e}")
        return pd.Series(dtype=float)


def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Compute daily log returns."""
    return np.log(prices / prices.shift(1)).dropna()


def compute_portfolio_returns(prices: pd.DataFrame,
                               weights: Dict[str, float]) -> pd.Series:
    """
    Compute weighted portfolio daily returns.
    weights: dict of {ticker: weight} (sum to 1)
    """
    returns = compute_returns(prices)
    # Align weights to columns
    tickers = [t.replace(".NS", "").replace(".BO", "") for t in weights.keys()]
    w = pd.Series(weights)
    w.index = [i.replace(".NS", "").replace(".BO", "") for i in w.index]
    common = list(set(tickers) & set(returns.columns))
    if not common:
        return pd.Series(dtype=float)
    w = w[common]
    w = w / w.sum()
    portfolio_ret = returns[common].dot(w)
    return portfolio_ret


def get_stock_info(ticker: str) -> Dict:
    """Fetch stock metadata."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "name": info.get("longName", ticker),
            "sector": info.get("sector", "Unknown"),
            "industry": info.get("industry", "Unknown"),
            "market_cap": info.get("marketCap", None),
            "pe_ratio": info.get("trailingPE", None),
            "beta": info.get("beta", None),
            "52w_high": info.get("fiftyTwoWeekHigh", None),
            "52w_low": info.get("fiftyTwoWeekLow", None),
            "dividend_yield": info.get("dividendYield", None),
        }
    except:
        return {"name": ticker, "sector": "Unknown"}


def normalize_ticker(ticker: str) -> str:
    """Normalize ticker — appends .NS if Indian equity detected."""
    ticker = ticker.strip().upper()
    if "." not in ticker and not ticker.startswith("^"):
        ticker += ".NS"
    return ticker


def load_sample_portfolio() -> Dict:
    """Returns a demo Indian portfolio for first-run experience."""
    return {
        "holdings": {
            "RELIANCE": 25.0,
            "TCS": 20.0,
            "HDFCBANK": 15.0,
            "INFOSYS": 12.0,
            "ICICIBANK": 10.0,
            "HINDUNILVR": 8.0,
            "SUNPHARMA": 5.0,
            "BHARTIARTL": 5.0,
        },
        "tickers": {
            "RELIANCE": "RELIANCE.NS",
            "TCS": "TCS.NS",
            "HDFCBANK": "HDFCBANK.NS",
            "INFOSYS": "INFOSYS.NS",
            "ICICIBANK": "ICICIBANK.NS",
            "HINDUNILVR": "HINDUNILVR.NS",
            "SUNPHARMA": "SUNPHARMA.NS",
            "BHARTIARTL": "BHARTIARTL.NS",
        },
        "total_value": 1000000.0,
        "currency": "INR",
        "name": "Demo Portfolio",
    }
