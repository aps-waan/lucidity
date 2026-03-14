"""
Lucidity - KPI Explainer Library
Every metric explained: what it is, how it's calculated,
what your value means, and what to look for in the chart.
"""

from typing import Dict

# ─────────────────────────────────────────────────────────────────────────────
# Each entry:
#   "what"   — plain English definition
#   "how"    — formula / calculation method
#   "good"   — what a good value looks like
#   "bad"    — what a bad value looks like
#   "chart"  — what to look for in the associated chart
#   "action" — what to do if the metric is poor
# ─────────────────────────────────────────────────────────────────────────────

KPI_EXPLANATIONS: Dict[str, Dict] = {

    # ── Returns ──────────────────────────────────────────────────────────────
    "Return (Ann.)": {
        "what": "Annualized return (CAGR) — how much your portfolio grew per year on average, compounded.",
        "how": "Total Return = (End Value / Start Value). CAGR = Total Return^(1/years) − 1. Scaled to 252 trading days.",
        "good": "Above 12–15% for Indian equities. Beating the NIFTY 50 benchmark is the real test.",
        "bad": "Below the risk-free rate (~6.5%) means you're taking equity risk for less than a fixed deposit would give you.",
        "chart": "The purple line on the Cumulative Returns chart is your portfolio. If it climbs steeper than the teal benchmark line, you're outperforming. Flat stretches = dead money periods.",
        "action": "If return is low, review your weakest positions in the Risk Contribution tab. Replace laggards with quality compounders.",
    },

    "Annualized Return": {
        "what": "Annualized return (CAGR) — how much your portfolio grew per year on average, compounded.",
        "how": "Total Return = (End Value / Start Value). CAGR = Total Return^(1/years) − 1. Scaled to 252 trading days.",
        "good": "Above 12–15% for Indian equities. Beating the NIFTY 50 benchmark is the real test.",
        "bad": "Below the risk-free rate (~6.5%) means you're taking equity risk for less than a fixed deposit would give you.",
        "chart": "The purple line on the Cumulative Returns chart is your portfolio. If it climbs steeper than the teal benchmark line, you're outperforming. Flat stretches = dead money periods.",
        "action": "If return is low, review your weakest positions in the Risk Contribution tab. Replace laggards with quality compounders.",
    },

    # ── Volatility ────────────────────────────────────────────────────────────
    "Volatility": {
        "what": "Annualized standard deviation of daily returns — measures how wildly your portfolio swings up and down.",
        "how": "Daily Std Dev × √252. A portfolio with 1% daily swings has ~16% annualized volatility.",
        "good": "15–20% for a diversified Indian equity portfolio. Large-cap heavy = lower. Small-cap heavy = higher.",
        "bad": "Above 35% means your portfolio is extremely volatile — losses of 25–40% in a bad year become probable.",
        "chart": "The Rolling Volatility chart shows how risk has changed over time. Spikes = periods of panic or bad news. A chart that trends upward means your portfolio is becoming riskier over time.",
        "action": "Reduce small-cap and sector-specific bets. Add large-cap defensive names (FMCG, Pharma, IT majors).",
    },

    "Ann. Volatility": {
        "what": "Annualized standard deviation of daily returns — measures how wildly your portfolio swings up and down.",
        "how": "Daily Std Dev × √252. A portfolio with 1% daily swings has ~16% annualized volatility.",
        "good": "15–20% for a diversified Indian equity portfolio. Large-cap heavy = lower. Small-cap heavy = higher.",
        "bad": "Above 35% means your portfolio is extremely volatile — losses of 25–40% in a bad year become probable.",
        "chart": "The Rolling Volatility chart shows how risk has changed over time. Spikes = periods of panic or bad news. A chart that trends upward means your portfolio is becoming riskier over time.",
        "action": "Reduce small-cap and sector-specific bets. Add large-cap defensive names (FMCG, Pharma, IT majors).",
    },

    "Annualized Volatility": {
        "what": "Annualized standard deviation of daily returns — measures how wildly your portfolio swings up and down.",
        "how": "Daily Std Dev × √252.",
        "good": "15–20% for a diversified Indian equity portfolio.",
        "bad": "Above 35% means extreme volatility — large drawdowns become likely.",
        "chart": "Spikes in the Rolling Volatility chart mark high-stress periods. The dashed line shows your full-period average — anything persistently above it is a warning.",
        "action": "Add low-beta defensives. Reduce concentrated sector bets.",
    },

    # ── Sharpe Ratio ──────────────────────────────────────────────────────────
    "Sharpe Ratio": {
        "what": "Return earned per unit of risk taken. The single most important measure of portfolio efficiency.",
        "how": "(Portfolio Return − Risk-Free Rate) ÷ Portfolio Volatility. Risk-free rate used: ~6.5% (Indian 10Y G-Sec).",
        "good": "> 1.0 is good. > 1.5 is excellent. > 2.0 is exceptional and rare.",
        "bad": "< 0.5 means you're barely compensated for the risk. < 0 means you'd have been better off in a fixed deposit.",
        "chart": "The Rolling Sharpe chart shows how risk efficiency has changed over time. When it dips below 0 (the red dashed line), your portfolio is in a loss phase. Sustained values above 1.0 (green line) indicate a quality portfolio.",
        "action": "Improve Sharpe by either increasing returns (better stock selection) or reducing volatility (better diversification).",
    },

    # ── Sortino Ratio ─────────────────────────────────────────────────────────
    "Sortino Ratio": {
        "what": "Like Sharpe, but only penalises downside volatility — upward swings are not counted as risk.",
        "how": "(Portfolio Return − Risk-Free Rate) ÷ Downside Deviation. Only negative daily returns count in the denominator.",
        "good": "> 1.0 is good. A Sortino much higher than Sharpe means your losses are rare and small.",
        "bad": "< 0.5 means significant downside risk. If Sortino << Sharpe, your losses are clustered and sharp.",
        "chart": "No dedicated chart — compare this to your Sharpe ratio. A big gap (Sortino >> Sharpe) means your volatility is mostly upside. A small gap means losses hurt as much as gains help.",
        "action": "Add stop-loss discipline or hedging. Reduce positions with asymmetric downside risk.",
    },

    # ── Calmar Ratio ──────────────────────────────────────────────────────────
    "Calmar Ratio": {
        "what": "Annual return divided by maximum drawdown — measures how well you're rewarded for the worst loss you took.",
        "how": "Annualized Return ÷ |Max Drawdown|. Higher = better recovery relative to worst loss.",
        "good": "> 1.0 means your annual return exceeds your worst drawdown. > 2.0 is excellent.",
        "bad": "< 0.5 means you suffered a large drawdown but recovered slowly. You're not being paid enough for that pain.",
        "chart": "Look at the Drawdown chart — the deepest trough is your max drawdown. Compare its depth to your return on the Cumulative Returns chart. Deep trough + modest return = poor Calmar.",
        "action": "Use trailing stop-losses to limit drawdown depth. A deeper drawdown requires exponentially more gain to recover (−50% needs +100% to break even).",
    },

    # ── Max Drawdown ──────────────────────────────────────────────────────────
    "Max Drawdown": {
        "what": "The largest peak-to-trough decline your portfolio experienced — the worst loss you would have suffered if you bought at the top and held through the bottom.",
        "how": "Max Drawdown = (Trough Value − Peak Value) ÷ Peak Value. Calculated on the cumulative return series.",
        "good": "< 20% for a conservative portfolio. < 35% is acceptable for aggressive equity.",
        "bad": "> 50% is devastating — you need a 100% return just to break even. Most investors panic and sell near the bottom.",
        "chart": "The Drawdown (Underwater) chart shows every period your portfolio was below its previous peak. The deepest point is your Max Drawdown. Long flat stretches underwater = slow recovery phases.",
        "action": "If drawdown is high, add defensive positions. Consider a rebalancing rule that increases cash during extended drawdown periods.",
    },

    # ── Beta ──────────────────────────────────────────────────────────────────
    "Beta": {
        "what": "How much your portfolio moves when the market moves. Beta = 1.0 means you move exactly with the market.",
        "how": "Covariance(Portfolio, Benchmark) ÷ Variance(Benchmark). Calculated using daily returns over your selected period.",
        "good": "0.8–1.1 for market-neutral exposure. < 0.8 is defensive. Good if you want downside protection.",
        "bad": "> 1.4 means a 10% market fall becomes a 14% portfolio fall. High beta amplifies both gains AND losses.",
        "chart": "The Rolling Beta chart shows how your market sensitivity has changed over time. If beta is rising, your portfolio is becoming more market-dependent. A flat line near 1.0 means stable, market-like behaviour.",
        "action": "To reduce beta, replace high-beta cyclicals (metals, real estate, auto) with low-beta defensives (FMCG, pharma, utilities).",
    },

    # ── Alpha ─────────────────────────────────────────────────────────────────
    "Alpha": {
        "what": "The return your portfolio generated ABOVE what was expected given its market risk (beta). True skill-based return.",
        "how": "Jensen's Alpha = Portfolio Return − [Risk-Free Rate + Beta × (Benchmark Return − Risk-Free Rate)]. Annualized.",
        "good": "> 3% means your stock selection is genuinely adding value beyond market exposure.",
        "bad": "Negative alpha means an index fund would have outperformed you even after accounting for your risk level.",
        "chart": "On the Cumulative Returns chart, the gap between your portfolio line and the benchmark line — after adjusting for beta — represents alpha visually. If your line is higher despite similar volatility, that's alpha at work.",
        "action": "Negative alpha: consider indexing 70% of your portfolio and actively managing only 30%. Most active strategies underperform index funds after costs.",
    },

    # ── VaR ───────────────────────────────────────────────────────────────────
    "VaR (95%)": {
        "what": "Value at Risk — the maximum daily loss you'd expect on 95% of trading days. On 5% of days, losses will exceed this.",
        "how": "Historical VaR: the 5th percentile of all daily returns in your data period. No assumptions about distribution.",
        "good": "< −1.5% daily VaR is typical for a diversified equity portfolio.",
        "bad": "> −3% means on 1 in 20 days, you lose more than 3% — roughly ₹30,000 per ₹10L invested.",
        "chart": "On the Returns Distribution chart, VaR is the left-tail cutoff point. Everything to the left of that point represents your worst 5% of days. A fat left tail = more extreme loss days than a normal distribution would predict.",
        "action": "If VaR is high, your portfolio has fat-tail risk. Review positions that tend to crash suddenly — small-caps, leveraged plays, illiquid stocks.",
    },

    # ── CVaR ──────────────────────────────────────────────────────────────────
    "CVaR (95%)": {
        "what": "Conditional VaR (Expected Shortfall) — the AVERAGE loss on the worst 5% of days. More honest than VaR about tail risk.",
        "how": "Average of all daily returns below the VaR threshold. CVaR is always worse (more negative) than VaR.",
        "good": "CVaR should be 1.2–1.5× your VaR. A large gap (CVaR >> VaR) means extreme losses are common on bad days.",
        "bad": "If CVaR is 3× your VaR, your worst days are catastrophic outliers, not just bad days.",
        "chart": "In the Returns Distribution chart, CVaR is the average of the entire shaded left tail. If that tail is fat and long, CVaR will be much worse than the normal distribution line suggests.",
        "action": "High CVaR suggests concentration in assets with crash risk. Diversify across sectors and market caps.",
    },

    # ── Information Ratio ─────────────────────────────────────────────────────
    "Information Ratio": {
        "what": "How much active return (above benchmark) you generate per unit of active risk taken. Measures consistency of outperformance.",
        "how": "(Portfolio Return − Benchmark Return) ÷ Tracking Error. Higher = more consistent alpha generation.",
        "good": "> 0.5 is good. > 1.0 is exceptional — very few active managers sustain this.",
        "bad": "< 0 means active decisions are hurting you more than helping.",
        "chart": "In the Monthly Returns chart, look for how often the portfolio bars exceed the benchmark bars. Consistent monthly outperformance (more purple bars above teal) = high information ratio.",
        "action": "Improve IR by eliminating your worst active bets. A concentrated portfolio of high-conviction picks often beats a diluted 30-stock portfolio.",
    },

    # ── Tracking Error ────────────────────────────────────────────────────────
    "Tracking Error": {
        "what": "How much your portfolio's returns deviate from the benchmark on a day-to-day basis. Measures how 'index-like' you are.",
        "how": "Annualized standard deviation of (Portfolio Daily Return − Benchmark Daily Return).",
        "good": "2–5% for a semi-active strategy. < 2% means you're essentially an expensive index fund.",
        "bad": "> 15% means your portfolio behaves very differently from the market — high active risk. Could be good or bad depending on alpha.",
        "chart": "Look at the Cumulative Returns chart. Wide divergences between the two lines (portfolio vs benchmark) indicate high tracking error. If the lines stay close together, tracking error is low.",
        "action": "If tracking error is high with positive alpha, that's skill. If tracking error is high with negative alpha, you're taking unnecessary active risk for no reward.",
    },

    # ── Health Score ──────────────────────────────────────────────────────────
    "Portfolio Health Score": {
        "what": "Lucidity's composite score (0–100) combining 5 dimensions of portfolio quality into a single grade.",
        "how": "Weighted average of: Diversification (35%), Return Quality/Sharpe (25%), Risk Management/Drawdown (20%), Benchmark Alignment/Alpha (10%), Consistency/Win Rate (10%).",
        "good": "80+ = A grade, excellent. 65–79 = B, solid. 50–64 = C, needs work. < 50 = D, requires immediate attention.",
        "bad": "Low scores in Diversification or Risk Management are most dangerous — they represent structural portfolio problems, not just bad luck.",
        "chart": "The gauge needle shows your score. The coloured arc zones show: red (0–40) = danger, orange (40–65) = caution, green (65–100) = healthy. The bar breakdown below shows which dimension is dragging your score down.",
        "action": "Focus on whichever component has the lowest score. Each component has dedicated analytics pages in Lucidity.",
    },

    # ── Diversification Score ─────────────────────────────────────────────────
    "Diversification Score": {
        "what": "How well-spread your portfolio is across stocks and sectors. Combines stock count, HHI concentration index, and sector spread.",
        "how": "35% × Stock Score + 40% × (1−HHI)×100 + 25% × Sector Score. HHI = sum of squared weights — lower is better.",
        "good": "> 65 means well-diversified. > 80 means institutional-quality diversification.",
        "bad": "< 40 means a few positions dominate. One bad stock can derail the entire portfolio.",
        "chart": "The Sector Exposure bar chart shows where your weight is concentrated. Bars touching or exceeding the orange 25% warning line = over-concentration. The more even the bars, the higher the diversification score.",
        "action": "Add holdings in missing sectors. Trim positions above 15% of portfolio. Aim for 12–20 stocks across 5+ sectors.",
    },

    # ── HHI ──────────────────────────────────────────────────────────────────
    "HHI Index": {
        "what": "Herfindahl-Hirschman Index — a concentration measure. Used by economists to measure market monopoly; applied here to measure portfolio concentration.",
        "how": "Sum of squared portfolio weights. A perfectly equal 10-stock portfolio has HHI = 0.10. One stock = HHI = 1.0.",
        "good": "< 0.15 is well diversified. < 0.10 is very diversified.",
        "bad": "> 0.25 means the portfolio is concentrated — a few stocks dominate returns and risk.",
        "chart": "The Sector Exposure chart and Allocation donut both visualise HHI visually. A donut with one huge slice = high HHI. Even slices = low HHI.",
        "action": "To reduce HHI, trim your largest positions and redistribute weight to smaller holdings.",
    },

    # ── Stress Test ───────────────────────────────────────────────────────────
    "Stress Test": {
        "what": "Simulates how your portfolio would perform under historical or hypothetical market crashes, scaled by your portfolio's beta.",
        "how": "Portfolio Impact = Market Shock × Portfolio Beta. E.g., a −40% market crash with beta=1.2 → −48% portfolio impact.",
        "good": "A well-structured portfolio loses < 30% even in severe scenarios. Defensive allocation reduces stress losses significantly.",
        "bad": "If any scenario shows > 50% loss, your portfolio has existential risk — a crash could take years to recover from.",
        "chart": "Each horizontal bar shows one scenario. Red bars = severe (> 25% loss), orange = moderate, teal = manageable. The longer the red bar extends left, the more vulnerable you are to that type of crash.",
        "action": "If severe scenarios show extreme losses, consider adding hedges, reducing beta, or holding a cash buffer during uncertain markets.",
    },

    # ── Monte Carlo ───────────────────────────────────────────────────────────
    "Monte Carlo": {
        "what": "Runs 1000+ simulated future portfolio paths using your historical return and volatility as inputs. Shows the range of possible outcomes.",
        "how": "Geometric Brownian Motion: each day's return is drawn from a normal distribution with your portfolio's mean and standard deviation. 1000 paths simulated forward.",
        "good": "Median outcome above initial investment, with p10 (worst 10%) still showing manageable losses.",
        "bad": "If p10 shows > 30% loss, there's a 1-in-10 chance of a severe outcome in the projection period.",
        "chart": "The fan chart shows all simulations. The dark purple band = most likely range (25th–75th percentile). The light band = full 10th–90th percentile range. The bright line = median path. The wider the fan, the more uncertain the outcome.",
        "action": "Use Monte Carlo to set realistic expectations. If the median outcome doesn't meet your financial goal, you need higher return (different allocation) or lower goal.",
    },

    # ── Risk Contribution ─────────────────────────────────────────────────────
    "Risk Contribution": {
        "what": "What percentage of the portfolio's total volatility each stock is responsible for. Weight ≠ risk contribution — a volatile stock punches above its weight.",
        "how": "Marginal Risk Contribution = (Covariance with Portfolio) ÷ Portfolio Volatility. Scaled so all contributions sum to 100%.",
        "good": "Risk contribution close to portfolio weight means balanced risk. No single stock driving > 20% of total risk.",
        "bad": "A stock with 10% weight but 30% risk contribution is a hidden risk bomb — it's creating 3× the risk its size suggests.",
        "chart": "The horizontal bar chart shows each stock's risk contribution. Red bars = high risk contributors (> 20%). Orange = moderate (12–20%). Green = acceptable (< 12%). Compare bar length to the stock's actual portfolio weight — big gaps signal imbalance.",
        "action": "Trim stocks whose risk contribution far exceeds their weight. These are usually high-beta or poorly-correlated positions.",
    },

    # ── Correlation ───────────────────────────────────────────────────────────
    "Average Correlation": {
        "what": "The average pairwise correlation between all stocks in your portfolio. Measures how similarly your stocks move together.",
        "how": "Pearson correlation of daily returns for every stock pair, then averaged across the upper triangle of the correlation matrix.",
        "good": "< 0.5 means meaningful diversification benefit. Stocks move somewhat independently.",
        "bad": "> 0.8 means all your stocks move together — when one falls, they all fall. No diversification benefit.",
        "chart": "The correlation heatmap uses colour: deep purple = strong positive correlation (move together), deep red = negative correlation (move opposite), grey/dark = low correlation. A heatmap dominated by purple means your portfolio is not truly diversified.",
        "action": "Add stocks from different sectors or asset types to break high correlation clusters.",
    },

    # ── Efficient Frontier ────────────────────────────────────────────────────
    "Efficient Frontier": {
        "what": "The set of portfolios that offer the maximum return for each level of risk. Any portfolio not on the frontier is sub-optimal.",
        "how": "10,000 random portfolio weights simulated. Each point = one possible allocation. Colour = Sharpe ratio. Your portfolio is plotted as a star.",
        "good": "Your portfolio (star) should be close to the frontier curve, ideally near the Max Sharpe point (diamond).",
        "bad": "If your star is far below/right of the frontier, you're taking more risk than necessary for your return level.",
        "chart": "The Viridis colour scale shows Sharpe ratio — yellow/green dots = high Sharpe (efficient), purple/blue = low Sharpe. Your star position relative to the cloud shows how efficient your current allocation is. The diamond (Max Sharpe) is the theoretical best risk-return tradeoff.",
        "action": "Move your allocation toward the Max Sharpe weights shown in the table below the chart.",
    },

    # ── Sector ────────────────────────────────────────────────────────────────
    "Sectors": {
        "what": "Number of distinct NIFTY sectors represented in your portfolio. More sectors = less single-sector risk.",
        "how": "Each stock is mapped to its NIFTY sector (IT, Banking, FMCG, Pharma, Energy, etc.). Count of unique sectors.",
        "good": "5+ sectors provides meaningful diversification. 8+ sectors is excellent.",
        "bad": "< 3 sectors means a sector-specific crisis (like a banking crisis or IT selloff) can devastate the entire portfolio.",
        "chart": "The Sector Exposure bar chart shows the weight in each sector. The orange dashed line at 25% is the warning threshold. Sectors touching or exceeding this line are concentration risks.",
        "action": "Add at least one stock from each missing sector. Small allocations (3–5%) in new sectors can meaningfully reduce concentration risk.",
    },

    # ── SIP ───────────────────────────────────────────────────────────────────
    "SIP Projection": {
        "what": "Projects the future value of a Systematic Investment Plan (SIP) using compound interest, showing how regular investing builds wealth over time.",
        "how": "Future Value = P × [(1+r)^n − 1] / r × (1+r), where P = monthly amount, r = monthly rate, n = number of months.",
        "good": "A ₹10,000/month SIP at 12% for 20 years grows to ₹99.9L — nearly 10× the invested amount of ₹24L.",
        "bad": "At 7% for 10 years, ₹10,000/month grows to ₹17.4L vs ₹12L invested — modest wealth creation.",
        "chart": "The stacked bar chart shows grey (total invested) + purple (gains). Notice how the purple gain portion accelerates in later years — this is compounding in action. The ratio of purple to grey increases every year.",
        "action": "Increase SIP amount by 10% every year (step-up SIP) — it dramatically accelerates the compounding effect.",
    },

    # ── Stock Count ───────────────────────────────────────────────────────────
    "Stock Count": {
        "what": "Total number of individual stocks in your portfolio.",
        "how": "Simple count of unique holdings.",
        "good": "12–20 stocks gives diversification without over-dilution. Research shows most diversification benefit is captured at 15–20 stocks.",
        "bad": "< 5 stocks = extreme concentration risk. > 40 stocks = over-diversification (returns converge to index, impossible to track).",
        "chart": "The Allocation donut chart shows each stock's slice. Too many equal thin slices = over-diversified. A few huge slices = under-diversified.",
        "action": "If < 8 stocks, add positions gradually. If > 30 stocks, consider pruning the weakest performers.",
    },
}


def get_explanation(kpi_name: str) -> Dict:
    """Look up explanation for a KPI by name. Returns empty dict if not found."""
    # Try exact match first
    if kpi_name in KPI_EXPLANATIONS:
        return KPI_EXPLANATIONS[kpi_name]
    # Try case-insensitive
    for key, val in KPI_EXPLANATIONS.items():
        if key.lower() == kpi_name.lower():
            return val
    # Try partial match
    for key, val in KPI_EXPLANATIONS.items():
        if kpi_name.lower() in key.lower() or key.lower() in kpi_name.lower():
            return val
    return {}


def format_explanation_html(kpi_name: str, value: str, exp: Dict) -> str:
    """Format explanation as HTML for display in an expander."""
    return f"""
**{kpi_name}: {value}**

📖 **What it is:** {exp.get('what', '')}

🔢 **How it's calculated:** {exp.get('how', '')}

✅ **Good value looks like:** {exp.get('good', '')}

❌ **Bad value looks like:** {exp.get('bad', '')}

📊 **What to look for in the chart:** {exp.get('chart', '')}

💡 **What to do if it's poor:** {exp.get('action', '')}
"""
