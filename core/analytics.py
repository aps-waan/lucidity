"""
Lucidity - Core Analytics Engine
Computes all risk metrics, portfolio statistics, and quantitative models
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

TRADING_DAYS = 252
RISK_FREE_RATE = 0.065  # 6.5% — approx Indian 10Y G-Sec yield


# ── Return & Volatility ────────────────────────────────────────────────────────

def annualized_return(returns: pd.Series) -> float:
    """Compute CAGR from daily returns series."""
    total = (1 + returns).prod()
    n_years = len(returns) / TRADING_DAYS
    if n_years <= 0:
        return 0.0
    return float(total ** (1 / n_years) - 1)


def annualized_volatility(returns: pd.Series) -> float:
    """Annualized standard deviation of returns."""
    return float(returns.std() * np.sqrt(TRADING_DAYS))


def sharpe_ratio(returns: pd.Series, rf: float = RISK_FREE_RATE) -> float:
    """Sharpe ratio (annualized)."""
    excess = returns - rf / TRADING_DAYS
    if returns.std() == 0:
        return 0.0
    return float(excess.mean() / returns.std() * np.sqrt(TRADING_DAYS))


def sortino_ratio(returns: pd.Series, rf: float = RISK_FREE_RATE) -> float:
    """Sortino ratio — penalizes only downside volatility."""
    excess = returns - rf / TRADING_DAYS
    downside = returns[returns < 0]
    downside_std = downside.std() * np.sqrt(TRADING_DAYS)
    if downside_std == 0:
        return 0.0
    return float(excess.mean() * TRADING_DAYS / downside_std)


def calmar_ratio(returns: pd.Series) -> float:
    """Calmar ratio — annualized return / max drawdown."""
    ann_ret = annualized_return(returns)
    mdd = max_drawdown(returns)
    if mdd == 0:
        return 0.0
    return float(abs(ann_ret / mdd))


def max_drawdown(returns: pd.Series) -> float:
    """Maximum drawdown from peak."""
    cum = (1 + returns).cumprod()
    rolling_max = cum.cummax()
    drawdown = (cum - rolling_max) / rolling_max
    return float(drawdown.min())


def drawdown_series(returns: pd.Series) -> pd.Series:
    """Full drawdown time series."""
    cum = (1 + returns).cumprod()
    rolling_max = cum.cummax()
    return (cum - rolling_max) / rolling_max


def value_at_risk(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical VaR at given confidence level."""
    return float(np.percentile(returns, (1 - confidence) * 100))


def conditional_var(returns: pd.Series, confidence: float = 0.95) -> float:
    """CVaR / Expected Shortfall."""
    var = value_at_risk(returns, confidence)
    return float(returns[returns <= var].mean())


def beta(portfolio_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    """Portfolio beta relative to benchmark."""
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
    if len(aligned) < 5:
        return 1.0
    cov = np.cov(aligned.iloc[:, 0], aligned.iloc[:, 1])
    bench_var = np.var(aligned.iloc[:, 1])
    if bench_var == 0:
        return 1.0
    return float(cov[0, 1] / bench_var)


def alpha(portfolio_returns: pd.Series, benchmark_returns: pd.Series,
          rf: float = RISK_FREE_RATE) -> float:
    """Jensen's Alpha (annualized)."""
    b = beta(portfolio_returns, benchmark_returns)
    port_ret = annualized_return(portfolio_returns)
    bench_ret = annualized_return(benchmark_returns)
    return float(port_ret - (rf + b * (bench_ret - rf)))


def information_ratio(portfolio_returns: pd.Series,
                      benchmark_returns: pd.Series) -> float:
    """Information Ratio = active return / tracking error."""
    active = portfolio_returns - benchmark_returns
    te = active.std() * np.sqrt(TRADING_DAYS)
    if te == 0:
        return 0.0
    return float(active.mean() * TRADING_DAYS / te)


def tracking_error(portfolio_returns: pd.Series,
                   benchmark_returns: pd.Series) -> float:
    """Annualized tracking error."""
    active = (portfolio_returns - benchmark_returns).dropna()
    return float(active.std() * np.sqrt(TRADING_DAYS))


def rolling_volatility(returns: pd.Series, window: int = 30) -> pd.Series:
    """Rolling annualized volatility."""
    return returns.rolling(window).std() * np.sqrt(TRADING_DAYS)


def rolling_sharpe(returns: pd.Series, window: int = 60,
                   rf: float = RISK_FREE_RATE) -> pd.Series:
    """Rolling Sharpe ratio."""
    roll_mean = returns.rolling(window).mean()
    roll_std = returns.rolling(window).std()
    return (roll_mean - rf / TRADING_DAYS) / roll_std * np.sqrt(TRADING_DAYS)


# ── Risk Contribution ──────────────────────────────────────────────────────────

def risk_contribution(weights: np.ndarray, cov_matrix: pd.DataFrame) -> np.ndarray:
    """
    Compute marginal risk contribution of each asset.
    Returns percentage contribution to total portfolio volatility.
    """
    w = np.array(weights)
    cov = cov_matrix.values
    port_var = w @ cov @ w
    port_vol = np.sqrt(port_var)
    if port_vol == 0:
        return np.zeros(len(w))
    marginal = cov @ w
    rc = w * marginal / port_vol
    return rc / rc.sum()


def marginal_risk_contribution(weights: np.ndarray,
                                cov_matrix: pd.DataFrame) -> np.ndarray:
    """Marginal contribution to portfolio volatility."""
    w = np.array(weights)
    cov = cov_matrix.values
    port_var = w @ cov @ w
    port_vol = np.sqrt(port_var) if port_var > 0 else 1.0
    return (cov @ w) / port_vol


# ── Correlation & Covariance ───────────────────────────────────────────────────

def correlation_matrix(returns: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation matrix of returns."""
    return returns.corr()


def covariance_matrix(returns: pd.DataFrame) -> pd.DataFrame:
    """Annualized covariance matrix."""
    return returns.cov() * TRADING_DAYS


# ── Portfolio Health Score ─────────────────────────────────────────────────────

def portfolio_health_score(returns: pd.Series, benchmark_returns: pd.Series,
                            weights: Dict[str, float]) -> Dict:
    """
    Compute a 0–100 health score with component breakdown.
    Components: Diversification, Return Quality, Risk Management,
                Benchmark Alignment, Consistency
    """
    scores = {}

    # 1. Diversification (HHI-based) — max concentration penalty
    w = np.array(list(weights.values()))
    w = w / w.sum()
    hhi = np.sum(w ** 2)
    scores["diversification"] = max(0, min(100, int((1 - hhi) * 100 * 1.2)))

    # 2. Return Quality (Sharpe-based)
    sr = sharpe_ratio(returns)
    scores["return_quality"] = max(0, min(100, int((sr / 2.0) * 100)))

    # 3. Risk Management (drawdown-based)
    mdd = abs(max_drawdown(returns))
    scores["risk_management"] = max(0, min(100, int((1 - mdd / 0.5) * 100)))

    # 4. Benchmark Alignment (alpha-based)
    a = alpha(returns, benchmark_returns)
    scores["benchmark_alignment"] = max(0, min(100, int(50 + a * 500)))

    # 5. Consistency (rolling positive months)
    monthly = returns.resample("ME").sum()
    pos_months = (monthly > 0).sum() / max(len(monthly), 1)
    scores["consistency"] = max(0, min(100, int(pos_months * 100)))

    overall = int(np.mean(list(scores.values())))
    scores["overall"] = overall
    scores["grade"] = _score_to_grade(overall)
    return scores


def _score_to_grade(score: int) -> str:
    if score >= 85:
        return "A+"
    elif score >= 75:
        return "A"
    elif score >= 65:
        return "B+"
    elif score >= 55:
        return "B"
    elif score >= 45:
        return "C"
    else:
        return "D"


def portfolio_risk_grade(volatility: float, max_dd: float,
                          beta_val: float) -> str:
    """Simple risk classification."""
    risk_score = (volatility / 0.30) * 40 + (abs(max_dd) / 0.50) * 40 + (beta_val / 1.5) * 20
    if risk_score < 30:
        return "🟢 Low Risk"
    elif risk_score < 55:
        return "🟡 Moderate Risk"
    elif risk_score < 75:
        return "🟠 High Risk"
    else:
        return "🔴 Very High Risk"


# ── Efficient Frontier ─────────────────────────────────────────────────────────

def efficient_frontier(returns: pd.DataFrame, n_portfolios: int = 500,
                        rf: float = RISK_FREE_RATE) -> pd.DataFrame:
    """
    Generate efficient frontier via random portfolio simulation.
    Returns DataFrame with columns: return, volatility, sharpe, weights_*
    """
    n_assets = len(returns.columns)
    cov = returns.cov() * TRADING_DAYS
    mean_returns = returns.mean() * TRADING_DAYS

    results = []
    for _ in range(n_portfolios):
        w = np.random.dirichlet(np.ones(n_assets))
        ret = float(np.dot(w, mean_returns))
        vol = float(np.sqrt(w @ cov.values @ w))
        sr = (ret - rf) / vol if vol > 0 else 0
        row = {"return": ret, "volatility": vol, "sharpe": sr}
        for i, col in enumerate(returns.columns):
            row[f"w_{col}"] = w[i]
        results.append(row)

    return pd.DataFrame(results)


def min_variance_portfolio(returns: pd.DataFrame) -> Dict:
    """Find minimum variance portfolio weights."""
    n = len(returns.columns)
    cov = returns.cov() * TRADING_DAYS

    def portfolio_vol(w):
        return float(np.sqrt(w @ cov.values @ w))

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
    bounds = [(0.01, 0.40)] * n
    w0 = np.ones(n) / n

    res = minimize(portfolio_vol, w0, method="SLSQP",
                   bounds=bounds, constraints=constraints)
    if res.success:
        return dict(zip(returns.columns, res.x))
    return dict(zip(returns.columns, np.ones(n) / n))


def max_sharpe_portfolio(returns: pd.DataFrame,
                          rf: float = RISK_FREE_RATE) -> Dict:
    """Find maximum Sharpe ratio portfolio weights."""
    n = len(returns.columns)
    cov = returns.cov() * TRADING_DAYS
    mean_ret = returns.mean() * TRADING_DAYS

    def neg_sharpe(w):
        ret = float(np.dot(w, mean_ret))
        vol = float(np.sqrt(w @ cov.values @ w))
        return -(ret - rf) / vol if vol > 0 else 0

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
    bounds = [(0.01, 0.40)] * n
    w0 = np.ones(n) / n

    res = minimize(neg_sharpe, w0, method="SLSQP",
                   bounds=bounds, constraints=constraints)
    if res.success:
        return dict(zip(returns.columns, res.x))
    return dict(zip(returns.columns, np.ones(n) / n))


# ── Monte Carlo Simulation ─────────────────────────────────────────────────────

def monte_carlo_simulation(returns: pd.Series, initial_value: float,
                             n_simulations: int = 1000,
                             n_days: int = 252) -> pd.DataFrame:
    """
    GBM-based Monte Carlo simulation.
    Returns DataFrame of shape (n_days, n_simulations).
    """
    mu = returns.mean()
    sigma = returns.std()
    dt = 1

    daily_returns = np.random.normal(
        loc=mu * dt,
        scale=sigma * np.sqrt(dt),
        size=(n_days, n_simulations)
    )

    price_paths = np.zeros_like(daily_returns)
    price_paths[0] = initial_value
    for t in range(1, n_days):
        price_paths[t] = price_paths[t - 1] * (1 + daily_returns[t])

    return pd.DataFrame(price_paths)


def monte_carlo_summary(sim_df: pd.DataFrame) -> Dict:
    """Summarize Monte Carlo outcomes."""
    final = sim_df.iloc[-1]
    return {
        "median": float(final.median()),
        "mean": float(final.mean()),
        "p10": float(final.quantile(0.10)),
        "p25": float(final.quantile(0.25)),
        "p75": float(final.quantile(0.75)),
        "p90": float(final.quantile(0.90)),
        "prob_loss": float((final < sim_df.iloc[0].mean()).mean()),
        "prob_double": float((final > sim_df.iloc[0].mean() * 2).mean()),
        "best": float(final.max()),
        "worst": float(final.min()),
    }


# ── Factor Exposure ────────────────────────────────────────────────────────────

def factor_exposure(returns: pd.Series, factor_returns: pd.DataFrame) -> pd.DataFrame:
    """
    OLS regression of portfolio returns on factor returns.
    Returns factor betas with t-stats and p-values.
    """
    aligned = pd.concat([returns, factor_returns], axis=1).dropna()
    if len(aligned) < 30:
        return pd.DataFrame()

    y = aligned.iloc[:, 0]
    X = aligned.iloc[:, 1:]
    X = pd.concat([pd.Series(1, index=X.index, name="Alpha"), X], axis=1)

    try:
        import statsmodels.api as sm
        model = sm.OLS(y, X).fit()
        result = pd.DataFrame({
            "beta": model.params[1:],
            "t_stat": model.tvalues[1:],
            "p_value": model.pvalues[1:],
        })
        return result
    except ImportError:
        # Fallback: manual OLS
        X_np = X.values
        y_np = y.values
        betas = np.linalg.lstsq(X_np, y_np, rcond=None)[0]
        return pd.DataFrame({"beta": betas[1:]},
                            index=factor_returns.columns)


# ── Stress Testing ─────────────────────────────────────────────────────────────

STRESS_SCENARIOS = {
    "2008 Financial Crisis": -0.52,
    "COVID-19 Crash (Feb-Mar 2020)": -0.38,
    "Dot-com Bust (2000-2002)": -0.45,
    "NIFTY Flash Crash (2015)": -0.22,
    "Demonetization (2016)": -0.18,
    "IL&FS Crisis (2018)": -0.25,
    "Russia-Ukraine Shock (2022)": -0.15,
    "Rate Hike Shock (+200bps)": -0.20,
    "Currency Crisis (INR -15%)": -0.12,
    "Moderate Correction (-20%)": -0.20,
}


def stress_test(portfolio_value: float, beta_val: float,
                scenarios: Dict = STRESS_SCENARIOS) -> pd.DataFrame:
    """
    Apply historical/hypothetical stress scenarios to portfolio.
    Uses beta to scale market shocks.
    """
    rows = []
    for name, market_shock in scenarios.items():
        portfolio_impact = market_shock * beta_val
        loss_inr = portfolio_value * portfolio_impact
        rows.append({
            "Scenario": name,
            "Market Shock": f"{market_shock*100:.1f}%",
            "Portfolio Impact": f"{portfolio_impact*100:.1f}%",
            "Est. Loss (₹)": loss_inr,
            "Remaining Value (₹)": portfolio_value + loss_inr,
        })
    return pd.DataFrame(rows)


# ── Sector Concentration ───────────────────────────────────────────────────────

def sector_concentration(holdings: Dict[str, float],
                          sector_map: Dict[str, str]) -> pd.DataFrame:
    """Aggregate portfolio weights by sector."""
    total = sum(holdings.values())
    sector_weights = {}
    for stock, weight in holdings.items():
        sector = sector_map.get(stock + ".NS",
                 sector_map.get(stock, "Other"))
        sector_weights[sector] = sector_weights.get(sector, 0) + (weight / total)

    df = pd.DataFrame.from_dict(sector_weights, orient="index",
                                 columns=["Weight"])
    df.index.name = "Sector"
    df = df.sort_values("Weight", ascending=False)
    df["Weight %"] = (df["Weight"] * 100).round(2)
    return df


def concentration_alerts(holdings: Dict[str, float],
                          sector_map: Dict[str, str]) -> List[str]:
    """Generate overexposure alerts."""
    alerts = []
    total = sum(holdings.values())
    for stock, weight in holdings.items():
        pct = weight / total * 100
        if pct > 25:
            alerts.append(f"🔴 HIGH: {stock} represents {pct:.1f}% — dangerously concentrated")
        elif pct > 15:
            alerts.append(f"🟠 WARN: {stock} at {pct:.1f}% — consider trimming")

    sector_df = sector_concentration(holdings, sector_map)
    for sector, row in sector_df.iterrows():
        pct = row["Weight %"]
        if pct > 40:
            alerts.append(f"🔴 SECTOR: {sector} at {pct:.1f}% — extreme concentration")
        elif pct > 25:
            alerts.append(f"🟠 SECTOR: {sector} at {pct:.1f}% — review exposure")

    return alerts


def diversification_score(holdings: Dict[str, float],
                            sector_map: Dict[str, str]) -> float:
    """
    Composite diversification score 0–100.
    Combines stock count, HHI, and sector spread.
    """
    n = len(holdings)
    w = np.array(list(holdings.values())) / sum(holdings.values())
    hhi = float(np.sum(w ** 2))

    # Number of sectors
    sectors = set()
    for stock in holdings:
        s = sector_map.get(stock + ".NS", sector_map.get(stock, "Other"))
        sectors.add(s)
    n_sectors = len(sectors)

    stock_score = min(100, n * 8)
    hhi_score = (1 - hhi) * 100
    sector_score = min(100, n_sectors * 12)

    return float(0.35 * stock_score + 0.40 * hhi_score + 0.25 * sector_score)


# ── Rebalancing ────────────────────────────────────────────────────────────────

def rebalancing_suggestions(current_weights: Dict[str, float],
                              target_weights: Dict[str, float],
                              portfolio_value: float,
                              threshold: float = 0.03) -> pd.DataFrame:
    """
    Generate rebalancing trades when drift > threshold.
    """
    total_cur = sum(current_weights.values())
    total_tgt = sum(target_weights.values())
    rows = []
    for stock in set(list(current_weights.keys()) + list(target_weights.keys())):
        cur_w = current_weights.get(stock, 0) / total_cur
        tgt_w = target_weights.get(stock, 0) / total_tgt
        drift = cur_w - tgt_w
        if abs(drift) >= threshold:
            action = "SELL" if drift > 0 else "BUY"
            amount = abs(drift) * portfolio_value
            rows.append({
                "Stock": stock,
                "Current %": round(cur_w * 100, 2),
                "Target %": round(tgt_w * 100, 2),
                "Drift": round(drift * 100, 2),
                "Action": action,
                "Amount (₹)": round(amount, 0),
            })
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values("Amount (₹)", ascending=False)


def portfolio_drift(initial_weights: Dict[str, float],
                    current_prices: pd.Series,
                    initial_prices: pd.Series) -> Dict[str, float]:
    """Track drift of portfolio weights from initial allocation."""
    drift = {}
    for stock, init_w in initial_weights.items():
        if stock in current_prices.index and stock in initial_prices.index:
            price_ratio = current_prices[stock] / initial_prices[stock]
            drift[stock] = float(init_w * price_ratio)
    total = sum(drift.values())
    return {k: v / total for k, v in drift.items()} if total > 0 else drift
