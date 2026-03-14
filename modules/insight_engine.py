"""
Lucidity - AI Insight Engine
Generates human-readable portfolio diagnostics and recommendations.
Uses rule-based logic + pattern recognition (no external API required).
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from core.analytics import (
    annualized_return, annualized_volatility, sharpe_ratio,
    max_drawdown, beta, alpha, diversification_score,
    concentration_alerts, sector_concentration, portfolio_health_score,
    RISK_FREE_RATE
)


# ── Market Regime Detection ────────────────────────────────────────────────────

def detect_market_regime(benchmark_returns: pd.Series,
                          window: int = 60) -> Dict:
    """
    Classify current market regime using trend + volatility signals.
    Regimes: Bull, Bear, High Volatility, Sideways, Recovery
    """
    if len(benchmark_returns) < window:
        return {"regime": "Insufficient Data", "confidence": 0.0, "signals": []}

    recent = benchmark_returns.tail(window)
    full_vol = benchmark_returns.std() * np.sqrt(252)
    recent_vol = recent.std() * np.sqrt(252)
    trend_20 = benchmark_returns.tail(20).mean() * 252
    trend_60 = benchmark_returns.tail(60).mean() * 252
    cum_60 = (1 + recent).prod() - 1

    signals = []
    regime_scores = {"Bull": 0, "Bear": 0, "High Volatility": 0,
                     "Sideways": 0, "Recovery": 0}

    # Trend signals
    if cum_60 > 0.15:
        regime_scores["Bull"] += 3
        signals.append("📈 Strong 60-day uptrend detected")
    elif cum_60 > 0.05:
        regime_scores["Bull"] += 1
        signals.append("📈 Mild positive trend")
    elif cum_60 < -0.15:
        regime_scores["Bear"] += 3
        signals.append("📉 Strong 60-day downtrend")
    elif cum_60 < -0.05:
        regime_scores["Bear"] += 1
        signals.append("📉 Mild negative trend")
    else:
        regime_scores["Sideways"] += 2
        signals.append("➡️ Range-bound market")

    # Volatility signals
    vol_ratio = recent_vol / full_vol if full_vol > 0 else 1
    if vol_ratio > 1.4:
        regime_scores["High Volatility"] += 3
        signals.append(f"⚡ Elevated volatility ({recent_vol*100:.1f}% vs {full_vol*100:.1f}% historical)")
    elif vol_ratio < 0.7:
        regime_scores["Bull"] += 1
        signals.append("😴 Low volatility environment")

    # Short vs long trend divergence
    if trend_20 > 0 and trend_60 < 0:
        regime_scores["Recovery"] += 2
        signals.append("🔄 Short-term recovery in bearish context")
    elif trend_20 < 0 and trend_60 > 0:
        regime_scores["Bear"] += 1
        signals.append("⚠️ Recent pullback in uptrend")

    regime = max(regime_scores, key=regime_scores.get)
    max_score = regime_scores[regime]
    confidence = min(1.0, max_score / 5.0)

    regime_descriptions = {
        "Bull": "Markets are trending upward. Growth assets likely to outperform.",
        "Bear": "Defensive positioning advised. Capital preservation priority.",
        "High Volatility": "Elevated uncertainty. Reduce position sizes, consider hedges.",
        "Sideways": "Flat market. Focus on dividend yield and mean-reversion plays.",
        "Recovery": "Early recovery signals. Gradual risk-on positioning may be appropriate.",
    }

    return {
        "regime": regime,
        "confidence": confidence,
        "description": regime_descriptions.get(regime, ""),
        "signals": signals,
        "recent_return_60d": float(cum_60),
        "current_volatility": float(recent_vol),
        "historical_volatility": float(full_vol),
    }


# ── Portfolio Weakness Detector ────────────────────────────────────────────────

def detect_weaknesses(returns: pd.Series, benchmark_returns: pd.Series,
                       weights: Dict[str, float],
                       sector_map: Dict[str, str]) -> List[Dict]:
    """
    Identify portfolio weaknesses with severity ratings.
    """
    weaknesses = []

    ann_ret = annualized_return(returns)
    ann_vol = annualized_volatility(returns)
    sr = sharpe_ratio(returns)
    mdd = max_drawdown(returns)
    b = beta(returns, benchmark_returns)
    a = alpha(returns, benchmark_returns)
    div_score = diversification_score(weights, sector_map)

    # Low Sharpe
    if sr < 0.5:
        weaknesses.append({
            "issue": "Poor Risk-Adjusted Returns",
            "severity": "HIGH" if sr < 0.3 else "MEDIUM",
            "detail": f"Sharpe ratio of {sr:.2f} is below acceptable threshold (0.5). "
                      f"Portfolio earns insufficient return per unit of risk taken.",
            "fix": "Consider replacing underperforming stocks with higher quality compounders. "
                   "Review if risk-free alternatives (FDs, liquid funds) offer comparable risk-adjusted returns."
        })

    # High drawdown
    if abs(mdd) > 0.30:
        weaknesses.append({
            "issue": "Severe Historical Drawdowns",
            "severity": "HIGH" if abs(mdd) > 0.45 else "MEDIUM",
            "detail": f"Portfolio experienced a max drawdown of {mdd*100:.1f}%. "
                      f"This implies significant loss periods that may trigger panic selling.",
            "fix": "Add defensive positions (FMCG, Pharma, utilities). "
                   "Set stop-loss discipline or add debt allocation as ballast."
        })

    # High volatility
    if ann_vol > 0.35:
        weaknesses.append({
            "issue": "Excessive Volatility",
            "severity": "HIGH" if ann_vol > 0.45 else "MEDIUM",
            "detail": f"Portfolio volatility of {ann_vol*100:.1f}% is elevated. "
                      f"High volatility makes it psychologically difficult to stay invested.",
            "fix": "Add low-correlation assets. Reduce small/mid-cap overweights. "
                   "Increase large-cap and blue-chip allocation."
        })

    # Negative alpha
    if a < -0.03:
        weaknesses.append({
            "issue": "Benchmark Underperformance",
            "severity": "HIGH" if a < -0.08 else "MEDIUM",
            "detail": f"Portfolio generates alpha of {a*100:.1f}% — lagging benchmark. "
                      f"An index fund would have outperformed this portfolio.",
            "fix": "Review individual stock contributions. Eliminate persistent underperformers. "
                   "Consider indexing the core (70%) and satellite (30%) approach."
        })

    # Poor diversification
    if div_score < 40:
        weaknesses.append({
            "issue": "Insufficient Diversification",
            "severity": "HIGH" if div_score < 25 else "MEDIUM",
            "detail": f"Diversification score of {div_score:.0f}/100. "
                      f"Portfolio is concentrated — a few stocks drive most outcomes.",
            "fix": "Add holdings across at least 4 sectors. "
                   "Ensure no single stock exceeds 20% of portfolio."
        })

    # High beta (market risk)
    if b > 1.4:
        weaknesses.append({
            "issue": "High Market Sensitivity",
            "severity": "MEDIUM",
            "detail": f"Portfolio beta of {b:.2f} amplifies market moves by {b:.1f}x. "
                      f"In a 10% market fall, portfolio loses ~{b*10:.0f}%.",
            "fix": "Reduce high-beta cyclicals. Add low-beta defensives or fixed income."
        })

    # Very low return
    if ann_ret < RISK_FREE_RATE:
        weaknesses.append({
            "issue": "Underperforming Risk-Free Rate",
            "severity": "HIGH",
            "detail": f"Portfolio return of {ann_ret*100:.1f}% is below the risk-free rate "
                      f"of {RISK_FREE_RATE*100:.1f}%. You bear equity risk for sub-FD returns.",
            "fix": "Urgently review the portfolio. Consider systematic redeployment into "
                   "higher-conviction positions or quality mutual funds."
        })

    if not weaknesses:
        weaknesses.append({
            "issue": "No Critical Weaknesses Found",
            "severity": "LOW",
            "detail": "Portfolio metrics are within healthy ranges.",
            "fix": "Continue monitoring. Focus on maintaining discipline and rebalancing quarterly."
        })

    return weaknesses


# ── AI Portfolio Insights ──────────────────────────────────────────────────────

def generate_ai_insights(returns: pd.Series, benchmark_returns: pd.Series,
                          weights: Dict[str, float],
                          sector_map: Dict[str, str],
                          portfolio_name: str = "Your Portfolio") -> List[str]:
    """
    Generate a list of natural-language portfolio insights.
    """
    insights = []
    ann_ret = annualized_return(returns)
    ann_vol = annualized_volatility(returns)
    sr = sharpe_ratio(returns)
    mdd = max_drawdown(returns)
    b = beta(returns, benchmark_returns)
    a = alpha(returns, benchmark_returns)
    div_score = diversification_score(weights, sector_map)

    # Return insight
    if ann_ret > 0.20:
        insights.append(f"🚀 **Strong Performance**: {portfolio_name} delivered {ann_ret*100:.1f}% annualized return — well ahead of most benchmarks.")
    elif ann_ret > RISK_FREE_RATE:
        insights.append(f"✅ **Positive Returns**: Portfolio earned {ann_ret*100:.1f}% annually, beating the risk-free rate.")
    else:
        insights.append(f"⚠️ **Weak Returns**: Portfolio returned only {ann_ret*100:.1f}% — below the risk-free rate of {RISK_FREE_RATE*100:.1f}%.")

    # Risk insight
    if sr > 1.5:
        insights.append(f"⭐ **Excellent Risk Efficiency**: Sharpe ratio of {sr:.2f} — exceptional return per unit of risk.")
    elif sr > 1.0:
        insights.append(f"👍 **Good Risk-Adjusted Returns**: Sharpe of {sr:.2f} reflects disciplined portfolio construction.")
    elif sr > 0.5:
        insights.append(f"📊 **Average Risk Efficiency**: Sharpe of {sr:.2f} is acceptable but has room to improve.")
    else:
        insights.append(f"❌ **Poor Risk-Adjusted Returns**: Sharpe of {sr:.2f} — consider reviewing portfolio composition.")

    # Drawdown insight
    if abs(mdd) < 0.15:
        insights.append(f"🛡️ **Resilient Portfolio**: Max drawdown of only {mdd*100:.1f}% shows strong downside protection.")
    elif abs(mdd) < 0.30:
        insights.append(f"📉 **Moderate Drawdowns**: Portfolio fell {mdd*100:.1f}% at worst — typical for equity portfolios.")
    else:
        insights.append(f"🚨 **Heavy Drawdowns**: Portfolio lost {mdd*100:.1f}% at its worst. This level of loss can trigger panic selling.")

    # Alpha insight
    if a > 0.05:
        insights.append(f"🏆 **Alpha Generator**: Portfolio created {a*100:.1f}% excess return above benchmark — strong stock selection at work.")
    elif a > 0:
        insights.append(f"➡️ **Slight Outperformance**: Marginal alpha of {a*100:.1f}% — maintaining a slight edge over the market.")
    else:
        insights.append(f"📊 **Benchmark Lagging**: Alpha of {a*100:.1f}% — an index fund would have outperformed. Reassess stock selection.")

    # Diversification insight
    if div_score > 70:
        insights.append(f"🌐 **Well Diversified**: Diversification score of {div_score:.0f}/100 — portfolio risk is well spread.")
    elif div_score > 50:
        insights.append(f"📌 **Moderate Diversification**: Score of {div_score:.0f}/100 — consider expanding across more sectors.")
    else:
        insights.append(f"⚠️ **Concentrated Portfolio**: Diversification score of {div_score:.0f}/100 — a few positions dominate returns and risk.")

    # Beta insight
    if b > 1.2:
        insights.append(f"⚡ **High Market Sensitivity**: Beta of {b:.2f} means portfolio moves {b:.1f}x the market — amplified gains AND losses.")
    elif b < 0.8:
        insights.append(f"🛡️ **Defensive Profile**: Beta of {b:.2f} — portfolio is relatively insulated from market swings.")
    else:
        insights.append(f"⚖️ **Market-Neutral Beta**: Beta of {b:.2f} tracks the market closely.")

    return insights


# ── Diversification Suggestions ───────────────────────────────────────────────

def diversification_suggestions(weights: Dict[str, float],
                                  sector_map: Dict[str, str]) -> List[str]:
    """Generate actionable diversification improvement suggestions."""
    suggestions = []
    sector_df = sector_concentration(weights, sector_map)
    sectors_present = set(sector_df.index)

    all_sectors = {"IT", "Banking", "NBFC", "FMCG", "Pharma", "Energy",
                   "Auto", "Metals", "Telecom", "Capital Goods", "Insurance", "Utilities"}
    missing = all_sectors - sectors_present

    # Missing sectors
    if missing:
        suggestions.append(f"📌 **Missing Sectors**: Consider adding exposure to {', '.join(list(missing)[:4])}.")

    # Over-concentrated sectors
    for sector, row in sector_df.iterrows():
        if row["Weight %"] > 35:
            suggestions.append(f"⚠️ **Trim {sector}**: At {row['Weight %']:.1f}%, this sector dominates your portfolio. Target < 30%.")

    # Too few holdings
    if len(weights) < 8:
        suggestions.append(f"📊 **Add Holdings**: With only {len(weights)} stocks, unsystematic risk is high. Aim for 12–20 stocks.")

    # Single-stock risk
    total = sum(weights.values())
    for stock, w in weights.items():
        pct = w / total * 100
        if pct > 20:
            suggestions.append(f"🔴 **Reduce {stock}**: At {pct:.1f}%, this is a single-stock bet. Cap individual positions at 15–20%.")

    if not suggestions:
        suggestions.append("✅ Diversification looks healthy. Maintain current allocation structure.")

    return suggestions


# ── Decision Analyzer ─────────────────────────────────────────────────────────

def decision_analyzer(portfolio_metrics: Dict,
                       benchmark_metrics: Dict) -> List[Dict]:
    """
    Strategic decision analysis comparing portfolio vs benchmark.
    Returns a list of trade-off analyses.
    """
    analyses = []

    # Return vs Risk trade-off
    if portfolio_metrics.get("sharpe", 0) > benchmark_metrics.get("sharpe", 0):
        analyses.append({
            "decision": "Hold current allocation",
            "reasoning": "Risk-adjusted returns exceed benchmark.",
            "confidence": "HIGH",
            "trade_off": "Accept higher absolute volatility for superior Sharpe."
        })
    else:
        analyses.append({
            "decision": "Rebalance toward quality",
            "reasoning": "Benchmark offers better risk-adjusted returns.",
            "confidence": "MEDIUM",
            "trade_off": "Reduce concentrated bets in favor of broader market exposure."
        })

    # Growth vs Safety
    vol = portfolio_metrics.get("volatility", 0.20)
    if vol > 0.30:
        analyses.append({
            "decision": "Reduce volatility",
            "reasoning": f"Portfolio volatility ({vol*100:.1f}%) is high.",
            "confidence": "HIGH",
            "trade_off": "Adding defensive positions may reduce upside but improves sleep quality."
        })

    return analyses


# ── Opportunity Scanner ────────────────────────────────────────────────────────

def opportunity_scanner(holdings: Dict[str, float],
                          nifty50_stocks: List[str]) -> List[str]:
    """
    Identify stocks in NIFTY 50 not present in portfolio.
    High-level opportunity discovery.
    """
    current = {s.replace(".NS", "") for s in holdings.keys()}
    nifty = {s.replace(".NS", "") for s in nifty50_stocks}
    missing = nifty - current

    opportunities = []
    # Suggest based on sectors already underweight
    suggestions = list(missing)[:8]
    if suggestions:
        opportunities.append(f"🔍 NIFTY 50 stocks not in your portfolio: {', '.join(suggestions)}")
        opportunities.append("Consider analyzing these for potential addition to improve diversification.")

    return opportunities


# ── Assumption Stress Tester ──────────────────────────────────────────────────

def assumption_stress_tester(ann_return_assumption: float,
                               volatility_assumption: float,
                               investment: float,
                               years: int = 10) -> pd.DataFrame:
    """
    Test portfolio projections under varying return/volatility assumptions.
    """
    return_scenarios = [
        ann_return_assumption * 0.5,
        ann_return_assumption * 0.75,
        ann_return_assumption,
        ann_return_assumption * 1.25,
        ann_return_assumption * 1.5,
    ]
    labels = ["Pessimistic (50%)", "Conservative (75%)", "Base Case",
              "Optimistic (125%)", "Bull Case (150%)"]

    rows = []
    for label, r in zip(labels, return_scenarios):
        value = investment * ((1 + r) ** years)
        rows.append({
            "Scenario": label,
            "Annual Return": f"{r*100:.1f}%",
            f"Value after {years}y (₹)": round(value, 0),
            "Multiple": round(value / investment, 2),
        })

    return pd.DataFrame(rows)
