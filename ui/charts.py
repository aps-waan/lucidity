"""
Lucidity - Visualization Layer
All Plotly charts for portfolio analytics
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional

# ── Lucidity Color Palette ─────────────────────────────────────────────────────
COLORS = {
    "primary":   "#6C63FF",
    "secondary": "#3ECFCF",
    "accent":    "#FF6584",
    "success":   "#43E97B",
    "warning":   "#F7971E",
    "danger":    "#FF416C",
    "bg":        "#0F1117",
    "card":      "#1A1D2E",
    "text":      "#E2E8F0",
    "grid":      "#2D3748",
}

CHART_SEQUENCE = [
    "#6C63FF", "#3ECFCF", "#FF6584", "#43E97B", "#F7971E",
    "#FF416C", "#A78BFA", "#38BDF8", "#FB923C", "#34D399",
]


def _base(title="", height=None, xaxis_title="", yaxis_title="", **extra):
    """
    Returns a plain dict safe to splat into fig.update_layout().
    Does NOT call itself -- zero recursion risk.
    """
    d = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text"], family="Inter, sans-serif"),
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=COLORS["grid"]),
        xaxis=dict(gridcolor=COLORS["grid"], showgrid=True, zeroline=False,
                   title=xaxis_title),
        yaxis=dict(gridcolor=COLORS["grid"], showgrid=True, zeroline=False,
                   title=yaxis_title),
    )
    if title:
        d["title"] = title
    if height:
        d["height"] = height
    d.update(extra)
    return d


def pie_chart(labels, values, title):
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.55,
        marker=dict(colors=CHART_SEQUENCE[:len(labels)],
                    line=dict(color=COLORS["bg"], width=2)),
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>%{value:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=COLORS["text"])),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text"], family="Inter, sans-serif"),
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        showlegend=True,
    )
    return fig


def correlation_heatmap(corr_matrix):
    fig = go.Figure(go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns.tolist(),
        y=corr_matrix.index.tolist(),
        colorscale=[[0.0,"#FF416C"],[0.5,"#1A1D2E"],[1.0,"#6C63FF"]],
        zmid=0, zmin=-1, zmax=1,
        text=np.round(corr_matrix.values, 2),
        texttemplate="%{text}",
        hovertemplate="<b>%{x} vs %{y}</b><br>Correlation: %{z:.3f}<extra></extra>",
    ))
    fig.update_layout(**_base(title="Correlation Heatmap", height=450))
    fig.update_xaxes(side="bottom")
    return fig


def rolling_volatility_chart(rolling_vol, portfolio_vol_annual):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=rolling_vol.index, y=rolling_vol.values * 100,
        mode="lines", name="30-Day Rolling Vol",
        line=dict(color=COLORS["primary"], width=2),
        fill="tozeroy", fillcolor="rgba(108,99,255,0.10)",
    ))
    fig.add_hline(
        y=portfolio_vol_annual * 100, line_dash="dash",
        line_color=COLORS["accent"],
        annotation_text=f"Annual Vol: {portfolio_vol_annual*100:.1f}%",
        annotation_font_color=COLORS["accent"],
    )
    fig.update_layout(**_base(
        title="Rolling 30-Day Volatility (Annualized)",
        yaxis_title="Volatility (%)",
    ))
    return fig


def drawdown_chart(drawdown):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=drawdown.index, y=drawdown.values * 100,
        mode="lines", name="Drawdown",
        line=dict(color=COLORS["danger"], width=1.5),
        fill="tozeroy", fillcolor="rgba(255,65,108,0.15)",
    ))
    fig.update_layout(**_base(
        title="Drawdown (Underwater Chart)",
        yaxis_title="Drawdown (%)",
    ))
    return fig


def cumulative_returns_chart(portfolio_returns, benchmark_returns,
                              portfolio_label="Portfolio",
                              benchmark_label="NIFTY 50"):
    port_cum  = (1 + portfolio_returns).cumprod() - 1
    bench_cum = (1 + benchmark_returns).cumprod() - 1
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=port_cum.index, y=port_cum.values * 100,
        name=portfolio_label,
        line=dict(color=COLORS["primary"], width=2.5),
        hovertemplate="%{y:.2f}%<extra>" + portfolio_label + "</extra>",
    ))
    fig.add_trace(go.Scatter(
        x=bench_cum.index, y=bench_cum.values * 100,
        name=benchmark_label,
        line=dict(color=COLORS["secondary"], width=2, dash="dot"),
        hovertemplate="%{y:.2f}%<extra>" + benchmark_label + "</extra>",
    ))
    fig.add_hline(y=0, line_color=COLORS["grid"], line_width=1)
    fig.update_layout(**_base(
        title="Cumulative Returns vs Benchmark",
        yaxis_title="Return (%)",
    ))
    return fig


def efficient_frontier_chart(frontier_df, current_vol, current_ret,
                               max_sharpe_vol, max_sharpe_ret,
                               min_var_vol, min_var_ret):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=frontier_df["volatility"] * 100,
        y=frontier_df["return"] * 100,
        mode="markers",
        marker=dict(color=frontier_df["sharpe"], colorscale="Viridis",
                    size=4, opacity=0.7,
                    colorbar=dict(title="Sharpe", thickness=12)),
        name="Frontier Portfolios",
        hovertemplate="Vol: %{x:.1f}%<br>Ret: %{y:.1f}%<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=[current_vol*100], y=[current_ret*100],
        mode="markers+text",
        marker=dict(size=16, color=COLORS["accent"], symbol="star"),
        name="Your Portfolio", text=["Current"], textposition="top right",
        textfont=dict(color=COLORS["accent"]),
    ))
    fig.add_trace(go.Scatter(
        x=[max_sharpe_vol*100], y=[max_sharpe_ret*100],
        mode="markers+text",
        marker=dict(size=14, color=COLORS["success"], symbol="diamond"),
        name="Max Sharpe", text=["Max Sharpe"], textposition="top right",
        textfont=dict(color=COLORS["success"]),
    ))
    fig.add_trace(go.Scatter(
        x=[min_var_vol*100], y=[min_var_ret*100],
        mode="markers+text",
        marker=dict(size=14, color=COLORS["secondary"], symbol="circle"),
        name="Min Variance", text=["Min Variance"], textposition="top right",
        textfont=dict(color=COLORS["secondary"]),
    ))
    fig.update_layout(**_base(
        title="Efficient Frontier", height=500,
        xaxis_title="Annualized Volatility (%)",
        yaxis_title="Annualized Return (%)",
    ))
    return fig


def monte_carlo_chart(sim_df, initial_value):
    fig = go.Figure()
    x = list(range(len(sim_df)))
    for col in sim_df.columns[:50]:
        fig.add_trace(go.Scatter(
            x=x, y=sim_df[col], mode="lines",
            line=dict(color="rgba(108,99,255,0.08)", width=1),
            showlegend=False, hoverinfo="skip",
        ))
    p10    = sim_df.quantile(0.10, axis=1)
    p25    = sim_df.quantile(0.25, axis=1)
    p75    = sim_df.quantile(0.75, axis=1)
    p90    = sim_df.quantile(0.90, axis=1)
    median = sim_df.median(axis=1)
    fig.add_trace(go.Scatter(
        x=x+x[::-1], y=list(p90)+list(p10[::-1]),
        fill="toself", fillcolor="rgba(108,99,255,0.07)",
        line=dict(color="rgba(0,0,0,0)"), name="10-90th Percentile",
    ))
    fig.add_trace(go.Scatter(
        x=x+x[::-1], y=list(p75)+list(p25[::-1]),
        fill="toself", fillcolor="rgba(108,99,255,0.18)",
        line=dict(color="rgba(0,0,0,0)"), name="25-75th Percentile",
    ))
    fig.add_trace(go.Scatter(
        x=x, y=median, mode="lines", name="Median Path",
        line=dict(color=COLORS["primary"], width=2.5),
    ))
    fig.add_hline(y=initial_value, line_color=COLORS["grid"],
                  line_dash="dash", annotation_text="Initial Investment")
    fig.update_layout(**_base(
        title="Monte Carlo Simulation (1-Year Projection)", height=500,
        xaxis_title="Trading Days",
        yaxis_title="Portfolio Value (INR)",
    ))
    return fig


def risk_contribution_bar(stocks, contributions):
    colors = [
        COLORS["danger"]  if c > 0.20 else
        COLORS["warning"] if c > 0.12 else
        COLORS["success"]
        for c in contributions
    ]
    fig = go.Figure(go.Bar(
        x=[c*100 for c in contributions], y=stocks,
        orientation="h", marker=dict(color=colors),
        text=[f"{c*100:.1f}%" for c in contributions],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Risk Contribution: %{x:.1f}%<extra></extra>",
    ))
    fig.update_layout(**_base(
        title="Risk Contribution by Stock",
        height=max(350, len(stocks)*38),
        xaxis_title="Contribution to Portfolio Volatility (%)",
    ))
    return fig


def sector_bar_chart(sector_df):
    fig = go.Figure(go.Bar(
        x=sector_df["Weight %"].tolist(),
        y=sector_df.index.tolist(),
        orientation="h",
        marker=dict(color=CHART_SEQUENCE[:len(sector_df)],
                    line=dict(color=COLORS["bg"], width=1)),
        text=[f"{v:.1f}%" for v in sector_df["Weight %"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b>: %{x:.1f}%<extra></extra>",
    ))
    fig.add_vline(x=25, line_dash="dash", line_color=COLORS["warning"],
                  annotation_text="25% Warning",
                  annotation_font_color=COLORS["warning"])
    fig.update_layout(**_base(
        title="NIFTY Sector Exposure",
        height=max(350, len(sector_df)*42),
        xaxis_title="Portfolio Weight (%)",
    ))
    return fig


def health_score_gauge(score):
    color = (COLORS["success"] if score >= 75 else
             COLORS["warning"] if score >= 50 else
             COLORS["danger"])
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={"x":[0,1],"y":[0,1]},
        title={"text":"Portfolio Health Score",
               "font":{"size":18,"color":COLORS["text"]}},
        gauge={
            "axis":{"range":[0,100],"tickcolor":COLORS["text"]},
            "bar":{"color":color},
            "bgcolor":COLORS["card"],
            "bordercolor":COLORS["grid"],
            "steps":[
                {"range":[0,40],  "color":"rgba(255,65,108,0.2)"},
                {"range":[40,65], "color":"rgba(247,151,30,0.2)"},
                {"range":[65,100],"color":"rgba(67,233,123,0.2)"},
            ],
            "threshold":{"line":{"color":COLORS["accent"],"width":3},
                         "thickness":0.8,"value":score},
        },
        number={"font":{"color":color,"size":36}},
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text"]),
        height=280,
        margin=dict(l=30,r=30,t=50,b=30),
    )
    return fig


def stress_test_chart(stress_df, portfolio_value):
    losses_pct = [
        float(str(row["Portfolio Impact"]).replace("%",""))
        for _, row in stress_df.iterrows()
    ]
    labels = stress_df["Scenario"].tolist()
    colors = [
        COLORS["danger"]    if l < -25 else
        COLORS["warning"]   if l < -10 else
        COLORS["secondary"]
        for l in losses_pct
    ]
    fig = go.Figure(go.Bar(
        x=losses_pct, y=labels, orientation="h",
        marker=dict(color=colors),
        text=[f"{l:.1f}%" for l in losses_pct],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Portfolio Impact: %{x:.1f}%<extra></extra>",
    ))
    fig.add_vline(x=0, line_color=COLORS["text"], line_width=1)
    fig.update_layout(**_base(
        title="Stress Test - Portfolio Impact by Scenario",
        height=max(400, len(stress_df)*42),
        xaxis_title="Portfolio Impact (%)",
    ))
    return fig


def returns_distribution(returns):
    from scipy.stats import norm as _norm
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=returns*100, nbinsx=60, name="Daily Returns",
        marker=dict(color=COLORS["primary"], opacity=0.7),
        histnorm="probability density",
        hovertemplate="Return: %{x:.2f}%<extra></extra>",
    ))
    mu    = returns.mean() * 100
    sigma = returns.std()  * 100
    x_r   = np.linspace(mu - 4*sigma, mu + 4*sigma, 200)
    fig.add_trace(go.Scatter(
        x=x_r, y=_norm.pdf(x_r, mu, sigma),
        mode="lines", name="Normal Distribution",
        line=dict(color=COLORS["accent"], width=2, dash="dot"),
    ))
    fig.add_vline(x=0, line_color=COLORS["grid"], line_dash="dash")
    fig.update_layout(**_base(
        title="Daily Returns Distribution",
        xaxis_title="Daily Return (%)",
        yaxis_title="Probability Density",
    ))
    return fig


def rolling_beta_chart(portfolio_returns, benchmark_returns, window=60):
    aligned = pd.concat([portfolio_returns, benchmark_returns],
                        axis=1).dropna()
    aligned.columns = ["port", "bench"]
    betas, dates = [], []
    for i in range(window, len(aligned)):
        chunk     = aligned.iloc[i-window:i]
        cov       = np.cov(chunk["port"], chunk["bench"])
        bench_var = np.var(chunk["bench"])
        betas.append(cov[0,1] / bench_var if bench_var > 0 else 1.0)
        dates.append(aligned.index[i])
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=betas, mode="lines",
        name=f"{window}-Day Rolling Beta",
        line=dict(color=COLORS["secondary"], width=2),
        fill="tozeroy", fillcolor="rgba(62,207,207,0.08)",
    ))
    fig.add_hline(y=1.0, line_dash="dash", line_color=COLORS["grid"],
                  annotation_text="Beta = 1 (Market)")
    fig.update_layout(**_base(
        title=f"{window}-Day Rolling Beta vs Benchmark",
        yaxis_title="Beta",
    ))
    return fig
