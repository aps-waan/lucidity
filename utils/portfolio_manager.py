"""
Lucidity - Portfolio State Manager
Handles portfolio import, validation, CSV parsing, and session state
"""

import pandas as pd
import numpy as np
import json
import io
from typing import Dict, List, Optional, Tuple
from datetime import datetime


def parse_csv_portfolio(uploaded_file) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Parse uploaded CSV into portfolio dict.
    Expected columns: Stock, Weight (%) OR Stock, Value (₹)
    Returns (portfolio_dict, error_message)
    """
    try:
        df = pd.read_csv(uploaded_file)
        df.columns = [c.strip() for c in df.columns]

        # Detect column format
        if "Stock" not in df.columns:
            return None, "CSV must have a 'Stock' column."

        holdings = {}
        if "Weight (%)" in df.columns:
            for _, row in df.iterrows():
                stock = str(row["Stock"]).strip().upper()
                weight = float(row["Weight (%)"])
                if stock and weight > 0:
                    holdings[stock] = weight

        elif "Value" in df.columns or "Value (₹)" in df.columns:
            val_col = "Value (₹)" if "Value (₹)" in df.columns else "Value"
            for _, row in df.iterrows():
                stock = str(row["Stock"]).strip().upper()
                value = float(row[val_col])
                if stock and value > 0:
                    holdings[stock] = value

        elif "Quantity" in df.columns and "Avg Price" in df.columns:
            for _, row in df.iterrows():
                stock = str(row["Stock"]).strip().upper()
                value = float(row["Quantity"]) * float(row["Avg Price"])
                if stock and value > 0:
                    holdings[stock] = value

        else:
            return None, ("CSV format not recognized. Use columns: "
                          "'Stock, Weight (%)' OR 'Stock, Value (₹)' "
                          "OR 'Stock, Quantity, Avg Price'.")

        if not holdings:
            return None, "No valid holdings found in CSV."

        # Normalize to weights
        total = sum(holdings.values())
        weights = {k: v / total * 100 for k, v in holdings.items()}
        return weights, None

    except Exception as e:
        return None, f"CSV parsing error: {str(e)}"


def validate_portfolio(holdings: Dict[str, float]) -> Tuple[bool, List[str]]:
    """Validate portfolio holdings dict. Returns (is_valid, warnings)."""
    warnings_list = []
    if not holdings:
        return False, ["Portfolio is empty."]

    total = sum(holdings.values())
    if total <= 0:
        return False, ["Total portfolio weight/value must be positive."]

    weights_pct = {k: v / total * 100 for k, v in holdings.items()}

    for stock, w in weights_pct.items():
        if w > 40:
            warnings_list.append(f"⚠️ {stock} is {w:.1f}% — very high concentration.")
        if w < 0.5:
            warnings_list.append(f"📌 {stock} is only {w:.1f}% — negligible position.")

    if len(holdings) < 3:
        warnings_list.append("Portfolio has fewer than 3 holdings — very concentrated.")

    return True, warnings_list


def get_sample_csv() -> str:
    """Return sample CSV template."""
    return """Stock,Weight (%)
RELIANCE,25
TCS,20
HDFCBANK,15
INFOSYS,12
ICICIBANK,10
HINDUNILVR,8
SUNPHARMA,5
BHARTIARTL,5
"""


def get_broker_csv_template(broker: str) -> str:
    """Return broker-specific CSV template."""
    templates = {
        "Zerodha": """Stock,Quantity,Avg Price
RELIANCE,10,2800
TCS,5,3600
HDFCBANK,20,1500
""",
        "Groww": """Stock,Value (₹)
RELIANCE,28000
TCS,18000
HDFCBANK,30000
""",
        "Generic": get_sample_csv(),
    }
    return templates.get(broker, get_sample_csv())


def format_currency(value: float, currency: str = "INR") -> str:
    """Format value as Indian currency with crore/lakh notation."""
    if currency != "INR":
        return f"${value:,.2f}"

    if abs(value) >= 1e7:
        return f"₹{value/1e7:.2f} Cr"
    elif abs(value) >= 1e5:
        return f"₹{value/1e5:.2f} L"
    else:
        return f"₹{value:,.0f}"


def compute_portfolio_value(holdings: Dict[str, float],
                             current_prices: Dict[str, float],
                             purchase_prices: Dict[str, float],
                             quantities: Dict[str, int]) -> pd.DataFrame:
    """
    Compute P&L for each holding.
    """
    rows = []
    for stock in holdings:
        cp = current_prices.get(stock, 0)
        pp = purchase_prices.get(stock, cp)
        qty = quantities.get(stock, 0)
        invested = pp * qty
        current_val = cp * qty
        pnl = current_val - invested
        pnl_pct = (pnl / invested * 100) if invested > 0 else 0
        rows.append({
            "Stock": stock,
            "Qty": qty,
            "Avg Price": pp,
            "CMP": cp,
            "Invested (₹)": invested,
            "Current Value (₹)": current_val,
            "P&L (₹)": pnl,
            "P&L %": round(pnl_pct, 2),
        })

    return pd.DataFrame(rows)


def export_portfolio_json(portfolio: Dict) -> str:
    """Export portfolio to JSON string."""
    return json.dumps(portfolio, indent=2, default=str)


def import_portfolio_json(json_str: str) -> Optional[Dict]:
    """Import portfolio from JSON string."""
    try:
        return json.loads(json_str)
    except:
        return None


def sip_projection(monthly_amount: float, annual_return: float,
                   years: int) -> pd.DataFrame:
    """
    SIP growth projection using future value formula.
    FV = P * [(1+r)^n - 1] / r * (1+r)
    """
    monthly_rate = annual_return / 12
    rows = []
    total_invested = 0
    portfolio_value = 0

    for month in range(1, years * 12 + 1):
        total_invested += monthly_amount
        portfolio_value = (portfolio_value + monthly_amount) * (1 + monthly_rate)
        if month % 12 == 0:
            rows.append({
                "Year": month // 12,
                "Total Invested (₹)": round(total_invested, 0),
                "Portfolio Value (₹)": round(portfolio_value, 0),
                "Gains (₹)": round(portfolio_value - total_invested, 0),
                "Return (%)": round((portfolio_value / total_invested - 1) * 100, 2),
            })

    return pd.DataFrame(rows)
