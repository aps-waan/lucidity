"""
╔═══════════════════════════════════════════════════════════════════╗
║          LUCIDITY — Portfolio Intelligence Platform               ║
║                   Engineered for Clarity                          ║
╚═══════════════════════════════════════════════════════════════════╝

Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import time
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# ── Path setup ─────────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.data_fetcher import (
    fetch_price_data, fetch_benchmark, compute_returns,
    compute_portfolio_returns, load_sample_portfolio,
    normalize_ticker, get_stock_info, SECTOR_MAP, NIFTY50_STOCKS
)
from core.analytics import (
    annualized_return, annualized_volatility, sharpe_ratio, sortino_ratio,
    calmar_ratio, max_drawdown, drawdown_series, value_at_risk, conditional_var,
    beta, alpha, information_ratio, tracking_error,
    rolling_volatility, rolling_sharpe,
    risk_contribution, correlation_matrix, covariance_matrix,
    portfolio_health_score, portfolio_risk_grade,
    efficient_frontier, min_variance_portfolio, max_sharpe_portfolio,
    monte_carlo_simulation, monte_carlo_summary,
    stress_test, STRESS_SCENARIOS,
    sector_concentration, concentration_alerts, diversification_score,
    rebalancing_suggestions, RISK_FREE_RATE, TRADING_DAYS,
)
from modules.insight_engine import (
    generate_ai_insights, detect_market_regime, detect_weaknesses,
    diversification_suggestions, decision_analyzer,
    opportunity_scanner, assumption_stress_tester,
)
from ui.charts import (
    pie_chart, correlation_heatmap, rolling_volatility_chart,
    drawdown_chart, cumulative_returns_chart, efficient_frontier_chart,
    monte_carlo_chart, risk_contribution_bar, sector_bar_chart,
    health_score_gauge, stress_test_chart, returns_distribution,
    rolling_beta_chart, COLORS,
)
from utils.portfolio_manager import (
    parse_csv_portfolio, validate_portfolio, get_sample_csv,
    get_broker_csv_template, format_currency, sip_projection,
    export_portfolio_json,
)
from reports.report_generator import generate_markdown_report, weekly_health_summary

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Lucidity — Portfolio Intelligence",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global theme ── */
:root {
    --primary: #6C63FF;
    --secondary: #3ECFCF;
    --accent: #FF6584;
    --success: #43E97B;
    --warning: #F7971E;
    --danger: #FF416C;
    --bg: #0F1117;
    --card: #1A1D2E;
    --border: #2D3748;
    --text: #E2E8F0;
    --muted: #718096;
}

/* ── Metric cards ── */
.metric-card {
    background: linear-gradient(135deg, #1A1D2E 0%, #16213E 100%);
    border: 1px solid #2D3748;
    border-radius: 12px;
    padding: 18px 22px;
    margin: 6px 0;
    transition: transform 0.2s, box-shadow 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(108,99,255,0.15);
}
.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: #6C63FF;
    font-family: 'Inter', monospace;
}
.metric-label {
    font-size: 13px;
    color: #718096;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 4px;
}
.metric-delta {
    font-size: 12px;
    margin-top: 4px;
}
.metric-delta.positive { color: #43E97B; }
.metric-delta.negative { color: #FF416C; }

/* ── Section headers ── */
.section-header {
    font-size: 22px;
    font-weight: 700;
    color: #E2E8F0;
    border-left: 4px solid #6C63FF;
    padding-left: 14px;
    margin: 28px 0 16px 0;
}

/* ── Alert boxes ── */
.alert-high {
    background: rgba(255,65,108,0.12);
    border: 1px solid rgba(255,65,108,0.4);
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    color: #FF6584;
}
.alert-medium {
    background: rgba(247,151,30,0.12);
    border: 1px solid rgba(247,151,30,0.4);
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    color: #F7971E;
}
.alert-low {
    background: rgba(67,233,123,0.12);
    border: 1px solid rgba(67,233,123,0.4);
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    color: #43E97B;
}

/* ── Insight cards ── */
.insight-card {
    background: rgba(108,99,255,0.08);
    border: 1px solid rgba(108,99,255,0.25);
    border-radius: 10px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 14px;
    line-height: 1.6;
    color: #E2E8F0;
}

/* ── Hero banner ── */
.hero-banner {
    background: linear-gradient(135deg, #1A1D2E 0%, #0F3460 50%, #16213E 100%);
    border: 1px solid #2D3748;
    border-radius: 16px;
    padding: 32px 40px;
    margin-bottom: 28px;
    text-align: center;
}
.hero-title {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF, #3ECFCF, #FF6584);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
}
.hero-subtitle {
    color: #718096;
    font-size: 16px;
    max-width: 600px;
    margin: 0 auto;
}

/* ── Sidebar ── */
.sidebar-logo {
    text-align: center;
    padding: 16px 8px;
    font-size: 26px;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF, #3ECFCF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

/* ── Tables ── */
.stDataFrame { border-radius: 8px; }
.stDataFrame thead th { background: #1A1D2E !important; color: #6C63FF !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: #1A1D2E;
    border-radius: 10px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 18px;
    color: #718096;
}
.stTabs [aria-selected="true"] {
    background: #6C63FF !important;
    color: white !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6C63FF, #4F46E5);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-weight: 600;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.88; }

/* ── Grade badge ── */
.grade-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 20px;
    font-weight: 800;
    background: linear-gradient(135deg, #6C63FF, #3ECFCF);
    color: white;
}

/* ── Page nav bar ── */
.nav-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 4px 0;
}
button[kind="secondary"] {
    background: #1A1D2E !important;
    border: 1px solid #2D3748 !important;
    color: #E2E8F0 !important;
    border-radius: 8px !important;
}
/* Next section button — accent color */
div[data-testid="stButton"] button[kind="secondary"]:has(span:contains("Next")) {
    background: linear-gradient(135deg, #6C63FF22, #3ECFCF22) !important;
    border-color: #6C63FF !important;
    color: #6C63FF !important;
}

</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

PAGES = [
    "🏠 Overview",
    "📊 Risk Analytics",
    "🧠 Portfolio Intelligence",
    "🌐 Diversification",
    "🤖 AI Insights",
    "📈 Benchmark",
    "📄 Reports",
    "🧩 Strategic Intel",
    "👁️ Watchlist",
]

PAGE_TABS = {
    "📊 Risk Analytics":         ["📈 Volatility", "📉 Drawdown", "🔗 Correlation", "⚡ Risk Contribution"],
    "🧠 Portfolio Intelligence": ["🎯 Efficient Frontier", "🎲 Monte Carlo", "📐 Quant Models"],
    "🤖 AI Insights":            ["🧠 Portfolio Insights", "📡 Market Regime", "⚠️ Weakness Detector", "🎯 Decision Analyzer"],
    "📄 Reports":                ["📋 Full Report", "📬 Weekly Summary", "📥 Export"],
    "🧩 Strategic Intel":        ["🔍 Problem Decomposition", "⚔️ Trade-off Analyzer", "🔭 Scenario Simulator"],
}


def init_session_state():
    defaults = {
        "portfolio": None,
        "prices": None,
        "returns": None,
        "bench_returns": None,
        "port_returns": None,
        "weights": None,
        "tickers": None,
        "loaded": False,
        "benchmark": "NIFTY50",
        "period": "1y",
        "portfolio_value": 1_000_000,
        "portfolio_name": "My Portfolio",
        "multi_portfolios": {},
        "watchlist": [],
        "notes": {},
        "tier": "Pro",
        "current_page_idx": 0,
        "tab_indices": {p: 0 for p in PAGE_TABS},
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session_state()


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def metric_card(label: str, value: str, delta: str = None,
                delta_positive: bool = True, icon: str = ""):
    delta_class = "positive" if delta_positive else "negative"
    delta_html = (f'<div class="metric-delta {delta_class}">{delta}</div>'
                  if delta else "")
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{icon} {label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def insight_card(text: str):
    st.markdown(f'<div class="insight-card">{text}</div>', unsafe_allow_html=True)


def alert_box(text: str, severity: str = "medium"):
    cls = f"alert-{severity.lower()}"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def section_header(title: str):
    st.markdown(f'<div class="section-header">{title}</div>',
                unsafe_allow_html=True)


def custom_tabs(page_key: str, labels: list) -> int:
    """
    Fully session-state-driven tab bar.
    Returns the index of the currently active tab.
    Each tab is a single st.button — no duplicate markdown divs.
    """
    active = st.session_state.tab_indices.get(page_key, 0)
    active = max(0, min(active, len(labels) - 1))

    cols = st.columns(len(labels))
    for i, (col, label) in enumerate(zip(cols, labels)):
        with col:
            if st.button(
                label,
                key=f"tab_btn_{page_key}_{i}",
                use_container_width=True,
                type="primary" if i == active else "secondary",
            ):
                st.session_state.tab_indices[page_key] = i
                st.rerun()

    st.markdown(
        '<div style="border-bottom:2px solid #6C63FF;margin:2px 0 16px 0"></div>',
        unsafe_allow_html=True,
    )
    return active


def tab_next_button(page_name: str, current_tab_idx: int, total_tabs: int):
    """Render a Next Section button that advances the active tab."""
    if current_tab_idx < total_tabs - 1:
        tabs = PAGE_TABS.get(page_name, [])
        next_label = tabs[current_tab_idx + 1] if tabs else "Next"
        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns([3, 2, 3])
        with c2:
            if st.button(f"Next: {next_label} →",
                         key=f"tab_next_{page_name}_{current_tab_idx}",
                         use_container_width=True):
                st.session_state.tab_indices[page_name] = current_tab_idx + 1
                st.rerun()


def load_portfolio_data(holdings: Dict[str, float], total_value: float,
                         period: str, benchmark: str) -> bool:
    """Fetch all data and compute all metrics. Stores in session state."""
    tickers_ns = {
        stock: normalize_ticker(stock)
        for stock in holdings.keys()
    }
    ticker_list = list(tickers_ns.values())

    with st.spinner("🔄 Fetching market data..."):
        prices = fetch_price_data(ticker_list, period=period)
        if prices.empty:
            st.error("Failed to fetch price data. Check ticker symbols.")
            return False

        bench_series = fetch_benchmark(benchmark, period=period)
        if bench_series.empty:
            st.error("Failed to fetch benchmark data.")
            return False

    with st.spinner("⚙️ Computing analytics..."):
        # Clean column names
        prices.columns = [c.replace(".NS", "").replace(".BO", "")
                          for c in prices.columns]

        available = [s for s in holdings.keys() if s in prices.columns]
        if not available:
            st.error("No matching price data found for portfolio stocks.")
            return False

        weights_raw = {s: holdings[s] for s in available}
        total_w = sum(weights_raw.values())
        weights = {s: w / total_w for s, w in weights_raw.items()}

        port_ret = compute_portfolio_returns(prices, weights)
        stock_returns = compute_returns(prices[available])

        # Align benchmark
        bench_aligned = bench_series.reindex(port_ret.index).ffill().bfill()
        bench_aligned = bench_aligned.pct_change().dropna()
        port_ret = port_ret.reindex(bench_aligned.index).dropna()
        bench_aligned = bench_aligned.reindex(port_ret.index).dropna()

    st.session_state.prices = prices[available]
    st.session_state.returns = stock_returns
    st.session_state.port_returns = port_ret
    st.session_state.bench_returns = bench_aligned
    st.session_state.weights = weights
    st.session_state.tickers = tickers_ns
    st.session_state.portfolio_value = total_value
    st.session_state.loaded = True
    return True


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-logo">💎 LUCIDITY</div>',
                    unsafe_allow_html=True)
        st.markdown("*Portfolio Intelligence Platform*")
        st.divider()

        # ── Tier badge
        tier = st.selectbox("📌 Plan Tier",
                            ["Basic", "Pro", "Premium"],
                            index=["Basic", "Pro", "Premium"].index(
                                st.session_state.tier))
        st.session_state.tier = tier

        st.divider()

        # ── Portfolio Input Method
        st.markdown("### 📁 Portfolio Setup")
        input_method = st.radio("Input Method",
                                ["📝 Manual Entry", "📂 Import CSV",
                                 "🎯 Load Demo"],
                                label_visibility="collapsed")

        holdings = {}

        if input_method == "🎯 Load Demo":
            demo = load_sample_portfolio()
            holdings = demo["holdings"]
            st.session_state.portfolio_name = demo["name"]
            pv = st.number_input("Portfolio Value (₹)",
                                  value=int(demo["total_value"]),
                                  step=10000)
            st.session_state.portfolio_value = pv
            st.info("Demo: NIFTY 50 top-8 by market cap")

        elif input_method == "📝 Manual Entry":
            st.session_state.portfolio_name = st.text_input(
                "Portfolio Name", value=st.session_state.portfolio_name)
            pv = st.number_input("Total Value (₹)",
                                  value=int(st.session_state.portfolio_value),
                                  step=10000)
            st.session_state.portfolio_value = pv

            st.markdown("**Enter holdings (Stock: Weight %)**")
            n_stocks = st.number_input("Number of stocks", 2, 25, 5)
            for i in range(n_stocks):
                col_a, col_b = st.columns([2, 1])
                with col_a:
                    stock = st.text_input(f"Stock {i+1}", key=f"stock_{i}",
                                          placeholder="RELIANCE").strip().upper()
                with col_b:
                    weight = st.number_input(f"Wt%", 0.1, 100.0, 20.0,
                                             key=f"wt_{i}")
                if stock:
                    holdings[stock] = weight

        elif input_method == "📂 Import CSV":
            st.session_state.portfolio_name = st.text_input(
                "Portfolio Name", value=st.session_state.portfolio_name)
            pv = st.number_input("Total Value (₹)",
                                  value=int(st.session_state.portfolio_value),
                                  step=10000)
            st.session_state.portfolio_value = pv

            broker = st.selectbox("Broker Format",
                                  ["Generic", "Zerodha", "Groww"])

            # Show template
            with st.expander("📋 CSV Template"):
                template = get_broker_csv_template(broker)
                st.code(template, language="csv")
                st.download_button("⬇️ Download Template",
                                   template, "portfolio_template.csv",
                                   "text/csv")

            uploaded = st.file_uploader("Upload CSV", type=["csv"])
            if uploaded:
                parsed, err = parse_csv_portfolio(uploaded)
                if err:
                    st.error(err)
                elif parsed:
                    holdings = parsed
                    st.success(f"✅ Loaded {len(holdings)} holdings")

        st.divider()

        # ── Settings
        st.markdown("### ⚙️ Settings")
        st.session_state.benchmark = st.selectbox(
            "Benchmark", ["NIFTY50", "SENSEX", "NIFTY_BANK", "NIFTY_IT", "SP500"],
        )
        st.session_state.period = st.selectbox(
            "Data Period", ["6mo", "1y", "2y", "3y", "5y"],
            index=1,
        )

        st.divider()

        # ── Load Button
        if holdings:
            valid, warnings_list = validate_portfolio(holdings)
            if warnings_list:
                for w in warnings_list[:2]:
                    st.warning(w, icon="⚠️")

            if st.button("🚀 Analyze Portfolio", use_container_width=True):
                success = load_portfolio_data(
                    holdings,
                    st.session_state.portfolio_value,
                    st.session_state.period,
                    st.session_state.benchmark,
                )
                if success:
                    st.session_state.portfolio = holdings
                    st.success("✅ Portfolio loaded!")
                    st.balloons()
        else:
            st.button("🚀 Analyze Portfolio", disabled=True,
                      use_container_width=True)

        st.divider()
        st.markdown("""
        <div style='text-align:center; color:#718096; font-size:11px; padding:8px'>
        💎 Lucidity v1.0<br>
        Portfolio Intelligence Platform<br>
        Built on Axiom
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align:center; padding: 10px 4px 4px 4px;'>
            <a href='https://linkedin.com/in/aps-waan' target='_blank'
               style='color:#6C63FF; text-decoration:none; font-size:12px; font-weight:600;
                      background:rgba(108,99,255,0.12); border:1px solid rgba(108,99,255,0.3);
                      border-radius:6px; padding:5px 10px; display:block; margin-bottom:6px;'>
               🔗 LinkedIn
            </a>
            <a href='https://github.com/aps-waan?tab=repositories' target='_blank'
               style='color:#3ECFCF; text-decoration:none; font-size:12px; font-weight:600;
                      background:rgba(62,207,207,0.12); border:1px solid rgba(62,207,207,0.3);
                      border-radius:6px; padding:5px 10px; display:block;'>
               🐙 GitHub Projects
            </a>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: OVERVIEW / DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

def page_overview():
    if not st.session_state.loaded:
        # Landing page
        st.markdown("""
        <div class="hero-banner">
            <div class="hero-title">💎 LUCIDITY</div>
            <div class="hero-subtitle">
                Portfolio Intelligence Platform · Institution-grade analytics for every investor
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-label">📊 Core Analytics</div>
                <div style="color:#E2E8F0; margin-top:8px; font-size:14px">
                Risk metrics · Correlation heatmaps · Rolling volatility · Benchmark comparison
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-label">🧠 AI Insights</div>
                <div style="color:#E2E8F0; margin-top:8px; font-size:14px">
                Portfolio weakness detection · Regime analysis · Diversification scoring · Decision analysis
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-label">🎯 Quant Models</div>
                <div style="color:#E2E8F0; margin-top:8px; font-size:14px">
                Efficient frontier · Monte Carlo simulation · Stress testing · Factor exposure
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🚀 Get Started")
        st.markdown("**Choose a portfolio input method in the sidebar** → Click **Analyze Portfolio**")

        with st.expander("📋 Sample CSV Format"):
            st.code(get_sample_csv(), language="csv")
        return

    # ── Dashboard ─────────────────────────────────────────────────────────────
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns
    weights = st.session_state.weights
    pv = st.session_state.portfolio_value

    ann_ret = annualized_return(port_ret)
    ann_vol = annualized_volatility(port_ret)
    sr = sharpe_ratio(port_ret)
    mdd = max_drawdown(port_ret)
    b = beta(port_ret, bench_ret)
    a = alpha(port_ret, bench_ret)
    bench_ann = annualized_return(bench_ret)
    health = portfolio_health_score(port_ret, bench_ret, weights)
    risk_grade = portfolio_risk_grade(ann_vol, mdd, b)

    st.markdown(f"""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px">
        <div>
            <span style="font-size:26px; font-weight:700; color:#E2E8F0">
                {st.session_state.portfolio_name}
            </span>
            <span style="margin-left:12px; color:#718096; font-size:14px">
                {format_currency(pv)} · {st.session_state.benchmark} benchmark
            </span>
        </div>
        <div>
            <span style="font-size:13px; color:#718096">{risk_grade}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Key metrics row
    cols = st.columns(6)
    metrics = [
        ("Return (Ann.)", f"{ann_ret*100:.1f}%",
         f"vs {bench_ann*100:.1f}% benchmark", ann_ret > bench_ann, "📈"),
        ("Volatility", f"{ann_vol*100:.1f}%", None, True, "📊"),
        ("Sharpe Ratio", f"{sr:.2f}",
         "Excellent" if sr > 1.5 else ("Good" if sr > 1 else "Fair"), sr > 1, "⚡"),
        ("Max Drawdown", f"{mdd*100:.1f}%", None, False, "📉"),
        ("Beta", f"{b:.2f}",
         "Defensive" if b < 0.9 else ("Market" if b < 1.1 else "Aggressive"),
         b < 1.2, "⚖️"),
        ("Alpha", f"{a*100:.1f}%",
         "Outperforming" if a > 0 else "Underperforming", a > 0, "🏆"),
    ]
    for col, (label, val, delta, pos, icon) in zip(cols, metrics):
        with col:
            metric_card(label, val, delta, pos, icon)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Health Score + Cumulative Returns
    col_gauge, col_chart = st.columns([1, 2])
    with col_gauge:
        fig_gauge = health_score_gauge(health["overall"])
        st.plotly_chart(fig_gauge, use_container_width=True)

        # Grade breakdown
        for component, score in health.items():
            if component not in ["overall", "grade"]:
                label = component.replace("_", " ").title()
                bar_filled = int(score / 10)
                bar = "█" * bar_filled + "░" * (10 - bar_filled)
                color = "#43E97B" if score > 70 else "#F7971E" if score > 50 else "#FF416C"
                st.markdown(
                    f'<div style="font-size:12px; color:#718096; margin:2px 0">'
                    f'{label}: <span style="color:{color}">{bar} {score}</span></div>',
                    unsafe_allow_html=True
                )

    with col_chart:
        fig_cum = cumulative_returns_chart(
            port_ret, bench_ret,
            st.session_state.portfolio_name,
            st.session_state.benchmark
        )
        st.plotly_chart(fig_cum, use_container_width=True)

    # ── Allocation + AI Insights
    col_pie, col_insights = st.columns([1, 2])
    with col_pie:
        labels = list(weights.keys())
        values = [w * 100 for w in weights.values()]
        fig_pie = pie_chart(labels, values, "Portfolio Allocation")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_insights:
        section_header("🧠 AI Portfolio Insights")
        insights = generate_ai_insights(
            port_ret, bench_ret, weights, SECTOR_MAP,
            st.session_state.portfolio_name
        )
        for insight in insights:
            insight_card(insight)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: RISK ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════

def page_risk():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("📊 Risk Analytics")
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns
    weights = st.session_state.weights
    returns = st.session_state.returns

    PAGE = "📊 Risk Analytics"
    tab_labels = PAGE_TABS[PAGE]
    active_tab = custom_tabs(PAGE, tab_labels)

    if active_tab == 0:
        roll_vol = rolling_volatility(port_ret, 30)
        ann_vol = annualized_volatility(port_ret)
        fig = rolling_volatility_chart(roll_vol, ann_vol)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            metric_card("Ann. Volatility", f"{ann_vol*100:.2f}%", icon="📊")
        with col2:
            metric_card("VaR (95%)",
                        f"{value_at_risk(port_ret)*100:.2f}%",
                        "Daily worst-case", False, "⚠️")
        with col3:
            metric_card("CVaR (95%)",
                        f"{conditional_var(port_ret)*100:.2f}%",
                        "Expected shortfall", False, "🔴")
        with col4:
            metric_card("Sortino Ratio",
                        f"{sortino_ratio(port_ret):.2f}",
                        icon="📐")

        # Rolling volatility per stock
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Individual Stock Volatilities")
        stock_vols = {}
        for col in returns.columns:
            stock_vols[col] = annualized_volatility(returns[col]) * 100

        vol_df = pd.DataFrame.from_dict(stock_vols, orient="index",
                                          columns=["Ann. Volatility (%)"])
        vol_df = vol_df.sort_values("Ann. Volatility (%)", ascending=False)
        vol_df["Ann. Volatility (%)"] = vol_df["Ann. Volatility (%)"].round(2)
        st.dataframe(vol_df, use_container_width=True)

        # Rolling Sharpe
        roll_sharpe = rolling_sharpe(port_ret, 60)
        fig_rs = go.Figure()
        fig_rs.add_trace(go.Scatter(
            x=roll_sharpe.index, y=roll_sharpe.values,
            mode="lines", name="60-Day Rolling Sharpe",
            line=dict(color=COLORS["secondary"], width=2),
            fill="tozeroy", fillcolor="rgba(62,207,207,0.08)",
        ))
        fig_rs.add_hline(y=1.0, line_dash="dash", line_color=COLORS["success"],
                         annotation_text="Sharpe = 1")
        fig_rs.add_hline(y=0, line_color=COLORS["danger"], line_dash="dot")
        fig_rs.update_layout(
            title="60-Day Rolling Sharpe Ratio",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text"]),
            xaxis=dict(gridcolor=COLORS["grid"]),
            yaxis=dict(gridcolor=COLORS["grid"]),
        )
        st.plotly_chart(fig_rs, use_container_width=True)
        tab_next_button(PAGE, 0, len(tab_labels))

    if active_tab == 1:
        dd_series = drawdown_series(port_ret)
        fig_dd = drawdown_chart(dd_series)
        st.plotly_chart(fig_dd, use_container_width=True)

        mdd = max_drawdown(port_ret)
        calmar = calmar_ratio(port_ret)
        ann_ret = annualized_return(port_ret)

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("Max Drawdown", f"{mdd*100:.2f}%", icon="📉")
        with c2: metric_card("Calmar Ratio", f"{calmar:.3f}", icon="⚖️")
        with c3: metric_card("Ann. Return", f"{ann_ret*100:.2f}%", icon="📈")
        with c4:
            avg_dd = float(dd_series[dd_series < 0].mean()) * 100
            metric_card("Avg Drawdown", f"{avg_dd:.2f}%", icon="📊")

        # Returns distribution
        fig_dist = returns_distribution(port_ret)
        st.plotly_chart(fig_dist, use_container_width=True)
        tab_next_button(PAGE, 1, len(tab_labels))

    if active_tab == 2:
        corr = correlation_matrix(st.session_state.returns)
        fig_hm = correlation_heatmap(corr)
        st.plotly_chart(fig_hm, use_container_width=True)

        # Correlation summary insights
        corr_upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
        avg_corr = float(corr_upper.stack().mean())
        max_corr_pair = corr_upper.stack().idxmax()
        min_corr_pair = corr_upper.stack().idxmin()

        c1, c2, c3 = st.columns(3)
        with c1:
            metric_card("Average Correlation", f"{avg_corr:.3f}",
                        "Lower is better for diversification",
                        avg_corr < 0.5, "🔗")
        with c2:
            metric_card("Most Correlated",
                        f"{max_corr_pair[0]} / {max_corr_pair[1]}",
                        f"r = {corr.loc[max_corr_pair[0], max_corr_pair[1]]:.3f}",
                        False, "🔴")
        with c3:
            metric_card("Least Correlated",
                        f"{min_corr_pair[0]} / {min_corr_pair[1]}",
                        f"r = {corr.loc[min_corr_pair[0], min_corr_pair[1]]:.3f}",
                        True, "🟢")

        # Rolling beta
        fig_beta = rolling_beta_chart(port_ret, bench_ret, 60)
        st.plotly_chart(fig_beta, use_container_width=True)
        tab_next_button(PAGE, 2, len(tab_labels))

    if active_tab == 3:
        w_arr = np.array(list(weights.values()))
        cov = covariance_matrix(st.session_state.returns)
        stocks_present = [s for s in weights.keys() if s in cov.index]
        if stocks_present:
            cov_sub = cov.loc[stocks_present, stocks_present]
            w_sub = np.array([weights[s] for s in stocks_present])
            w_sub = w_sub / w_sub.sum()
            rc = risk_contribution(w_sub, cov_sub)
            fig_rc = risk_contribution_bar(stocks_present, list(rc))
            st.plotly_chart(fig_rc, use_container_width=True)

            rc_df = pd.DataFrame({
                "Stock": stocks_present,
                "Portfolio Weight %": [round(weights[s]*100, 2) for s in stocks_present],
                "Risk Contribution %": [round(float(r)*100, 2) for r in rc],
            })
            rc_df["Risk/Weight Ratio"] = (
                rc_df["Risk Contribution %"] / rc_df["Portfolio Weight %"]
            ).round(3)
            rc_df = rc_df.sort_values("Risk Contribution %", ascending=False)
            st.dataframe(rc_df, use_container_width=True, hide_index=True)

            st.markdown("*Stocks with Risk/Weight > 1.0 contribute disproportionate risk.*")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: PORTFOLIO INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════

def page_intelligence():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("🧠 Portfolio Intelligence")
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns
    weights = st.session_state.weights
    returns = st.session_state.returns
    pv = st.session_state.portfolio_value

    PAGE = "🧠 Portfolio Intelligence"
    tab_labels = PAGE_TABS[PAGE]
    active_tab = custom_tabs(PAGE, tab_labels)

    if active_tab == 0:
        if st.session_state.tier == "Basic":
            st.info("🔒 Efficient Frontier is available on **Pro** and **Premium** plans.")
            return

        st.markdown("*Explore the risk-return trade-off space for your assets.*")
        n_port = st.slider("Simulated Portfolios", 300, 2000, 800, 100)

        with st.spinner("Computing efficient frontier..."):
            frontier = efficient_frontier(returns, n_portfolios=n_port)
            msp = max_sharpe_portfolio(returns)
            mvp = min_variance_portfolio(returns)

            cur_vol = annualized_volatility(port_ret)
            cur_ret = annualized_return(port_ret)

            # Max Sharpe stats
            ms_w = np.array(list(msp.values()))
            ms_ret = float(np.dot(ms_w, returns.mean() * TRADING_DAYS))
            ms_vol = float(np.sqrt(ms_w @ (returns.cov() * TRADING_DAYS).values @ ms_w))

            # Min Var stats
            mv_w = np.array(list(mvp.values()))
            mv_ret = float(np.dot(mv_w, returns.mean() * TRADING_DAYS))
            mv_vol = float(np.sqrt(mv_w @ (returns.cov() * TRADING_DAYS).values @ mv_w))

        fig_ef = efficient_frontier_chart(
            frontier, cur_vol, cur_ret, ms_vol, ms_ret, mv_vol, mv_ret
        )
        st.plotly_chart(fig_ef, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🏆 Max Sharpe Portfolio")
            ms_df = pd.DataFrame.from_dict(msp, orient="index",
                                            columns=["Optimal Weight"])
            ms_df["Optimal Weight"] = (ms_df["Optimal Weight"] * 100).round(2)
            ms_df["Current Weight %"] = [round(weights.get(s, 0) * 100, 2)
                                          for s in ms_df.index]
            ms_df["Difference"] = ms_df["Optimal Weight"] - ms_df["Current Weight %"]
            st.dataframe(ms_df, use_container_width=True)

        with c2:
            st.markdown("#### 🛡️ Min Variance Portfolio")
            mv_df = pd.DataFrame.from_dict(mvp, orient="index",
                                            columns=["Min-Var Weight"])
            mv_df["Min-Var Weight"] = (mv_df["Min-Var Weight"] * 100).round(2)
            mv_df["Current Weight %"] = [round(weights.get(s, 0) * 100, 2)
                                          for s in mv_df.index]
            st.dataframe(mv_df, use_container_width=True)
            tab_next_button(PAGE, 0, len(tab_labels))

    if active_tab == 1:
        if st.session_state.tier == "Basic":
            st.info("🔒 Monte Carlo is available on **Premium** plan.")
            return

        st.markdown("*Simulate thousands of future portfolio paths using Geometric Brownian Motion.*")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            n_sim = st.slider("Simulations", 200, 2000, 1000, 100)
        with col_b:
            n_days = st.slider("Projection Days", 63, 504, 252, 63)
        with col_c:
            init_val = st.number_input("Initial Value (₹)", value=int(pv), step=10000)

        if st.button("▶️ Run Monte Carlo Simulation"):
            with st.spinner(f"Running {n_sim:,} simulations..."):
                sim_df = monte_carlo_simulation(port_ret, init_val, n_sim, n_days)
                summary = monte_carlo_summary(sim_df)

            fig_mc = monte_carlo_chart(sim_df, init_val)
            st.plotly_chart(fig_mc, use_container_width=True)

            c1, c2, c3, c4, c5, c6 = st.columns(6)
            with c1:
                metric_card("Median Outcome",
                            format_currency(summary["median"]), icon="⚖️")
            with c2:
                metric_card("10th Percentile",
                            format_currency(summary["p10"]), icon="📉")
            with c3:
                metric_card("90th Percentile",
                            format_currency(summary["p90"]), icon="📈")
            with c4:
                metric_card("Prob. of Loss",
                            f"{summary['prob_loss']*100:.1f}%",
                            None, summary["prob_loss"] < 0.3, "⚠️")
            with c5:
                metric_card("Prob. of 2x",
                            f"{summary['prob_double']*100:.1f}%",
                            None, summary["prob_double"] > 0.2, "🚀")
            with c6:
                gain_loss = summary["median"] - init_val
                metric_card("Expected Gain",
                            format_currency(gain_loss),
                            None, gain_loss > 0, "💰")

    if active_tab == 2:
        if st.session_state.tier not in ["Pro", "Premium"]:
            st.info("🔒 Quant Models require **Pro** or **Premium** plan.")
            return

        sub_labels = ["🧨 Stress Testing", "📐 Assumption Tester"]
        sub_active = custom_tabs("🧠 Portfolio Intelligence_sub", sub_labels)

        if sub_active == 0:
            b_val = beta(port_ret, bench_ret)
            st.markdown(f"*Portfolio Beta: **{b_val:.2f}** — stress scenarios scaled accordingly.*")

            stress_df = stress_test(pv, b_val, STRESS_SCENARIOS)
            fig_stress = stress_test_chart(stress_df, pv)
            st.plotly_chart(fig_stress, use_container_width=True)

            stress_display = stress_df.copy()
            stress_display["Est. Loss (₹)"] = stress_display["Est. Loss (₹)"].apply(
                lambda x: format_currency(float(x)))
            stress_display["Remaining Value (₹)"] = stress_display["Remaining Value (₹)"].apply(
                lambda x: format_currency(float(x)))
            st.dataframe(stress_display, use_container_width=True, hide_index=True)

        if sub_active == 1:
            ann_ret = annualized_return(port_ret)
            ann_vol = annualized_volatility(port_ret)

            ca, cb, cc = st.columns(3)
            with ca:
                ret_assumption = st.slider("Expected Annual Return (%)",
                                           1.0, 35.0, float(ann_ret * 100), 0.5)
            with cb:
                vol_assumption = st.slider("Expected Volatility (%)",
                                           5.0, 60.0, float(ann_vol * 100), 1.0)
            with cc:
                years = st.slider("Investment Horizon (Years)", 1, 30, 10)

            assumption_df = assumption_stress_tester(
                ret_assumption / 100, vol_assumption / 100, pv, years
            )
            st.dataframe(assumption_df, use_container_width=True, hide_index=True)

            # SIP Tracker
            st.markdown("---")
            section_header("💰 SIP Portfolio Tracker")
            sip_a, sip_b, sip_c = st.columns(3)
            with sip_a:
                sip_amount = st.number_input("Monthly SIP (₹)", 1000, 500000, 10000, 1000)
            with sip_b:
                sip_return = st.slider("Expected Annual Return (%)", 5.0, 25.0, 12.0, 0.5)
            with sip_c:
                sip_years = st.slider("SIP Duration (Years)", 1, 40, 15)

            sip_df = sip_projection(sip_amount, sip_return / 100, sip_years)
            final_sip = sip_df.iloc[-1]
            c1, c2, c3 = st.columns(3)
            with c1:
                metric_card("Total Invested",
                            format_currency(float(final_sip["Total Invested (₹)"])),
                            icon="💵")
            with c2:
                metric_card("Portfolio Value",
                            format_currency(float(final_sip["Portfolio Value (₹)"])),
                            icon="💎")
            with c3:
                metric_card("Total Gains",
                            format_currency(float(final_sip["Gains (₹)"])),
                            icon="🚀")

            fig_sip = go.Figure()
            fig_sip.add_trace(go.Bar(
                x=sip_df["Year"], y=sip_df["Total Invested (₹)"],
                name="Invested", marker_color=COLORS["grid"],
            ))
            fig_sip.add_trace(go.Bar(
                x=sip_df["Year"], y=sip_df["Gains (₹)"],
                name="Gains", marker_color=COLORS["primary"],
            ))
            fig_sip.update_layout(
                barmode="stack", title="SIP Growth Over Time",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=COLORS["text"]),
                xaxis=dict(gridcolor=COLORS["grid"], title="Year"),
                yaxis=dict(gridcolor=COLORS["grid"], title="₹"),
            )
            st.plotly_chart(fig_sip, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: DIVERSIFICATION & SECTORS
# ═══════════════════════════════════════════════════════════════════════════════

def page_diversification():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("🌐 Diversification & Sector Analysis")
    weights = st.session_state.weights
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns

    # ── Diversification score
    div_score = diversification_score(weights, SECTOR_MAP)
    sector_df = sector_concentration(weights, SECTOR_MAP)
    alerts = concentration_alerts(weights, SECTOR_MAP)
    suggestions = diversification_suggestions(weights, SECTOR_MAP)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Diversification Score",
                    f"{div_score:.0f}/100",
                    "Well diversified" if div_score > 65 else "Needs improvement",
                    div_score > 65, "🌐")
    with c2:
        metric_card("Stock Count", str(len(weights)), icon="📊")
    with c3:
        n_sectors = len(sector_df)
        metric_card("Sectors", str(n_sectors),
                    "Good" if n_sectors >= 5 else "Low", n_sectors >= 5, "🏭")
    with c4:
        hhi = sum(w ** 2 for w in weights.values())
        metric_card("HHI Index", f"{hhi:.3f}",
                    "Concentrated" if hhi > 0.2 else "Diversified",
                    hhi < 0.2, "📐")

    st.markdown("<br>", unsafe_allow_html=True)

    col_sector, col_suggest = st.columns([1.5, 1])

    with col_sector:
        fig_sector = sector_bar_chart(sector_df)
        st.plotly_chart(fig_sector, use_container_width=True)

    with col_suggest:
        section_header("💡 Diversification Suggestions")
        for s in suggestions:
            insight_card(s)

        section_header("⚠️ Concentration Alerts")
        if alerts:
            for a in alerts:
                sev = "high" if "🔴" in a else "medium"
                alert_box(a, sev)
        else:
            alert_box("✅ No concentration alerts. Portfolio looks balanced.", "low")

    # ── Rebalancing suggestions
    st.markdown("---")
    section_header("⚖️ Portfolio Rebalancing")

    rb_col1, rb_col2 = st.columns(2)
    with rb_col1:
        st.markdown("**Set Target Allocation (%)**")
        target_weights = {}
        for stock in weights.keys():
            cur_pct = weights[stock] * 100
            target = st.number_input(f"{stock} target %",
                                      0.0, 100.0, cur_pct, 0.5,
                                      key=f"rb_{stock}")
            target_weights[stock] = target

    with rb_col2:
        total_target = sum(target_weights.values())
        if total_target > 0:
            norm_target = {k: v / total_target for k, v in target_weights.items()}
            rb_df = rebalancing_suggestions(
                {s: w * 100 for s, w in weights.items()},
                {s: w * 100 for s, w in norm_target.items()},
                st.session_state.portfolio_value,
                threshold=0.02
            )
            if not rb_df.empty:
                st.markdown("**Suggested Trades**")
                st.dataframe(rb_df, use_container_width=True, hide_index=True)
            else:
                st.success("✅ Portfolio is already within rebalancing threshold.")

    # ── Opportunity scanner
    st.markdown("---")
    section_header("🔍 Opportunity Scanner — NIFTY 50 Coverage")
    opportunities = opportunity_scanner(weights, NIFTY50_STOCKS)
    for opp in opportunities:
        insight_card(opp)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: AI INSIGHTS ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

def page_ai_insights():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("🤖 AI Insight Engine")
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns
    weights = st.session_state.weights

    PAGE = "🤖 AI Insights"
    tab_labels = PAGE_TABS[PAGE]
    active_tab = custom_tabs(PAGE, tab_labels)

    if active_tab == 0:
        insights = generate_ai_insights(
            port_ret, bench_ret, weights, SECTOR_MAP,
            st.session_state.portfolio_name
        )
        for insight in insights:
            insight_card(insight)
        tab_next_button(PAGE, 0, len(tab_labels))

    if active_tab == 1:
        regime = detect_market_regime(bench_ret, window=60)
        regime_name = regime["regime"]
        regime_colors = {
            "Bull": "#43E97B", "Bear": "#FF416C",
            "High Volatility": "#F7971E", "Sideways": "#3ECFCF",
            "Recovery": "#6C63FF"
        }
        color = regime_colors.get(regime_name, COLORS["primary"])

        st.markdown(f"""
        <div style="background: rgba(0,0,0,0.2); border: 1px solid {color};
                    border-radius:14px; padding:24px; margin-bottom:20px">
            <div style="font-size:36px; font-weight:800; color:{color}">
                {regime_name} Market
            </div>
            <div style="color:#E2E8F0; margin-top:8px; font-size:16px">
                {regime.get("description", "")}
            </div>
            <div style="margin-top:12px; font-size:13px; color:#718096">
                Confidence: {regime.get("confidence", 0)*100:.0f}% ·
                60-Day Return: {regime.get("recent_return_60d", 0)*100:+.1f}% ·
                Current Vol: {regime.get("current_volatility", 0)*100:.1f}%
            </div>
        </div>
        """, unsafe_allow_html=True)

        for signal in regime.get("signals", []):
            insight_card(signal)
        tab_next_button(PAGE, 1, len(tab_labels))

    if active_tab == 2:
        weaknesses = detect_weaknesses(
            port_ret, bench_ret, weights, SECTOR_MAP
        )
        for w in weaknesses:
            sev = w["severity"].lower()
            color_map = {"high": "high", "medium": "medium", "low": "low"}
            sev_class = color_map.get(sev, "medium")
            st.markdown(f"""
            <div class="alert-{sev_class}" style="margin-bottom:16px">
                <div style="font-size:16px; font-weight:700; margin-bottom:6px">
                    {w['issue']} <span style="font-size:12px; opacity:0.7">[{w['severity']}]</span>
                </div>
                <div style="font-size:13px; margin-bottom:8px">{w['detail']}</div>
                <div style="font-size:13px; opacity:0.85">
                    <b>Suggested Fix:</b> {w['fix']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        tab_next_button(PAGE, 2, len(tab_labels))

    if active_tab == 3:
        port_metrics = {
            "sharpe": sharpe_ratio(port_ret),
            "volatility": annualized_volatility(port_ret),
            "return": annualized_return(port_ret),
        }
        bench_metrics = {
            "sharpe": sharpe_ratio(bench_ret),
            "volatility": annualized_volatility(bench_ret),
            "return": annualized_return(bench_ret),
        }
        decisions = decision_analyzer(port_metrics, bench_metrics)
        for d in decisions:
            conf_color = (COLORS["success"] if d["confidence"] == "HIGH"
                          else COLORS["warning"])
            st.markdown(f"""
            <div class="insight-card">
                <div style="font-size:17px; font-weight:700; color:{conf_color}">
                    {d['decision']} 
                    <span style="font-size:12px; color:#718096">
                        [{d['confidence']} confidence]
                    </span>
                </div>
                <div style="margin-top:8px">{d['reasoning']}</div>
                <div style="margin-top:6px; opacity:0.7">
                    <b>Trade-off:</b> {d['trade_off']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Probability Estimator
        st.markdown("---")
        section_header("📊 Probability & Outcome Estimator")

        col_a, col_b = st.columns(2)
        with col_a:
            target_return = st.slider("Target Annual Return (%)", 5, 50, 20, 1)
        with col_b:
            horizon = st.slider("Horizon (Years)", 1, 10, 3)

        # Monte Carlo to estimate probability
        ann_ret_val = annualized_return(port_ret)
        ann_vol_val = annualized_volatility(port_ret)
        n_days_h = horizon * 252

        sims = monte_carlo_simulation(port_ret, 1.0, 500, n_days_h)
        final_vals = sims.iloc[-1]
        target_mult = (1 + target_return / 100) ** horizon
        prob = float((final_vals >= target_mult).mean())

        metric_card(
            f"Probability of ≥{target_return}% Return in {horizon}y",
            f"{prob*100:.1f}%",
            f"Based on {ann_ret_val*100:.1f}% historical return, {ann_vol_val*100:.1f}% vol",
            prob > 0.5, "🎯"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: BENCHMARK & PERFORMANCE
# ═══════════════════════════════════════════════════════════════════════════════

def page_benchmark():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("📊 Benchmark Comparison")
    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns

    # Full comparison table
    metrics_data = {
        "Metric": [
            "Annualized Return", "Annualized Volatility", "Sharpe Ratio",
            "Sortino Ratio", "Calmar Ratio", "Max Drawdown",
            "VaR (95%)", "CVaR (95%)", "Beta", "Alpha",
            "Information Ratio", "Tracking Error",
        ],
        "Portfolio": [
            f"{annualized_return(port_ret)*100:.2f}%",
            f"{annualized_volatility(port_ret)*100:.2f}%",
            f"{sharpe_ratio(port_ret):.3f}",
            f"{sortino_ratio(port_ret):.3f}",
            f"{calmar_ratio(port_ret):.3f}",
            f"{max_drawdown(port_ret)*100:.2f}%",
            f"{value_at_risk(port_ret)*100:.2f}%",
            f"{conditional_var(port_ret)*100:.2f}%",
            f"{beta(port_ret, bench_ret):.3f}",
            f"{alpha(port_ret, bench_ret)*100:.2f}%",
            f"{information_ratio(port_ret, bench_ret):.3f}",
            f"{tracking_error(port_ret, bench_ret)*100:.2f}%",
        ],
        "Benchmark": [
            f"{annualized_return(bench_ret)*100:.2f}%",
            f"{annualized_volatility(bench_ret)*100:.2f}%",
            f"{sharpe_ratio(bench_ret):.3f}",
            f"{sortino_ratio(bench_ret):.3f}",
            f"{calmar_ratio(bench_ret):.3f}",
            f"{max_drawdown(bench_ret)*100:.2f}%",
            f"{value_at_risk(bench_ret)*100:.2f}%",
            f"{conditional_var(bench_ret)*100:.2f}%",
            "1.000",
            "0.00%",
            "—", "—",
        ],
    }

    metrics_df = pd.DataFrame(metrics_data)
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)

    # Cumulative returns comparison
    fig_cum = cumulative_returns_chart(
        port_ret, bench_ret,
        st.session_state.portfolio_name,
        st.session_state.benchmark
    )
    st.plotly_chart(fig_cum, use_container_width=True)

    # Monthly returns comparison
    section_header("📅 Monthly Returns")
    port_monthly = port_ret.resample("ME").sum() * 100
    bench_monthly = bench_ret.resample("ME").sum() * 100

    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Bar(
        x=port_monthly.index, y=port_monthly.values,
        name="Portfolio", marker_color=COLORS["primary"], opacity=0.8,
    ))
    fig_monthly.add_trace(go.Bar(
        x=bench_monthly.index, y=bench_monthly.values,
        name="Benchmark", marker_color=COLORS["secondary"], opacity=0.6,
    ))
    fig_monthly.update_layout(
        barmode="group", title="Monthly Returns Comparison",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text"]),
        xaxis=dict(gridcolor=COLORS["grid"]),
        yaxis=dict(gridcolor=COLORS["grid"], title="Return (%)"),
    )
    st.plotly_chart(fig_monthly, use_container_width=True)

    # Outperformance count
    active = port_ret - bench_ret
    port_win_months = (port_monthly.values > bench_monthly.values).sum()
    total_months = len(port_monthly)
    win_rate = port_win_months / total_months if total_months > 0 else 0

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Monthly Win Rate",
                    f"{win_rate*100:.0f}%",
                    f"{port_win_months}/{total_months} months outperformed",
                    win_rate > 0.5, "🏆")
    with c2:
        metric_card("Best Month",
                    f"{float(port_monthly.max()):.2f}%", icon="🚀")
    with c3:
        metric_card("Worst Month",
                    f"{float(port_monthly.min()):.2f}%", icon="📉")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: REPORTS
# ═══════════════════════════════════════════════════════════════════════════════

def page_reports():
    if not st.session_state.loaded:
        st.info("Load a portfolio first."); return

    section_header("📄 Reports & Export")

    port_ret = st.session_state.port_returns
    bench_ret = st.session_state.bench_returns
    weights = st.session_state.weights
    pv = st.session_state.portfolio_value

    PAGE = "📄 Reports"
    tab_labels = PAGE_TABS[PAGE]
    active_tab = custom_tabs(PAGE, tab_labels)

    if active_tab == 0:
        if st.button("🔄 Generate Full Portfolio Report"):
            with st.spinner("Generating report..."):
                insights = generate_ai_insights(
                    port_ret, bench_ret, weights, SECTOR_MAP,
                    st.session_state.portfolio_name
                )
                weaknesses = detect_weaknesses(
                    port_ret, bench_ret, weights, SECTOR_MAP
                )
                report_md = generate_markdown_report(
                    st.session_state.portfolio_name,
                    port_ret, bench_ret, weights, SECTOR_MAP,
                    insights, weaknesses, pv
                )

            st.markdown(report_md)
            st.download_button(
                "⬇️ Download Report (Markdown)",
                report_md,
                f"lucidity_report_{datetime.now().strftime('%Y%m%d')}.md",
                "text/markdown",
            )
            tab_next_button(PAGE, 0, len(tab_labels))

    if active_tab == 1:
        if st.button("📬 Generate Weekly Summary"):
            with st.spinner("Generating weekly summary..."):
                now = pd.Timestamp.now()
                one_week_ago = now - pd.Timedelta(days=7)
                one_month_ago = now - pd.Timedelta(days=30)
                ytd_start = pd.Timestamp(now.year, 1, 1)

                def slice_returns(ret, start):
                    return ret[ret.index >= start]

                alerts = concentration_alerts(weights, SECTOR_MAP)
                summary = weekly_health_summary(
                    st.session_state.portfolio_name,
                    slice_returns(port_ret, one_week_ago),
                    slice_returns(port_ret, one_month_ago),
                    slice_returns(port_ret, ytd_start),
                    slice_returns(bench_ret, one_week_ago),
                    alerts,
                )
                st.markdown(summary)
                st.download_button(
                    "⬇️ Download Weekly Summary",
                    summary,
                    "lucidity_weekly.md",
                    "text/markdown",
                )
            tab_next_button(PAGE, 1, len(tab_labels))

    if active_tab == 2:
        section_header("💾 Export Data")
        st.markdown("*All exports in industry-standard formats — CSV and XLSX.*")

        # ── Build all DataFrames once ─────────────────────────────────────────
        # 1. Portfolio Allocation
        alloc_df = pd.DataFrame({
            "Stock": list(weights.keys()),
            "Weight (%)": [round(v * 100, 4) for v in weights.values()],
            "Value (INR)": [round(v * pv, 2) for v in weights.values()],
        }).sort_values("Weight (%)", ascending=False)

        # 2. Performance Metrics
        ann_ret  = annualized_return(port_ret)
        ann_vol  = annualized_volatility(port_ret)
        bench_ret_val = annualized_return(bench_ret)
        metrics_df = pd.DataFrame({
            "Metric": [
                "Annualized Return (%)", "Benchmark Return (%)", "Alpha (%)",
                "Annualized Volatility (%)", "Sharpe Ratio", "Sortino Ratio",
                "Calmar Ratio", "Max Drawdown (%)", "Beta",
                "VaR 95% (%)", "CVaR 95% (%)",
                "Information Ratio", "Tracking Error (%)",
            ],
            "Portfolio": [
                round(ann_ret * 100, 4),
                round(bench_ret_val * 100, 4),
                round(alpha(port_ret, bench_ret) * 100, 4),
                round(ann_vol * 100, 4),
                round(sharpe_ratio(port_ret), 4),
                round(sortino_ratio(port_ret), 4),
                round(calmar_ratio(port_ret), 4),
                round(max_drawdown(port_ret) * 100, 4),
                round(beta(port_ret, bench_ret), 4),
                round(value_at_risk(port_ret) * 100, 4),
                round(conditional_var(port_ret) * 100, 4),
                round(information_ratio(port_ret, bench_ret), 4),
                round(tracking_error(port_ret, bench_ret) * 100, 4),
            ],
        })

        # 3. Daily Returns
        returns_df = pd.DataFrame({
            "Date": port_ret.index,
            "Portfolio Return": port_ret.values.round(6),
            "Benchmark Return": bench_ret.reindex(port_ret.index).fillna(0).values.round(6),
        })

        # 4. Sector Exposure
        sector_df = sector_concentration(weights, SECTOR_MAP).reset_index()
        sector_df.columns = ["Sector", "Weight", "Weight (%)"]

        # 5. Correlation Matrix
        corr_df = correlation_matrix(st.session_state.returns).round(4)

        # 6. Stress Test
        b_val = beta(port_ret, bench_ret)
        stress_df = stress_test(pv, b_val, STRESS_SCENARIOS)

        # 7. Monthly Returns
        port_monthly = (port_ret.resample("ME").sum() * 100).round(4)
        bench_monthly = (bench_ret.resample("ME").sum() * 100).round(4)
        monthly_df = pd.DataFrame({
            "Month": port_monthly.index.strftime("%Y-%m"),
            "Portfolio (%)": port_monthly.values,
            "Benchmark (%)": bench_monthly.reindex(port_monthly.index).fillna(0).values,
        })

        # ── Export buttons ────────────────────────────────────────────────────
        st.markdown("### 📊 Individual CSV Exports")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.download_button(
                "⬇️ Allocation.csv",
                alloc_df.to_csv(index=False),
                "allocation.csv", "text/csv",
            )
            st.download_button(
                "⬇️ Performance Metrics.csv",
                metrics_df.to_csv(index=False),
                "performance_metrics.csv", "text/csv",
            )
        with c2:
            st.download_button(
                "⬇️ Daily Returns.csv",
                returns_df.to_csv(index=False),
                "daily_returns.csv", "text/csv",
            )
            st.download_button(
                "⬇️ Monthly Returns.csv",
                monthly_df.to_csv(index=False),
                "monthly_returns.csv", "text/csv",
            )
        with c3:
            st.download_button(
                "⬇️ Sector Exposure.csv",
                sector_df.to_csv(index=False),
                "sector_exposure.csv", "text/csv",
            )
            st.download_button(
                "⬇️ Stress Test.csv",
                stress_df.to_csv(index=False),
                "stress_test.csv", "text/csv",
            )

        # ── Full XLSX workbook ────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### 📗 Full XLSX Workbook (All Sheets)")
        st.caption("One Excel file with 7 sheets: Allocation, Metrics, Returns, Monthly, Sectors, Correlation, Stress Test")

        if st.button("📦 Generate Full XLSX Report", use_container_width=False):
            import io
            buf = io.BytesIO()
            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                alloc_df.to_excel(writer, sheet_name="Allocation", index=False)
                metrics_df.to_excel(writer, sheet_name="Performance Metrics", index=False)
                returns_df.to_excel(writer, sheet_name="Daily Returns", index=False)
                monthly_df.to_excel(writer, sheet_name="Monthly Returns", index=False)
                sector_df.to_excel(writer, sheet_name="Sector Exposure", index=False)
                corr_df.to_excel(writer, sheet_name="Correlation Matrix")
                stress_df.to_excel(writer, sheet_name="Stress Test", index=False)
            buf.seek(0)
            fname = f"lucidity_{st.session_state.portfolio_name.replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.xlsx"
            st.download_button(
                "⬇️ Download Full XLSX",
                buf.getvalue(),
                fname,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        # ── Notes ─────────────────────────────────────────────────────────────
        st.markdown("---")
        section_header("📝 Investment Thesis Notes")
        for stock in list(weights.keys()):
            with st.expander(f"📌 {stock} — Investment Thesis"):
                note_key = f"note_{stock}"
                current_note = st.session_state.notes.get(stock, "")
                note = st.text_area(
                    f"Why I own {stock}:",
                    value=current_note, key=note_key,
                    placeholder="Enter your investment thesis, target price, catalysts..."
                )
                if note:
                    st.session_state.notes[stock] = note


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: STRATEGIC INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════

def page_strategic():
    section_header("🧩 Strategic Intelligence")
    st.markdown("*Decision intelligence tools beyond traditional portfolio analytics.*")

    PAGE = "🧩 Strategic Intel"
    tab_labels = PAGE_TABS[PAGE]
    active_tab = custom_tabs(PAGE, tab_labels)

    if active_tab == 0:
        st.markdown("**Decompose any portfolio decision into structured components**")
        problem = st.text_area("Describe your investment problem or decision:",
                               placeholder="e.g., Should I sell my RELIANCE position after its 40% run-up?",
                               height=120)
        if st.button("🔍 Decompose Problem") and problem:
            st.markdown("### 🧠 Structured Analysis")

            framework = {
                "🎯 Core Question": "What specific decision needs to be made?",
                "📊 Key Variables": "What metrics should drive this decision?",
                "⚠️ Risk Factors": "What could go wrong with each option?",
                "📅 Time Horizon": "Is this a short-term trade or long-term investment?",
                "💡 Opportunity Cost": "What are the alternatives?",
                "🔁 Reversibility": "How easily can you undo this decision?",
            }

            for component, question in framework.items():
                insight_card(f"**{component}**: {question}")

            st.markdown("---")
            st.markdown("*Use these dimensions to structure your thinking before acting.*")
            tab_next_button(PAGE, 0, len(tab_labels))

    if active_tab == 1:
        st.markdown("**Analyze trade-offs between competing investment strategies**")

        c1, c2 = st.columns(2)
        with c1:
            option_a = st.text_input("Option A", placeholder="Hold current portfolio")
        with c2:
            option_b = st.text_input("Option B", placeholder="Rebalance to NIFTY 50 weights")

        dimensions = ["Return Potential", "Risk Level", "Liquidity", "Tax Impact", "Complexity"]
        scores_a = []
        scores_b = []

        if option_a and option_b:
            st.markdown("**Rate each dimension (1 = Low, 10 = High):**")
            for dim in dimensions:
                ca, cb, cc = st.columns([2, 1, 1])
                with ca:
                    st.markdown(f"**{dim}**")
                with cb:
                    sa = st.slider(f"{option_a[:15]}", 1, 10, 5, key=f"sa_{dim}")
                    scores_a.append(sa)
                with cc:
                    sb = st.slider(f"{option_b[:15]}", 1, 10, 5, key=f"sb_{dim}")
                    scores_b.append(sb)

            total_a = sum(scores_a)
            total_b = sum(scores_b)
            winner = option_a if total_a > total_b else option_b

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=scores_a + [scores_a[0]],
                theta=dimensions + [dimensions[0]],
                fill="toself",
                name=option_a,
                line_color=COLORS["primary"],
                fillcolor="rgba(108,99,255,0.2)",
            ))
            fig_radar.add_trace(go.Scatterpolar(
                r=scores_b + [scores_b[0]],
                theta=dimensions + [dimensions[0]],
                fill="toself",
                name=option_b,
                line_color=COLORS["secondary"],
                fillcolor="rgba(62,207,207,0.2)",
            ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color=COLORS["text"]),
                title=f"Trade-off Analysis: {option_a} vs {option_b}",
            )
            st.plotly_chart(fig_radar, use_container_width=True)

            insight_card(f"**Composite Score**: {option_a}: {total_a} | {option_b}: {total_b}")
            insight_card(f"**Recommendation**: Based on your ratings, **{winner}** scores higher overall.")
            tab_next_button(PAGE, 1, len(tab_labels))

    if active_tab == 2:
        st.markdown("**Simulate how your portfolio performs under different market scenarios**")

        if not st.session_state.loaded:
            st.info("Load a portfolio to run scenario simulations.")
            return

        scenarios = {
            "Base Case": 0.0,
            "Bull Market (+25%)": 0.25,
            "Bear Market (-25%)": -0.25,
            "Stagflation (flat + inflation)": -0.10,
            "Tech Rally (+40%)": 0.40,
            "Banking Crisis (-30%)": -0.30,
        }

        port_beta = beta(st.session_state.port_returns,
                         st.session_state.bench_returns)
        pv = st.session_state.portfolio_value

        rows = []
        for scenario, market_move in scenarios.items():
            port_move = market_move * port_beta
            new_val = pv * (1 + port_move)
            rows.append({
                "Scenario": scenario,
                "Market Move": f"{market_move*100:+.0f}%",
                "Portfolio Impact": f"{port_move*100:+.1f}%",
                "New Portfolio Value (₹)": format_currency(new_val),
                "Gain / Loss (₹)": format_currency(new_val - pv),
            })

        scenario_df = pd.DataFrame(rows)
        st.dataframe(scenario_df, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: WATCHLIST
# ═══════════════════════════════════════════════════════════════════════════════

def page_watchlist():
    section_header("👁️ Watchlist Intelligence")
    st.markdown("*Track stocks you're researching but haven't bought yet.*")

    # Add to watchlist
    col_a, col_b = st.columns([3, 1])
    with col_a:
        new_ticker = st.text_input("Add ticker to watchlist",
                                    placeholder="TATAMOTORS").upper().strip()
    with col_b:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Add") and new_ticker:
            if new_ticker not in st.session_state.watchlist:
                st.session_state.watchlist.append(new_ticker)
                st.success(f"Added {new_ticker}")

    if not st.session_state.watchlist:
        st.info("Add tickers to your watchlist to track them here.")
        return

    # Display watchlist with quick stats
    tickers_ns = [normalize_ticker(t) for t in st.session_state.watchlist]
    with st.spinner("Fetching watchlist data..."):
        prices = fetch_price_data(tickers_ns, period="6mo")

    if not prices.empty:
        rows = []
        for ticker, ticker_ns in zip(st.session_state.watchlist, tickers_ns):
            clean = ticker.replace(".NS", "")
            if clean in prices.columns:
                px_series = prices[clean].dropna()
                if len(px_series) > 2:
                    ret_6m = float((px_series.iloc[-1] / px_series.iloc[0]) - 1)
                    ret_1m = float((px_series.iloc[-1] / px_series.iloc[-22]) - 1) if len(px_series) > 22 else 0
                    vol = float(px_series.pct_change().std() * np.sqrt(252)) * 100
                    rows.append({
                        "Ticker": clean,
                        "Last Price": round(float(px_series.iloc[-1]), 2),
                        "1M Return": f"{ret_1m*100:+.1f}%",
                        "6M Return": f"{ret_6m*100:+.1f}%",
                        "Ann. Vol (%)": round(vol, 1),
                    })

        if rows:
            wl_df = pd.DataFrame(rows)
            st.dataframe(wl_df, use_container_width=True, hide_index=True)

    # Remove from watchlist
    if st.session_state.watchlist:
        to_remove = st.multiselect("Remove from watchlist:",
                                    st.session_state.watchlist)
        if st.button("🗑️ Remove Selected") and to_remove:
            st.session_state.watchlist = [
                t for t in st.session_state.watchlist if t not in to_remove
            ]
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN APP — NAVIGATION
# ═══════════════════════════════════════════════════════════════════════════════

def page_nav_bar():
    """Render Prev / page indicator / Next bar at the bottom of every page."""
    idx = st.session_state.current_page_idx
    total = len(PAGES)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<hr style="border-color:#2D3748; margin:8px 0">', unsafe_allow_html=True)

    col_prev, col_indicator, col_next = st.columns([1, 3, 1])

    with col_prev:
        if idx > 0:
            if st.button(f"← {PAGES[idx-1].split()[0]}  {' '.join(PAGES[idx-1].split()[1:])}",
                         key="nav_prev", use_container_width=True):
                st.session_state.current_page_idx -= 1
                st.rerun()

    with col_indicator:
        dots = ""
        for i, page in enumerate(PAGES):
            if i == idx:
                dots += f'<span style="color:#6C63FF; font-size:20px; margin:0 4px">●</span>'
            else:
                dots += f'<span style="color:#2D3748; font-size:14px; margin:0 4px">●</span>'
        st.markdown(
            f'<div style="text-align:center; padding-top:6px">{dots}</div>'
            f'<div style="text-align:center; color:#718096; font-size:12px; margin-top:4px">'
            f'{idx+1} / {total} — {PAGES[idx]}</div>',
            unsafe_allow_html=True
        )

    with col_next:
        if idx < total - 1:
            if st.button(f"{PAGES[idx+1].split()[0]}  {' '.join(PAGES[idx+1].split()[1:])} →",
                         key="nav_next", use_container_width=True):
                st.session_state.current_page_idx += 1
                st.rerun()

    # ── Creator links
    st.markdown("""
    <div style='text-align:center; margin-top:14px; padding-bottom:8px'>
        <span style='color:#4A5568; font-size:11px'>Built by </span>
        <a href='https://linkedin.com/in/aps-waan' target='_blank'
           style='color:#6C63FF; font-size:11px; font-weight:600; text-decoration:none;
                  margin: 0 6px'>🔗 LinkedIn</a>
        <span style='color:#4A5568; font-size:11px'>·</span>
        <a href='https://github.com/aps-waan?tab=repositories' target='_blank'
           style='color:#3ECFCF; font-size:11px; font-weight:600; text-decoration:none;
                  margin: 0 6px'>🐙 GitHub</a>
    </div>
    """, unsafe_allow_html=True)





def main():
    render_sidebar()

    # Sidebar nav — clicking updates current_page_idx
    selected = st.sidebar.radio(
        "Navigate",
        PAGES,
        index=st.session_state.current_page_idx,
        label_visibility="collapsed",
    )
    # Sync radio click → page index
    if PAGES.index(selected) != st.session_state.current_page_idx:
        st.session_state.current_page_idx = PAGES.index(selected)
        st.rerun()

    page_map = {
        "🏠 Overview":             page_overview,
        "📊 Risk Analytics":       page_risk,
        "🧠 Portfolio Intelligence": page_intelligence,
        "🌐 Diversification":      page_diversification,
        "🤖 AI Insights":          page_ai_insights,
        "📈 Benchmark":            page_benchmark,
        "📄 Reports":              page_reports,
        "🧩 Strategic Intel":      page_strategic,
        "👁️ Watchlist":            page_watchlist,
    }

    page_map[selected]()
    page_nav_bar()


if __name__ == "__main__":
    main()
