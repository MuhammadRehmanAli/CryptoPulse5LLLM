import sys
import os

# Root path resolver
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import time
import pandas as pd
from datetime import datetime, timezone

from src.crypto_data import (
    get_asset_live_analytics,
    get_candlesticks,
    get_all_coins_matrix,
    SUPPORTED_ASSETS
)
from src.charts import (
    render_terminal_chart,
    render_cross_exchange_spread_chart,
    render_consensus_chart
)
from src.llm_engine import query_all_5_models, MODELS_REGISTRY

# 1. Page Configuration
st.set_page_config(
    page_title="CRYPTOPULSE // INSTITUTIONAL TERMINAL",
    page_icon="▪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Vibrant Institutional Terminal CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

    :root {
        --bg-main: #090c12;
        --bg-panel: #10141f;
        --bg-panel-elevated: #161c2b;
        --border-subtle: #1c2233;
        --border-strong: #283147;
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --bull: #00e676;
        --bull-dim: rgba(0, 230, 118, 0.12);
        --bear: #ff3d57;
        --bear-dim: rgba(255, 61, 87, 0.12);
        --cyan: #00b0ff;
        --amber: #ffb300;
        --purple: #b388ff;
        --font-mono: 'JetBrains Mono', 'SF Mono', Consolas, monospace;
        --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-main) !important;
        color: var(--text-primary) !important;
        font-family: var(--font-sans) !important;
        -webkit-font-smoothing: antialiased;
    }

    [data-testid="stSidebar"] {
        background-color: #0b0f18 !important;
        border-right: 1px solid var(--border-subtle) !important;
        padding-top: 1rem;
    }

    .mono {
        font-family: var(--font-mono) !important;
        font-feature-settings: "tnum" 1, "zero" 1;
    }

    /* Top Status Bar */
    .terminal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid var(--border-strong);
        border-top: 2px solid var(--cyan);
        background: var(--bg-panel);
        padding: 0.65rem 1rem;
        margin-bottom: 1rem;
        font-size: 0.8rem;
        color: var(--text-secondary);
        font-family: var(--font-mono);
    }
    .terminal-header .live-indicator {
        display: inline-block;
        width: 7px;
        height: 7px;
        background-color: var(--bull);
        margin-right: 8px;
    }

    /* Ingestion Table Panel */
    .market-table-container {
        border: 1px solid var(--border-strong);
        background: var(--bg-panel);
        margin-bottom: 1.1rem;
    }
    .market-table-header {
        background: #0d111a;
        border-bottom: 1px solid var(--border-subtle);
        padding: 0.55rem 0.9rem;
        font-size: 0.74rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--cyan);
        font-family: var(--font-mono);
        display: flex;
        justify-content: space-between;
    }

    table.terminal-grid {
        width: 100%;
        border-collapse: collapse;
        font-family: var(--font-mono);
        font-size: 0.84rem;
    }
    table.terminal-grid th {
        text-align: left;
        padding: 0.55rem 0.9rem;
        color: var(--text-muted);
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        border-bottom: 1px solid var(--border-subtle);
        background: #0b0e16;
    }
    table.terminal-grid td {
        padding: 0.65rem 0.9rem;
        border-bottom: 1px solid var(--border-subtle);
        color: var(--text-primary);
    }
    table.terminal-grid tr:hover td {
        background: rgba(0, 176, 255, 0.04);
    }

    .cell-num {
        text-align: right;
        font-variant-numeric: tabular-nums;
    }
    .bull-text { color: var(--bull) !important; }
    .bear-text { color: var(--bear) !important; }
    .cyan-text { color: var(--cyan) !important; }
    .amber-text { color: var(--amber) !important; }

    .tag-cheapest {
        background: var(--bull-dim);
        color: var(--bull);
        border: 1px solid rgba(0, 230, 118, 0.35);
        padding: 2px 7px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }
    .tag-highest {
        background: var(--bear-dim);
        color: var(--bear);
        border: 1px solid rgba(255, 61, 87, 0.35);
        padding: 2px 7px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }

    /* LLM Panel */
    .llm-panel {
        background: var(--bg-panel);
        border: 1px solid var(--border-strong);
        border-top: 2px solid var(--purple);
        padding: 0.9rem;
        min-height: 270px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .llm-panel-top {
        border-bottom: 1px solid var(--border-subtle);
        padding-bottom: 0.5rem;
        margin-bottom: 0.6rem;
    }
    .llm-name {
        font-family: var(--font-mono);
        font-size: 0.82rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    .llm-meta {
        font-family: var(--font-mono);
        font-size: 0.68rem;
        color: var(--amber);
        text-transform: uppercase;
        margin-top: 2px;
    }
    .llm-role {
        font-size: 0.72rem;
        color: var(--cyan);
        font-family: var(--font-mono);
        margin-top: 4px;
    }
    .llm-body {
        font-size: 0.79rem;
        line-height: 1.48;
        color: #cbd5e1;
        flex-grow: 1;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #0b0f18;
        border-bottom: 1px solid var(--border-strong);
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px;
        background-color: transparent;
        border-radius: 0px;
        color: var(--text-secondary);
        font-family: var(--font-mono);
        font-size: 0.78rem;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        border: none;
        border-bottom: 2px solid transparent;
        padding: 0 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 176, 255, 0.06) !important;
        color: var(--cyan) !important;
        border-bottom: 2px solid var(--cyan) !important;
        font-weight: 600;
    }

    div[data-testid="stVerticalBlock"] > div {
        gap: 0.5rem;
    }
    .stButton > button {
        border-radius: 0px !important;
        font-family: var(--font-mono) !important;
        font-size: 0.78rem !important;
        letter-spacing: 0.05em !important;
        border: 1px solid var(--cyan) !important;
        background-color: rgba(0, 176, 255, 0.1) !important;
        color: var(--cyan) !important;
        padding: 0.4rem 0.9rem !important;
    }
    .stButton > button:hover {
        background-color: var(--cyan) !important;
        color: #090c12 !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#00b0ff; letter-spacing:0.12em; text-transform:uppercase; margin-bottom:0.35rem;">
    [SYSTEM CORE]
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:1.1rem; font-weight:700; color:#f1f5f9; margin-bottom:1rem;">
    CRYPTOPULSE // 5LLM
</div>
""", unsafe_allow_html=True)

selected_symbol = st.sidebar.selectbox(
    "ACTIVE ASSET",
    options=list(SUPPORTED_ASSETS.keys()),
    format_func=lambda x: f"{x} - {SUPPORTED_ASSETS[x]['name']}",
    index=0
)

active_interval = st.sidebar.selectbox(
    "SAMPLING INTERVAL",
    options=["15m", "1h", "4h", "1d"],
    index=1
)

auto_stream = st.sidebar.checkbox("POLL_EVERY_30S", value=False)

st.sidebar.markdown("<hr style='border-color:#1c2233; margin:0.9rem 0;'>", unsafe_allow_html=True)

# Interactive Arbitrage Simulator in Sidebar
st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#ffb300; text-transform:uppercase; margin-bottom:0.4rem;">
    ARBITRAGE SIMULATOR
</div>
""", unsafe_allow_html=True)
trade_capital = st.sidebar.number_input("TRADE CAPITAL (USD)", min_value=100, max_value=1000000, value=10000, step=500)

st.sidebar.markdown("<hr style='border-color:#1c2233; margin:0.9rem 0;'>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#94a3b8; text-transform:uppercase; margin-bottom:0.5rem;">
    CONNECTED DATA STREAMS
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.74rem; color:#e2e8f0; line-height:1.7;">
    <span style="color:#00e676;">▪</span> BINANCE SPOT REST<br>
    <span style="color:#00b0ff;">▪</span> COINBASE ADVANCED REST<br>
    <span style="color:#b388ff;">▪</span> KRAKEN PUBLIC TICKER<br>
    <span style="color:#ffb300;">▪</span> ALTERNATIVE.ME SENTIMENT
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.68rem; color:#64748b; margin-top:0.4rem;">
    100% FREE / ZERO-AUTH PIPELINE
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("<hr style='border-color:#1c2233; margin:0.9rem 0;'>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#94a3b8; text-transform:uppercase; margin-bottom:0.5rem;">
    ACTIVE AI MODELS (PARALLEL)
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#94a3b8; line-height:1.6;">
    1. Qwen 3.8 27B [Groq]<br>
    2. Allam 2 7B [Groq]<br>
    3. Gemini 3.6 Flash [Google]<br>
    4. Gemini 3.5 Flash-Lite [Google]<br>
    5. Gemini 3.1 Flash-Lite [Google]
</div>
""", unsafe_allow_html=True)

# ----------------- LIVE DATA PIPELINE INGESTION -----------------
with st.spinner("PULLING SPOT ORDER BOOKS AND TICKER FEEDS..."):
    asset_data = get_asset_live_analytics(selected_symbol)
    candles_df = get_candlesticks(f"{selected_symbol}USDT", interval=active_interval, limit=75)

prices = asset_data.get("prices", {})
b_det = asset_data.get("binance_details", {})
c_det = asset_data.get("coinbase_details", {})
k_det = asset_data.get("kraken_details", {})
fng = asset_data.get("sentiment", {"score": 50, "classification": "Neutral"})

b_p = prices.get("Binance", 0.0)
c_p = prices.get("Coinbase", 0.0)
k_p = prices.get("Kraken", 0.0)
spread_abs = asset_data["spread_usd"]
spread_pct = asset_data["spread_percent"]
chg_24 = b_det.get("change_24h", 0.0)

min_price = min(prices.values()) if prices else 0.0
max_price = max(prices.values()) if prices else 0.0

# ----------------- STATUS STRIP -----------------
utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
st.markdown(f"""
<div class="terminal-header">
    <div>
        <span class="live-indicator"></span>
        FEED: <b class="bull-text">LIVE_CONCURRENT</b> &nbsp;|&nbsp;
        ACTIVE: <b class="cyan-text">{selected_symbol} / USD</b> ({asset_data['coin_name']}) &nbsp;|&nbsp;
        24H DELTA: <b class="{'bull-text' if chg_24 >= 0 else 'bear-text'}">{chg_24:+.2f}%</b> &nbsp;|&nbsp;
        TIME: <b>{utc_now}</b>
    </div>
    <div>
        SPREAD VARIANCE: <b class="mono {'bear-text' if spread_pct > 0.2 else 'bull-text'}">${spread_abs:,.2f} ({spread_pct:.3f}%)</b>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- MULTI-EXCHANGE DATA INGESTION TABLE -----------------
b_tag = '<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Binance" else ('<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Binance" else "—")
c_tag = '<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Coinbase" else ('<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Coinbase" else "—")
k_tag = '<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Kraken" else ('<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Kraken" else "—")

st.markdown(f"""
<div class="market-table-container">
    <div class="market-table-header">
        <span>VENUE INGESTION PROTOCOL // MULTI-EXCHANGE ARBITRAGE BENCHMARK</span>
        <span style="color:#00e676;">3 EXCHANGES SYNCHRONIZED</span>
    </div>
    <table class="terminal-grid">
        <thead>
            <tr>
                <th>Exchange Venue</th>
                <th>Endpoint Source</th>
                <th class="cell-num">Live Spot Price</th>
                <th class="cell-num">Bid / Ask / Low / High</th>
                <th class="cell-num">Reported Volume</th>
                <th class="cell-num">Spread vs Min</th>
                <th style="text-align:center;">Routing Status</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><b style="color:#ffb300;">BINANCE GLOBAL</b></td>
                <td style="color:var(--text-muted);">api.binance.com/v3/ticker</td>
                <td class="cell-num mono"><b>${b_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">${b_det.get('low_24h', 0.0):,.2f} / ${b_det.get('high_24h', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">${b_det.get('quote_volume', 0.0)/1e6:,.2f}M</td>
                <td class="cell-num mono {'bull-text' if b_p == min_price else 'bear-text'}">
                    {'+$' + f"{b_p - min_price:.2f}" if b_p > min_price else '$0.00 (BASE)'}
                </td>
                <td style="text-align:center;">{b_tag}</td>
            </tr>
            <tr>
                <td><b style="color:#00b0ff;">COINBASE ADVANCED</b></td>
                <td style="color:var(--text-muted);">api.exchange.coinbase.com</td>
                <td class="cell-num mono"><b>${c_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">BID ${c_det.get('bid', 0.0):,.2f} / ASK ${c_det.get('ask', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">{c_det.get('volume_24h', 0.0):,.1f} {selected_symbol}</td>
                <td class="cell-num mono {'bull-text' if c_p == min_price else 'bear-text'}">
                    {'+$' + f"{c_p - min_price:.2f}" if c_p > min_price else '$0.00 (BASE)'}
                </td>
                <td style="text-align:center;">{c_tag}</td>
            </tr>
            <tr>
                <td><b style="color:#b388ff;">KRAKEN INSTITUTIONAL</b></td>
                <td style="color:var(--text-muted);">api.kraken.com/0/public</td>
                <td class="cell-num mono"><b>${k_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">VWAP ${k_det.get('vwap_24h', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">{k_det.get('volume_24h', 0.0):,.1f} {selected_symbol}</td>
                <td class="cell-num mono {'bull-text' if k_p == min_price else 'bear-text'}">
                    {'+$' + f"{k_p - min_price:.2f}" if k_p > min_price else '$0.00 (BASE)'}
                </td>
                <td style="text-align:center;">{k_tag}</td>
            </tr>
        </tbody>
    </table>
</div>
""", unsafe_allow_html=True)

# ----------------- TABS WORKSPACE -----------------
tab_exec, tab_ai, tab_matrix = st.tabs([
    "01 // TECHNICAL CHART & CROSS-SPREAD",
    "02 // 5-LLM PARALLEL CONSENSUS MATRIX",
    "03 // MULTI-ASSET CROSS-EXCHANGE ARBITRAGE"
])

# ----- TAB 1: CHARTS -----
with tab_exec:
    col_chart, col_side_analytics = st.columns([3, 1.2])

    with col_chart:
        c_lbl, c_bb, c_ema = st.columns([2.2, 0.9, 0.9])
        with c_lbl:
            st.markdown("""
            <div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#00b0ff; letter-spacing:0.05em; text-transform:uppercase; padding-top:6px;">
                PRICE DISCOVERY (OHLC + VOLUME + RSI-14)
            </div>
            """, unsafe_allow_html=True)
        with c_bb:
            show_bb = st.checkbox("Bollinger (20,2)", value=True)
        with c_ema:
            show_ema = st.checkbox("EMA 20 / 50", value=True)

        chart_obj = render_terminal_chart(candles_df, coin=selected_symbol, show_bb=show_bb, show_ema=show_ema)
        st.plotly_chart(chart_obj, width="stretch")

    with col_side_analytics:
        st.markdown("""
        <div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#00b0ff; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">
            SPREAD ANOMALY (MICRO-DIVERGENCE)
        </div>
        """, unsafe_allow_html=True)
        spread_fig = render_cross_exchange_spread_chart(prices)
        st.plotly_chart(spread_fig, width="stretch")

        # Macro Sentiment Box
        fng_val = fng.get("score", 50)
        fng_class = fng.get("classification", "Neutral")
        fng_color = "#ff3d57" if fng_val < 30 else ("#ffb300" if fng_val < 55 else "#00e676")

        st.markdown(f"""
        <div style="background:var(--bg-panel); border:1px solid var(--border-strong); border-left:3px solid {fng_color}; padding:0.85rem; font-family:var(--font-mono); margin-bottom:0.6rem;">
            <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase;">MACRO SENTIMENT INDEX</div>
            <div style="font-size:1.65rem; font-weight:700; color:{fng_color}; margin:3px 0;">{fng_val} / 100</div>
            <div style="font-size:0.78rem; color:var(--text-secondary); text-transform:uppercase;">CLASSIFICATION: <b>{fng_class}</b></div>
            <div style="font-size:0.68rem; color:var(--text-muted); margin-top:4px;">SOURCE: ALTERNATIVE.ME</div>
        </div>
        """, unsafe_allow_html=True)

        # Arbitrage Profit Simulator Box
        gross_profit = trade_capital * (spread_pct / 100.0)
        est_fees = trade_capital * 0.002  # 0.1% buy + 0.1% sell
        net_profit = gross_profit - est_fees
        net_color = "#00e676" if net_profit > 0 else "#ff3d57"

        st.markdown(f"""
        <div style="background:var(--bg-panel); border:1px solid var(--border-strong); border-left:3px solid var(--cyan); padding:0.85rem; font-family:var(--font-mono); font-size:0.75rem;">
            <div style="font-size:0.7rem; color:var(--cyan); text-transform:uppercase; font-weight:600;">ARBITRAGE SIMULATOR (${trade_capital:,})</div>
            <div style="margin-top:6px; color:var(--text-primary); line-height:1.65;">
                BUY ROUTE: <span class="tag-cheapest">{asset_data['cheapest_exchange']}</span> (${min_price:,.2f})<br>
                SELL ROUTE: <span class="tag-highest">{asset_data['highest_exchange']}</span> (${max_price:,.2f})<br>
                GROSS SPREAD: <b class="amber-text">${gross_profit:,.2f}</b><br>
                NET AFTER 0.2% FEES: <b style="color:{net_color};">${net_profit:+,.2f}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ----- TAB 2: 5-LLM PARALLEL CONSENSUS -----
with tab_ai:
    st.markdown("""
    <div style="font-family:'JetBrains Mono', monospace; font-size:0.82rem; color:#00b0ff; font-weight:600; text-transform:uppercase; margin-bottom:4px;">
        FIVE-MODEL COMPARATIVE AI CONSENSUS ENGINE
    </div>
    <div style="font-size:0.78rem; color:#94a3b8; margin-bottom:0.75rem;">
        Identical live market snapshot dispatched in parallel to five independent large language models. Comparing quantitative interpretations, risk evaluations, and trade recommendations.
    </div>
    """, unsafe_allow_html=True)

    ai_payload = f"""
    MARKET TICKER: {selected_symbol} ({asset_data['coin_name']})
    BINANCE SPOT: ${b_p:,.2f} (24H DELTA: {chg_24:+.2f}%)
    COINBASE SPOT: ${c_p:,.2f}
    KRAKEN SPOT: ${k_p:,.2f}
    ARBITRAGE SPREAD: ${spread_abs:,.2f} ({spread_pct:.3f}%)
    OPTIMAL INGESTION: BUY ON {asset_data['cheapest_exchange']} | SELL ON {asset_data['highest_exchange']}
    MACRO SENTIMENT (FEAR & GREED): {fng.get('score', 50)}/100 ({fng.get('classification', 'Neutral')})
    """

    col_btn_run, col_consensus_viz = st.columns([1.4, 3.6])
    with col_btn_run:
        trigger_eval = st.button("TRIGGER 5-MODEL INFERENCE", type="secondary")

    if "ai_store" not in st.session_state:
        st.session_state.ai_store = None

    if trigger_eval or st.session_state.ai_store is None:
        with st.spinner("DISPATCHING INFERENCE QUERIES CONCURRENTLY TO GROQ AND GOOGLE GENAI..."):
            st.session_state.ai_store = query_all_5_models(ai_payload)

    ai_responses = st.session_state.ai_store
    if ai_responses:
        with col_consensus_viz:
            c_donut, c_summary = st.columns([1, 2.2])
            with c_donut:
                st.plotly_chart(render_consensus_chart(ai_responses), width="stretch")
            with c_summary:
                st.markdown("""
                <div style="background:var(--bg-panel); border:1px solid var(--border-strong); padding:0.9rem; font-family:var(--font-mono); margin-top:0.4rem;">
                    <div style="font-size:0.72rem; color:#b388ff; text-transform:uppercase; font-weight:600;">MULTI-MODEL AGREEMENT PROTOCOL</div>
                    <div style="font-size:0.76rem; color:#cbd5e1; margin-top:6px; line-height:1.5;">
                        ▪ <b>5 Independent Architectures</b> queried simultaneously.<br>
                        ▪ <b>Groq Cloud:</b> Qwen 3.8 27B &amp; Allam 2 7B.<br>
                        ▪ <b>Google GenAI:</b> Gemini 3.6 Flash, 3.5 Flash-Lite &amp; 3.1 Flash-Lite.
                    </div>
                </div>
                """, unsafe_allow_html=True)

        cols = st.columns(5)
        for idx, resp in enumerate(ai_responses):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"""
                    <div style="border-bottom: 1px solid #1e2430; padding-bottom: 8px; margin-bottom: 10px;">
                        <div style="font-family: 'JetBrains Mono', monospace; font-size: 1rem; font-weight: 700; color: #f8fafc;">{resp['name']}</div>
                        <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; color: #94a3b8; text-transform: uppercase; margin-top: 2px;">{resp['provider']}</div>
                        <div style="font-family: 'IBM Plex Sans', sans-serif; font-size: 0.82rem; color: #38bdf8; margin-top: 4px;">{resp.get('specialty', '')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if resp["success"]:
                        st.markdown(f"<div style='font-family: \"IBM Plex Sans\", sans-serif; font-size: 0.92rem; line-height: 1.55; color: #e2e8f0;'>", unsafe_allow_html=True)
                        st.markdown(resp["analysis"])
                        st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.error(f"EXECUTION ERROR: {resp.get('error')}")

# ----- TAB 3: 8 COINS FULL ARBITRAGE MATRIX -----
with tab_matrix:
    st.markdown("""
    <div style="font-family:'JetBrains Mono', monospace; font-size:0.82rem; color:#00b0ff; font-weight:600; text-transform:uppercase; margin-bottom:4px;">
        CROSS-VENUE ARBITRAGE MATRIX // 8 LIQUID PAIRS
    </div>
    <div style="font-size:0.78rem; color:#94a3b8; margin-bottom:0.75rem;">
        Synchronous multi-pair polling across Binance, Coinbase, and Kraken. Identifies venue mispricing across the entire liquid altcoin landscape.
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("QUERYING 24 PAIRS CONCURRENTLY ACROSS 3 REST ENGINES..."):
        full_matrix = get_all_coins_matrix()
        st.dataframe(
            full_matrix,
            column_config={
                "Binance ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Coinbase ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Kraken ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Spread ($)": st.column_config.NumberColumn(format="$%.4f"),
            },
            hide_index=True,
            width="stretch"
        )

# ----------------- REFRESH SCHEDULER -----------------
if auto_stream:
    time.sleep(30)
    st.rerun()
