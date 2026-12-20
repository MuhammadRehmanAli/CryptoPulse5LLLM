import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# Vibrant Institutional Terminal Palette
BG_MAIN = "#090c12"
BG_PANEL = "#10141f"
GRID_COLOR = "#1c2233"
BORDER_COLOR = "#283147"
TEXT_MUTED = "#7a869a"
TEXT_REGULAR = "#e2e8f0"
BULL_COLOR = "#00e676"      # Vibrant Emerald
BEAR_COLOR = "#ff3d57"      # Vibrant Coral Red
CYAN_COLOR = "#00b0ff"      # Electric Cyan
AMBER_COLOR = "#ffb300"     # Gold / Amber
PURPLE_COLOR = "#b388ff"    # Soft Violet for RSI


def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window=period).mean()
    loss = (-delta.clip(upper=0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, pd.NA)
    return 100 - (100 / (1 + rs))


def render_terminal_chart(df: pd.DataFrame, coin: str = "BTC", show_bb: bool = True, show_ema: bool = True) -> go.Figure:
    """
    3-Panel Institutional Chart:
    1. OHLC Candlesticks + Optional Bollinger Bands & EMA 20/50
    2. Volume Histogram
    3. RSI (14) Momentum Oscillator with 70/30 zones
    """
    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor=BG_PANEL,
            plot_bgcolor=BG_PANEL,
            annotations=[dict(text="MARKET DATA FEED OFFLINE", showarrow=False, font=dict(color=TEXT_MUTED, size=13))]
        )
        return fig

    df = df.copy()
    df["ema_20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["ema_50"] = df["close"].ewm(span=50, adjust=False).mean()
    df["rsi_14"] = compute_rsi(df["close"], 14)

    rolling_mean = df["close"].rolling(window=20).mean()
    rolling_std = df["close"].rolling(window=20).std()
    df["bb_upper"] = rolling_mean + (rolling_std * 2)
    df["bb_lower"] = rolling_mean - (rolling_std * 2)

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.025,
        row_heights=[0.62, 0.18, 0.20]
    )

    # Bollinger Bands
    if show_bb:
        fig.add_trace(
            go.Scatter(
                x=df["open_time"], y=df["bb_upper"],
                line=dict(color="rgba(0, 176, 255, 0.25)", width=1, dash="dot"),
                name="BB Upper", showlegend=False
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df["open_time"], y=df["bb_lower"],
                line=dict(color="rgba(0, 176, 255, 0.25)", width=1, dash="dot"),
                fill="tonexty", fillcolor="rgba(0, 176, 255, 0.06)",
                name="Bollinger (20,2)"
            ),
            row=1, col=1
        )

    # Candlesticks
    fig.add_trace(
        go.Candlestick(
            x=df["open_time"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name=f"{coin} OHLC",
            increasing_line_color=BULL_COLOR,
            increasing_fillcolor=BULL_COLOR,
            decreasing_line_color=BEAR_COLOR,
            decreasing_fillcolor=BEAR_COLOR,
            line_width=1.2
        ),
        row=1, col=1
    )

    # EMAs
    if show_ema:
        fig.add_trace(
            go.Scatter(x=df["open_time"], y=df["ema_20"], name="EMA 20", line=dict(color=CYAN_COLOR, width=1.5)),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=df["open_time"], y=df["ema_50"], name="EMA 50", line=dict(color=AMBER_COLOR, width=1.5)),
            row=1, col=1
        )

    # Volume
    vol_colors = [BULL_COLOR if c >= o else BEAR_COLOR for c, o in zip(df["close"], df["open"])]
    fig.add_trace(
        go.Bar(x=df["open_time"], y=df["volume"], marker_color=vol_colors, opacity=0.85, name="Volume", showlegend=False),
        row=2, col=1
    )

    # RSI (14)
    fig.add_trace(
        go.Scatter(x=df["open_time"], y=df["rsi_14"], name="RSI (14)", line=dict(color=PURPLE_COLOR, width=1.6)),
        row=3, col=1
    )
    fig.add_hline(y=70, line_dash="dash", line_color="rgba(255, 61, 87, 0.5)", line_width=1, row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="rgba(0, 230, 118, 0.5)", line_width=1, row=3, col=1)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_PANEL,
        plot_bgcolor=BG_PANEL,
        margin=dict(l=45, r=12, t=12, b=12),
        xaxis_rangeslider_visible=False,
        height=560,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
            font=dict(size=11, family="JetBrains Mono, Consolas, monospace", color=TEXT_REGULAR),
            bgcolor="rgba(16, 20, 31, 0.75)"
        ),
        hovermode="x unified"
    )

    fig.update_xaxes(
        gridcolor=GRID_COLOR, zeroline=False, showline=True, linecolor=BORDER_COLOR,
        tickfont=dict(family="JetBrains Mono, Consolas, monospace", size=10, color=TEXT_MUTED)
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR, zeroline=False, showline=True, linecolor=BORDER_COLOR, side="right",
        tickfont=dict(family="JetBrains Mono, Consolas, monospace", size=10, color=TEXT_MUTED)
    )
    fig.update_yaxes(title_text="RSI", range=[10, 90], row=3, col=1, title_font=dict(size=10, color=PURPLE_COLOR))
    return fig


def render_cross_exchange_spread_chart(prices: dict) -> go.Figure:
    """Horizontal micro-spread divergence bar chart showing exact variance across venues."""
    if not prices:
        return go.Figure()

    venues = list(prices.keys())
    values = list(prices.values())
    min_v = min(values)
    max_v = max(values)

    colors = []
    text_labels = []
    for v in values:
        if v == min_v:
            colors.append(BULL_COLOR)
            text_labels.append(f"${v:,.2f} [BASE MIN]")
        elif v == max_v:
            colors.append(BEAR_COLOR)
            text_labels.append(f"${v:,.2f} (+${v - min_v:,.2f})")
        else:
            colors.append(CYAN_COLOR)
            text_labels.append(f"${v:,.2f} (+${v - min_v:,.2f})")

    fig = go.Figure(
        go.Bar(
            y=venues,
            x=values,
            orientation="h",
            marker=dict(color=colors, line=dict(color=BORDER_COLOR, width=1)),
            text=text_labels,
            textposition="inside",
            insidetextanchor="end",
            textfont=dict(family="JetBrains Mono, monospace", size=11, color="#090c12")
        )
    )

    y_pad = (max_v - min_v) if max_v != min_v else min_v * 0.001
    x_min = min_v - (y_pad * 0.85)
    x_max = max_v + (y_pad * 0.45)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_PANEL,
        plot_bgcolor=BG_PANEL,
        margin=dict(l=75, r=15, t=16, b=16),
        height=190,
        xaxis=dict(
            range=[x_min, x_max],
            showgrid=True,
            gridcolor=GRID_COLOR,
            tickfont=dict(family="JetBrains Mono, monospace", size=10, color=TEXT_MUTED)
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(family="JetBrains Mono, monospace", size=11, color=TEXT_REGULAR)
        )
    )
    return fig


def render_consensus_chart(ai_responses: list) -> go.Figure:
    """Visualizes the 5-LLM Verdict Distribution (Bullish / Bearish / Neutral)."""
    counts = {"BULLISH": 0, "BEARISH": 0, "NEUTRAL": 0}
    for r in ai_responses:
        if not r.get("success"):
            continue
        txt = r.get("analysis", "").upper()
        if "BULLISH" in txt:
            counts["BULLISH"] += 1
        elif "BEARISH" in txt:
            counts["BEARISH"] += 1
        else:
            counts["NEUTRAL"] += 1

    labels = [k for k, v in counts.items() if v > 0]
    values = [v for v in counts.values() if v > 0]
    color_map = {"BULLISH": BULL_COLOR, "BEARISH": BEAR_COLOR, "NEUTRAL": AMBER_COLOR}
    colors = [color_map[k] for k in labels]

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.58,
            marker=dict(colors=colors, line=dict(color=BG_PANEL, width=2)),
            textinfo="label+value",
            textfont=dict(family="JetBrains Mono, monospace", size=11, color="#ffffff")
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_PANEL,
        plot_bgcolor=BG_PANEL,
        margin=dict(l=10, r=10, t=10, b=10),
        height=210,
        showlegend=False
    )
    return fig
