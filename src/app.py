import sys
import os

# Root path resolver
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import time
import pandas as pd
from datetime import datetime

from src.crypto_data import (
    get_asset_live_analytics,
    get_candlesticks,
    get_all_coins_matrix,
    SUPPORTED_ASSETS
)
from src.charts import render_terminal_chart, render_cross_exchange_spread_chart
from src.llm_engine import query_all_5_models, MODELS_REGISTRY

# 1. Page Configuration
st.set_page_config(
    page_title="CRYPTOPULSE // INSTITUTIONAL TERMINAL",
    page_icon="▪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Bespoke Terminal CSS: Zero Slop, Monospace Data Density, Purposeful Surface Hierarchy
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

    :root {
        --bg-main: #0b0e14;
        --bg-panel: #11141c;
        --bg-panel-elevated: #161b24;
        --border-subtle: #1e2430;
        --border-strong: #2d3545;
        --text-primary: #e6edf3;
        --text-secondary: #8b949e;
        --text-muted: #535c6a;
        --bull: #089981;
        --bull-dim: rgba(8, 153, 129, 0.12);
        --bear: #f23645;
        --bear-dim: rgba(242, 54, 69, 0.12);
        --accent: #2962ff;
        --amber: #ff9800;
        --font-mono: 'JetBrains Mono', 'SF Mono', Consolas, monospace;
        --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Base Reset */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-main) !important;
        color: var(--text-primary) !important;
        font-family: var(--font-sans) !important;
        -webkit-font-smoothing: antialiased;
    }

    [data-testid="stSidebar"] {
        background-color: #0c0f16 !important;
        border-right: 1px solid var(--border-subtle) !important;
        padding-top: 1rem;
    }

    /* Utility typography */
    .mono {
        font-family: var(--font-mono) !important;
        font-feature-settings: "tnum" 1, "zero" 1;
    }

    /* Top Strip (Status Bar) */
    .terminal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid var(--border-subtle);
        padding: 0.6rem 0;
        margin-bottom: 1rem;
        font-size: 0.8rem;
        color: var(--text-secondary);
        font-family: var(--font-mono);
    }
    .terminal-header .live-indicator {
        display: inline-block;
        width: 6px;
        height: 6px;
        background-color: var(--bull);
        border-radius: 0;
        margin-right: 6px;
    }

    /* Ingestion Table Panel */
    .market-table-container {
        border: 1px solid var(--border-subtle);
        background: var(--bg-panel);
        margin-bottom: 1.25rem;
    }
    .market-table-header {
        background: #0f121a;
        border-bottom: 1px solid var(--border-subtle);
        padding: 0.5rem 0.8rem;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--text-secondary);
        font-family: var(--font-mono);
        display: flex;
        justify-content: space-between;
    }

    table.terminal-grid {
        width: 100%;
        border-collapse: collapse;
        font-family: var(--font-mono);
        font-size: 0.85rem;
    }
    table.terminal-grid th {
        text-align: left;
        padding: 0.55rem 0.8rem;
        color: var(--text-muted);
        font-size: 0.7rem;
        font-weight: 500;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        border-bottom: 1px solid var(--border-subtle);
        background: #0d1017;
    }
    table.terminal-grid td {
        padding: 0.6rem 0.8rem;
        border-bottom: 1px solid var(--border-subtle);
        color: var(--text-primary);
    }
    table.terminal-grid tr:hover td {
        background: rgba(255, 255, 255, 0.02);
    }

    .cell-num {
        text-align: right;
        font-variant-numeric: tabular-nums;
    }
    .bull-text { color: var(--bull) !important; }
    .bear-text { color: var(--bear) !important; }

    .tag-cheapest {
        background: var(--bull-dim);
        color: var(--bull);
        border: 1px solid rgba(8, 153, 129, 0.3);
        padding: 1px 6px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }
    .tag-highest {
        background: var(--bear-dim);
        color: var(--bear);
        border: 1px solid rgba(242, 54, 69, 0.3);
        padding: 1px 6px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }

    /* LLM Consensus Spec Sheet */
    .llm-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 0.75rem;
        margin-top: 0.75rem;
    }
    .llm-panel {
        background: var(--bg-panel);
        border: 1px solid var(--border-subtle);
        padding: 0.85rem;
        min-height: 280px;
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
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--text-primary);
    }
    .llm-meta {
        font-family: var(--font-mono);
        font-size: 0.68rem;
        color: var(--text-muted);
        text-transform: uppercase;
        margin-top: 2px;
    }
    .llm-role {
        font-size: 0.72rem;
        color: var(--accent);
        font-family: var(--font-mono);
        margin-top: 4px;
    }
    .llm-body {
        font-size: 0.78rem;
        line-height: 1.45;
        color: #c9d1d9;
        flex-grow: 1;
    }

    /* Streamlit overrides for flat styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0px;
        background-color: #0c0f16;
        border-bottom: 1px solid var(--border-subtle);
    }
    .stTabs [data-baseweb="tab"] {
        height: 38px;
        background-color: transparent;
        border-radius: 0px;
        color: var(--text-secondary);
        font-family: var(--font-mono);
        font-size: 0.78rem;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        border: none;
        border-bottom: 2px solid transparent;
        padding: 0 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent !important;
        color: var(--text-primary) !important;
        border-bottom: 2px solid var(--accent) !important;
        font-weight: 600;
    }
    
    /* Remove padding around widgets */
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.5rem;
    }
    .stButton > button {
        border-radius: 0px !important;
        font-family: var(--font-mono) !important;
        font-size: 0.78rem !important;
        letter-spacing: 0.05em !important;
        border: 1px solid var(--border-strong) !important;
        background-color: var(--bg-panel-elevated) !important;
        color: var(--text-primary) !important;
        padding: 0.35rem 0.8rem !important;
    }
    .stButton > button:hover {
        border-color: var(--accent) !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#8b949e; letter-spacing:0.1em; text-transform:uppercase; margin-bottom:0.5rem;">
    [SYSTEM CORE]
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:1.05rem; font-weight:700; color:#e6edf3; margin-bottom:1rem;">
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

st.sidebar.markdown("<hr style='border-color:#1e2430; margin:1rem 0;'>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#8b949e; text-transform:uppercase; margin-bottom:0.6rem;">
    CONNECTED DATA STREAMS
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#c9d1d9; line-height:1.7;">
    ▪ BINANCE SPOT REST<br>
    ▪ COINBASE ADVANCED REST<br>
    ▪ KRAKEN PUBLIC TICKER<br>
    ▪ ALTERNATIVE.ME SENTIMENT
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.68rem; color:#535c6a; margin-top:0.4rem;">
    NO-KEY / ZERO-AUTH PIPELINE
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("<hr style='border-color:#1e2430; margin:1rem 0;'>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#8b949e; text-transform:uppercase; margin-bottom:0.6rem;">
    ACTIVE AI MODELS (PARALLEL)
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:0.72rem; color:#8b949e; line-height:1.6;">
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

prices = asset_data["prices"]
b_det = asset_data["binance_details"]
c_det = asset_data["coinbase_details"]
k_det = asset_data["kraken_details"]
fng = asset_data["sentiment"]

b_p = prices.get("Binance", 0.0)
c_p = prices.get("Coinbase", 0.0)
k_p = prices.get("Kraken", 0.0)
spread_abs = asset_data["spread_usd"]
spread_pct = asset_data["spread_percent"]
chg_24 = b_det.get("change_24h", 0.0)

# ----------------- STATUS STRIP -----------------
st.markdown(f"""
<div class="terminal-header">
    <div>
        <span class="live-indicator"></span>
        FEED: <b>LIVE_CONCURRENT</b> &nbsp;|&nbsp;
        ACTIVE: <b>{selected_symbol} / USD</b> ({asset_data['coin_name']}) &nbsp;|&nbsp;
        TIME: <b>{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}</b>
    </div>
    <div>
        SPREAD VARIANCE: <b class="mono { 'bear-text' if spread_pct > 0.2 else 'bull-text' }">${spread_abs:,.2f} ({spread_pct:.3f}%)</b>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- MULTI-EXCHANGE DATA INGESTION TABLE -----------------
# Precise, dense data table that proves 3 distinct web feeds simultaneously
b_tag = f'<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Binance" else (f'<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Binance" else "—")
c_tag = f'<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Coinbase" else (f'<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Coinbase" else "—")
k_tag = f'<span class="tag-cheapest">BEST BUY</span>' if asset_data['cheapest_exchange'] == "Kraken" else (f'<span class="tag-highest">HIGH SELL</span>' if asset_data['highest_exchange'] == "Kraken" else "—")

b_delta_str = f"{chg_24:+.2f}%"
b_delta_class = "bull-text" if chg_24 >= 0 else "bear-text"

st.markdown(f"""
<div class="market-table-container">
    <div class="market-table-header">
        <span>VENUE INGESTION PROTOCOL // MULTI-EXCHANGE ARBITRAGE BENCHMARK</span>
        <span>LATENCY: ZERO-RATE LIMIT</span>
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
                <td><b>BINANCE GLOBAL</b></td>
                <td style="color:var(--text-muted);">api.binance.com/v3/ticker</td>
                <td class="cell-num mono"><b>${b_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">${b_det.get('low_24h', 0.0):,.2f} / ${b_det.get('high_24h', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">${b_det.get('quote_volume', 0.0)/1e6:,.2f}M</td>
                <td class="cell-num mono { 'bull-text' if b_p == min(prices.values()) else 'bear-text' }">
                    {'+$' + f"{b_p - min(prices.values()):.2f}" if b_p > min(prices.values()) else '$0.00 (BASE)'}
                </td>
                <td style="text-align:center;">{b_tag}</td>
            </tr>
            <tr>
                <td><b>COINBASE ADVANCED</b></td>
                <td style="color:var(--text-muted);">api.exchange.coinbase.com</td>
                <td class="cell-num mono"><b>${c_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">BID ${c_det.get('bid', 0.0):,.2f} / ASK ${c_det.get('ask', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">{c_det.get('volume_24h', 0.0):,.1f} {selected_symbol}</td>
                <td class="cell-num mono { 'bull-text' if c_p == min(prices.values()) else 'bear-text' }">
                    {'+$' + f"{c_p - min(prices.values()):.2f}" if c_p > min(prices.values()) else '$0.00 (BASE)'}
                </td>
                <td style="text-align:center;">{c_tag}</td>
            </tr>
            <tr>
                <td><b>KRAKEN INSTITUTIONAL</b></td>
                <td style="color:var(--text-muted);">api.kraken.com/0/public</td>
                <td class="cell-num mono"><b>${k_p:,.2f}</b></td>
                <td class="cell-num mono" style="color:var(--text-secondary);">VWAP ${k_det.get('vwap_24h', 0.0):,.2f}</td>
                <td class="cell-num mono" style="color:var(--text-secondary);">{k_det.get('volume_24h', 0.0):,.1f} {selected_symbol}</td>
                <td class="cell-num mono { 'bull-text' if k_p == min(prices.values()) else 'bear-text' }">
                    {'+$' + f"{k_p - min(prices.values()):.2f}" if k_p > min(prices.values()) else '$0.00 (BASE)'}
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
        st.markdown("""
        <div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#8b949e; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">
            PRICE DISCOVERY (BINANCE OHLC + EMA 20/50 + VOLUME BARS)
        </div>
        """, unsafe_allow_html=True)
        chart_obj = render_terminal_chart(candles_df, coin=selected_symbol)
        st.plotly_chart(chart_obj, use_container_width=True)

    with col_side_analytics:
        st.markdown("""
        <div style="font-family:'JetBrains Mono', monospace; font-size:0.75rem; color:#8b949e; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;">
            SPREAD ANOMALY (MICRO-DIVERGENCE)
        </div>
        """, unsafe_allow_html=True)
        spread_fig = render_cross_exchange_spread_chart(prices)
        st.plotly_chart(spread_fig, use_container_width=True)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        # Macro Sentiment Box
        fng_val = fng.get("score", 50)
        fng_class = fng.get("classification", "Neutral")
        fng_color = "#f23645" if fng_val < 30 else ("#ff9800" if fng_val < 55 else "#089981")

        st.markdown(f"""
        <div style="background:var(--bg-panel); border:1px solid var(--border-subtle); padding:0.85rem; font-family:var(--font-mono);">
            <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase;">MACRO SENTIMENT INDEX</div>
            <div style="font-size:1.6rem; font-weight:700; color:{fng_color}; margin:4px 0;">{fng_val} / 100</div>
            <div style="font-size:0.78rem; color:var(--text-secondary); text-transform:uppercase;">CLASSIFICATION: <b>{fng_class}</b></div>
            <div style="font-size:0.68rem; color:var(--text-muted); margin-top:6px;">SOURCE: ALTERNATIVE.ME MULTI-FACTOR ENGINE</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        # Quick Arbitrage Executable Summary
        st.markdown(f"""
        <div style="background:var(--bg-panel); border:1px solid var(--border-subtle); padding:0.85rem; font-family:var(--font-mono); font-size:0.75rem;">
            <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase;">ROUTING RECOMMENDATION</div>
            <div style="margin-top:6px; color:var(--text-primary);">
                BUY ROUTE: <span class="tag-cheapest">{asset_data['cheapest_exchange']}</span> (${min(prices.values()):,.2f})<br>
                SELL ROUTE: <span class="tag-highest">{asset_data['highest_exchange']}</span> (${max(prices.values()):,.2f})<br>
                NET SPREAD: <b class="bull-text">${spread_abs:,.2f} ({spread_pct:.3f}%)</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ----- TAB 2: 5-LLM PARALLEL CONSENSUS -----
with tab_ai:
    st.markdown("""
    <div style="font-family:'JetBrains Mono', monospace; font-size:0.8rem; color:#e6edf3; font-weight:600; text-transform:uppercase; margin-bottom:4px;">
        FIVE-MODEL COMPARATIVE AI CONSENSUS ENGINE
    </div>
    <div style="font-size:0.78rem; color:#8b949e; margin-bottom:0.75rem;">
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

    col_btn_run, col_status_run = st.columns([1.5, 4])
    with col_btn_run:
        trigger_eval = st.button("TRIGGER 5-MODEL INFERENCE", type="secondary")

    if "ai_store" not in st.session_state:
        st.session_state.ai_store = None

    if trigger_eval or st.session_state.ai_store is None:
        with st.spinner("DISPATCHING INFERENCE QUERIES CONCURRENTLY TO GROQ AND GOOGLE GENAI..."):
            st.session_state.ai_store = query_all_5_models(ai_payload)

    ai_responses = st.session_state.ai_store
    if ai_responses:
        st.markdown('<div class="llm-grid">', unsafe_allow_html=True)
        cols = st.columns(5)
        for idx, resp in enumerate(ai_responses):
            with cols[idx]:
                st.markdown(f"""
                <div class="llm-panel">
                    <div class="llm-panel-top">
                        <div class="llm-name">{resp['name']}</div>
                        <div class="llm-meta">{resp['provider']} // {resp.get('model_slug', '')}</div>
                        <div class="llm-role">ROLE: {resp.get('specialty', '')}</div>
                    </div>
                """, unsafe_allow_html=True)
                if resp["success"]:
                    st.markdown(f"<div class='llm-body'>{resp['analysis']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='llm-body' style='color:var(--bear);'>EXECUTION ERROR: {resp.get('error')}</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ----- TAB 3: 8 COINS FULL ARBITRAGE MATRIX -----
with tab_matrix:
    st.markdown("""
    <div style="font-family:'JetBrains Mono', monospace; font-size:0.8rem; color:#e6edf3; font-weight:600; text-transform:uppercase; margin-bottom:4px;">
        CROSS-VENUE ARBITRAGE MATRIX // 8 LIQUID PAIRS
    </div>
    <div style="font-size:0.78rem; color:#8b949e; margin-bottom:0.75rem;">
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
            use_container_width=True
        )

# ----------------- REFRESH SCHEDULER -----------------
if auto_stream:
    time.sleep(30)
    st.rerun()
