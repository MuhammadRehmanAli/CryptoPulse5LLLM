import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def create_pro_candlestick_chart(df: pd.DataFrame, coin: str = "BTC") -> go.Figure:
    """Pro-grade Candlestick with Bollinger Bands, EMA 20, EMA 50, and Volume."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="No chart data available", template="plotly_dark")
        return fig
    
    # Technical Indicators
    df["EMA_20"] = df["close"].ewm(span=20, adjust=False).mean()
    df["EMA_50"] = df["close"].ewm(span=50, adjust=False).mean()
    
    # Bollinger Bands (20, 2)
    rolling_mean = df["close"].rolling(window=20).mean()
    rolling_std = df["close"].rolling(window=20).std()
    df["BB_Upper"] = rolling_mean + (rolling_std * 2)
    df["BB_Lower"] = rolling_mean - (rolling_std * 2)

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.75, 0.25],
        subplot_titles=(f"<b>{coin}/USDT Technical Terminal</b> (Candles + Bollinger Bands + EMAs)", "<b>Volume</b>")
    )

    # Bollinger Bands
    fig.add_trace(
        go.Scatter(x=df["open_time"], y=df["BB_Upper"], line=dict(color="rgba(255,255,255,0.15)", width=1), name="BB Upper", showlegend=False),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df["open_time"], y=df["BB_Lower"], line=dict(color="rgba(255,255,255,0.15)", width=1), fill="tonexty", fillcolor="rgba(56, 139, 253, 0.05)", name="Bollinger Range"),
        row=1, col=1
    )

    # Candlestick
    fig.add_trace(
        go.Candlestick(
            x=df["open_time"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="Price",
            increasing=dict(line=dict(color="#00F5A0"), fillcolor="#00F5A0"),
            decreasing=dict(line=dict(color="#FF4365"), fillcolor="#FF4365")
        ),
        row=1, col=1
    )

    # EMAs
    fig.add_trace(
        go.Scatter(x=df["open_time"], y=df["EMA_20"], line=dict(color="#00D2FF", width=1.8), name="EMA 20"),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df["open_time"], y=df["EMA_50"], line=dict(color="#FFA600", width=1.8), name="EMA 50"),
        row=1, col=1
    )

    # Volume Bars
    vol_colors = ["#00F5A0" if c >= o else "#FF4365" for c, o in zip(df["close"], df["open"])]
    fig.add_trace(
        go.Bar(x=df["open_time"], y=df["volume"], marker_color=vol_colors, name="Volume", showlegend=False),
        row=2, col=1
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        margin=dict(l=20, r=20, t=35, b=20),
        xaxis_rangeslider_visible=False,
        height=540,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, bgcolor="rgba(0,0,0,0)")
    )
    fig.update_yaxes(gridcolor="#21262d")
    fig.update_xaxes(gridcolor="#21262d")
    return fig

def create_exchange_radar_chart(prices: dict, coin: str = "BTC") -> go.Figure:
    """Clear bar chart spotlighting exact price differences across Binance, Coinbase, and Kraken."""
    if not prices or len(prices) == 0:
        return go.Figure()

    exchanges = list(prices.keys())
    vals = list(prices.values())
    min_val = min(vals)
    max_val = max(vals)

    # Color coded: green for lowest (best buy), red for highest (best sell)
    colors = []
    text_labels = []
    for ex, val in zip(exchanges, vals):
        diff = val - min_val
        if val == min_val:
            colors.append("#00F5A0") # Best price to buy
            text_labels.append(f"<b>${val:,.2f}</b><br><span style='color:#00F5A0'>LOWEST (Best Buy)</span>")
        elif val == max_val:
            colors.append("#FF4365") # Highest price to sell
            text_labels.append(f"<b>${val:,.2f}</b><br><span style='color:#FF4365'>HIGHEST (+${diff:,.2f})</span>")
        else:
            colors.append("#388bfd")
            text_labels.append(f"<b>${val:,.2f}</b><br>(+${diff:,.2f})")

    fig = go.Figure(
        go.Bar(
            x=exchanges,
            y=vals,
            text=text_labels,
            textposition="inside",
            insidetextanchor="middle",
            marker=dict(color=colors, line=dict(color="#30363d", width=1.5)),
            width=0.55
        )
    )

    # Tight zoomed Y-axis so $50-$100 differences are immediately eye-catching
    y_min = min_val * 0.9985
    y_max = max_val * 1.0015

    fig.update_layout(
        title=f"<b>Cross-Exchange Live Price Discrepancy ({coin})</b>",
        template="plotly_dark",
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        yaxis=dict(range=[y_min, y_max], title="USD Price", gridcolor="#21262d"),
        xaxis=dict(gridcolor="#21262d"),
        height=320,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig

def create_sentiment_meter(score: int, classification: str) -> go.Figure:
    """Modern neon gauge meter for Fear & Greed sentiment."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": f"<b>Market Sentiment: {classification}</b>", "font": {"size": 15, "color": "#f0f6fc"}},
            number={"font": {"size": 42, "color": "#00F5A0" if score > 50 else "#FF4365"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#8b949e"},
                "bar": {"color": "#f0f6fc", "thickness": 0.25},
                "steps": [
                    {"range": [0, 25], "color": "#FF4365"},   # Extreme Fear
                    {"range": [25, 45], "color": "#FF8C42"},  # Fear
                    {"range": [45, 55], "color": "#E3D87E"},  # Neutral
                    {"range": [55, 75], "color": "#7BDCB5"},  # Greed
                    {"range": [75, 100], "color": "#00F5A0"}  # Extreme Greed
                ],
                "threshold": {"line": {"color": "#ffffff", "width": 4}, "thickness": 0.75, "value": score}
            }
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d1117",
        height=260,
        margin=dict(l=20, r=20, t=30, b=20)
    )
    return fig
