"""Plotly chart builders (K-line, index, pie) — light theme."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# Modern color palette
PIE_COLORS = [
    '#6366F1', '#00C805', '#F59E0B', '#EC4899', '#06B6D4',
    '#8B5CF6', '#EF4444', '#14B8A6', '#F97316', '#84CC16',
]


def _hex_rgba(hex_color: str, alpha: float = 0.10) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# ── K-line (candlestick) chart ───────────────────────────────────

def kline_chart(df: pd.DataFrame, symbol: str, *,
                show_volume: bool = True,
                show_bollinger: bool = False) -> go.Figure | None:
    if df.empty:
        return None

    rows = 2 if show_volume else 1
    heights = [0.7, 0.3] if show_volume else [1.0]

    fig = make_subplots(
        rows=rows, cols=1, shared_xaxes=True,
        vertical_spacing=0.03, row_heights=heights,
    )

    # Candlestick — Chinese convention: red = up, green = down
    fig.add_trace(
        go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"], name="K线",
            increasing_line_color="#EF4444",
            decreasing_line_color="#00C805",
            increasing_fillcolor="#EF4444",
            decreasing_fillcolor="#00C805",
        ),
        row=1, col=1,
    )

    # Bollinger Bands
    if show_bollinger and len(df) >= 20:
        ma = df["Close"].rolling(20).mean()
        std = df["Close"].rolling(20).std()
        upper, lower = ma + 2 * std, ma - 2 * std

        fig.add_trace(go.Scatter(
            x=df.index, y=ma, name="MA20",
            line=dict(color="#F59E0B", width=1.2),
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=upper, name="上轨",
            line=dict(color="#6366F1", width=1, dash="dash"),
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=lower, name="下轨",
            line=dict(color="#6366F1", width=1, dash="dash"),
            fill="tonexty", fillcolor="rgba(99,102,241,0.06)",
        ), row=1, col=1)

    # Volume
    if show_volume and "Volume" in df.columns:
        colors = [
            "#EF4444" if c >= o else "#00C805"
            for c, o in zip(df["Close"], df["Open"])
        ]
        fig.add_trace(
            go.Bar(x=df.index, y=df["Volume"], name="成交量",
                   marker_color=colors, opacity=0.5),
            row=2, col=1,
        )

    fig.update_layout(
        title=dict(text=f"{symbol} K线图",
                   font=dict(size=15, color="#374151")),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=520 if show_volume else 380,
        xaxis_rangeslider_visible=False,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1,
                    font=dict(color="#6B7280", size=11)),
        margin=dict(l=60, r=30, t=60, b=40),
    )
    fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])],
                     gridcolor='#F0F2F5', showgrid=True,
                     linecolor='#E8ECF0', zeroline=False)
    fig.update_yaxes(gridcolor='#F0F2F5', showgrid=True,
                     linecolor='#E8ECF0', zeroline=False)
    return fig


# ── Index line chart ─────────────────────────────────────────────

def index_chart(df: pd.DataFrame, name: str,
                color: str = "#6366F1") -> go.Figure | None:
    if df.empty or len(df) < 2:
        return None

    pct = (df["Close"].iloc[-1] - df["Close"].iloc[0]) / df["Close"].iloc[0] * 100
    sign = "+" if pct >= 0 else ""

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Close"], mode="lines", name=name,
        line=dict(color=color, width=2.2),
        fill="tozeroy", fillcolor=_hex_rgba(color, 0.08),
    ))

    fig.update_layout(
        title=dict(text=f"{name}  ({sign}{pct:.1f}%)",
                   font=dict(size=13, color="#374151")),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=280,
        margin=dict(l=50, r=30, t=45, b=30),
        showlegend=False,
    )
    fig.update_xaxes(gridcolor='#F0F2F5', showgrid=True,
                     linecolor='#E8ECF0', zeroline=False)
    fig.update_yaxes(gridcolor='#F0F2F5', showgrid=True,
                     linecolor='#E8ECF0', zeroline=False)
    return fig


# ── Portfolio pie chart ──────────────────────────────────────────

def portfolio_pie(data: list[dict]) -> go.Figure | None:
    if not data:
        return None

    labels = [d["symbol"] for d in data]
    values = [abs(d["market_value"]) for d in data]
    n = len(labels)
    colors = (PIE_COLORS * ((n // len(PIE_COLORS)) + 1))[:n]

    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.52,
        textinfo="label+percent",
        textfont=dict(size=11, color="#374151"),
        marker=dict(
            colors=colors,
            line=dict(color="#FFFFFF", width=2.5),
        ),
        hovertemplate="<b>%{label}</b><br>%{value:,.0f}<br>%{percent}<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text="持仓分布",
                   font=dict(size=14, color="#6B7280")),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=360,
        margin=dict(l=20, r=20, t=50, b=20),
        legend=dict(
            font=dict(color="#6B7280", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig
