import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# Financial Terminal Palette
BG_MAIN = "#0d1117"
BG_PANEL = "#131722"
GRID_COLOR = "#1e222d"
BORDER_COLOR = "#2a2e39"
TEXT_MUTED = "#787b86"
TEXT_REGULAR = "#d1d4dc"
BULL_COLOR = "#089981"
BEAR_COLOR = "#f23645"

def render_terminal_chart(df: pd.DataFrame, coin: str = "BTC") -> go.Figure:
    """
    Precision candlestick chart designed with institutional styling:
    Crisp axes, no rounded smoothing, true OHLC with EMA 20 / EMA 50, and volume bars.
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

    df["ema_20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["ema_50"] = df["close"].ewm(span=50, adjust=False).mean()

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.0,
        row_heights=[0.78, 0.22]
    )

    # 1. Candlestick
    fig.add_trace(
        go.Candlestick(
            x=df["open_time"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="OHLC",
            increasing_line_color=BULL_COLOR,
            increasing_fillcolor=BULL_COLOR,
            decreasing_line_color=BEAR_COLOR,
            decreasing_fillcolor=BEAR_COLOR,
            line_width=1.2
        ),
        row=1, col=1
    )

    # 2. Moving Averages
    fig.add_trace(
        go.Scatter(
            x=df["open_time"],
            y=df["ema_20"],
            name="EMA 20",
            line=dict(color="#2962ff", width=1.2),
            hoverinfo="skip"
        ),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(
            x=df["open_time"],
            y=df["ema_50"],
            name="EMA 50",
            line=dict(color="#ff9800", width=1.2),
            hoverinfo="skip"
        ),
        row=1, col=1
    )

    # 3. Volume
    vol_colors = [BULL_COLOR if c >= o else BEAR_COLOR for c, o in zip(df["close"], df["open"])]
    fig.add_trace(
        go.Bar(
            x=df["open_time"],
            y=df["volume"],
            marker_color=vol_colors,
            name="Volume",
            showlegend=False
        ),
        row=2, col=1
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_PANEL,
        plot_bgcolor=BG_PANEL,
        margin=dict(l=45, r=10, t=10, b=10),
        xaxis_rangeslider_visible=False,
        height=480,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=0.98,
            xanchor="left",
            x=0.01,
            font=dict(size=11, family="JetBrains Mono, SF Mono, Consolas, monospace", color=TEXT_MUTED),
            bgcolor="rgba(19, 23, 34, 0.7)"
        ),
        hovermode="x unified"
    )

    fig.update_xaxes(
        gridcolor=GRID_COLOR,
        zeroline=False,
        showline=True,
        linecolor=BORDER_COLOR,
        tickfont=dict(family="JetBrains Mono, SF Mono, Consolas, monospace", size=10, color=TEXT_MUTED)
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR,
        zeroline=False,
        showline=True,
        linecolor=BORDER_COLOR,
        side="right",
        tickfont=dict(family="JetBrains Mono, SF Mono, Consolas, monospace", size=10, color=TEXT_MUTED)
    )
    return fig

def render_cross_exchange_spread_chart(prices: dict) -> go.Figure:
    """
    Renders horizontal micro-spread divergence bar chart showing exact variance across venues.
    """
    if not prices or len(prices) == 0:
        return go.Figure()

    venues = list(prices.keys())
    values = list(prices.values())
    min_v = min(values)
    max_v = max(values)
    ref_val = min_v

    diffs = [round(v - ref_val, 2) for v in values]
    diff_pcts = [round(((v - ref_val) / ref_val) * 100, 3) for v in values]

    colors = []
    text_labels = []
    for v in values:
        if v == min_v:
            colors.append(BULL_COLOR)
            text_labels.append(f"${v:,.2f}  [BASE MIN]")
        elif v == max_v:
            colors.append(BEAR_COLOR)
            text_labels.append(f"${v:,.2f}  (+${v - min_v:,.2f})")
        else:
            colors.append("#2962ff")
            text_labels.append(f"${v:,.2f}  (+${v - min_v:,.2f})")

    fig = go.Figure(
        go.Bar(
            y=venues,
            x=values,
            orientation="h",
            marker=dict(color=colors, line=dict(color=BORDER_COLOR, width=1)),
            text=text_labels,
            textposition="inside",
            insidetextanchor="end",
            textfont=dict(family="JetBrains Mono, monospace", size=11, color="#ffffff")
        )
    )

    y_pad = (max_v - min_v) if max_v != min_v else min_v * 0.001
    x_min = min_v - (y_pad * 0.8)
    x_max = max_v + (y_pad * 0.4)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG_PANEL,
        plot_bgcolor=BG_PANEL,
        margin=dict(l=75, r=15, t=20, b=20),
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
