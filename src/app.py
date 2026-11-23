import sys
import os
from pathlib import Path

# Ensure project root is in sys.path whether executed from root or src
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import sys
import os

# Ensure project root is in Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import time
import pandas as pd
from src.crypto_data import get_asset_live_analytics, get_candlesticks, get_all_coins_matrix, SUPPORTED_ASSETS
from src.charts import create_pro_candlestick_chart, create_exchange_radar_chart, create_sentiment_meter
from src.llm_engine import query_all_5_models, MODELS_REGISTRY

st.set_page_config(
    page_title="CryptoPulse 5LLM Terminal",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End Bloomberg/Trading Terminal Dark Theme CSS
st.markdown("""
<style>
    /* Dark background styling */
    .stApp {
        background-color: #0b0e14;
        color: #e6edf3;
    }
    
    /* Top Banner */
    .top-banner {
        background: linear-gradient(90deg, #161b22 0%, #1a2332 50%, #161b22 100%);
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 16px 24px;
        margin-bottom: 20px;
    }
    
    /* Exchange Cards */
    .exchange-card {
        background-color: #161b22;
        border-radius: 8px;
        padding: 14px 18px;
        border-top: 3px solid #388bfd;
        border-left: 1px solid #30363d;
        border-right: 1px solid #30363d;
        border-bottom: 1px solid #30363d;
    }
    .binance-card { border-top: 3px solid #F0B90B; }
    .coinbase-card { border-top: 3px solid #0052FF; }
    .kraken-card { border-top: 3px solid #5741D9; }
    
    /* AI Insights Box */
    .ai-card {
        background: #11151c;
        border: 1px solid #21262d;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    
    .badge-provider {
        background: #21262d;
        color: #58a6ff;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: bold;
        border: 1px solid #30363d;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR CONTROLS -----------------
st.sidebar.markdown("## 💎 **CryptoPulse 5LLM**")
st.sidebar.caption("Institutional Multi-Exchange Terminal & 5-LLM Analytics")

selected_coin = st.sidebar.selectbox(
    "Select Cryptocurrency",
    options=list(SUPPORTED_ASSETS.keys()),
    format_func=lambda x: f"{x} - {SUPPORTED_ASSETS[x]['name']}",
    index=0
)

timeframe = st.sidebar.selectbox("Kline Timeframe", ["15m", "1h", "4h", "1d"], index=1)
auto_refresh = st.sidebar.toggle("⚡ Live Auto-Stream (30s)", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🤖 **5-LLM Consensus Engine**")
for m in MODELS_REGISTRY:
    st.sidebar.markdown(f"• **{m['name']}**  \n<span style='color:#8b949e; font-size:12px;'>Provider: {m['provider']} | {m['specialty']}</span>", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.caption("100% Free Public APIs | Zero Credentials Needed")

# ----------------- DATA INGESTION -----------------
with st.spinner(f"Ingesting live order books & feeds for {selected_coin}..."):
    live_data = get_asset_live_analytics(selected_coin)
    klines_df = get_candlesticks(f"{selected_coin}USDT", interval=timeframe, limit=80)

# Top Bar / Hero Header
prices = live_data["prices"]
b_det = live_data["binance_details"]
fng = live_data["sentiment"]
spread = live_data["spread_usd"]
spread_pct = live_data["spread_percent"]

col_head, col_btn = st.columns([4, 1])
with col_head:
    st.markdown(f"""
    <div class="top-banner">
        <h2 style="margin:0; padding:0; color:#f0f6fc;">
            {live_data['coin_name']} ({selected_coin}) Real-Time Terminal
        </h2>
        <span style="color:#8b949e; font-size:14px;">
            Simultaneous Live Ingestion: <b>Binance</b> • <b>Coinbase</b> • <b>Kraken</b> • <b>Alternative.me</b> | Last updated: {live_data['updated_at']}
        </span>
    </div>
    """, unsafe_allow_html=True)
with col_btn:
    if st.button("🔄 Force Refresh", use_container_width=True):
        st.rerun()

# ----------------- SECTION 1: 3 EXCHANGES SIDE-BY-SIDE -----------------
st.markdown("### 🏛️ **Cross-Exchange Spot Market Comparison**")
c_binance, c_coinbase, c_kraken, c_spread = st.columns(4)

b_price = prices.get("Binance", 0.0)
c_price = prices.get("Coinbase", 0.0)
k_price = prices.get("Kraken", 0.0)
change_24h = b_det.get("change_24h", 0.0)

with c_binance:
    st.markdown(f"""
    <div class="exchange-card binance-card">
        <div style="font-size:13px; color:#F0B90B; font-weight:bold;">BINANCE (Global)</div>
        <div style="font-size:26px; font-weight:bold; color:#f0f6fc; margin:4px 0;">${b_price:,.2f}</div>
        <div style="font-size:12px; color:{'#00F5A0' if change_24h >= 0 else '#FF4365'};">
            24h Delta: {change_24h:+.2f}% | Vol: ${b_det.get('quote_volume', 0.0)/1e6:,.1f}M
        </div>
    </div>
    """, unsafe_allow_html=True)

with c_coinbase:
    st.markdown(f"""
    <div class="exchange-card coinbase-card">
        <div style="font-size:13px; color:#0052FF; font-weight:bold;">COINBASE (US Institutional)</div>
        <div style="font-size:26px; font-weight:bold; color:#f0f6fc; margin:4px 0;">${c_price:,.2f}</div>
        <div style="font-size:12px; color:#8b949e;">
            Bid: ${live_data['coinbase_details'].get('bid', 0.0):,.2f} | Ask: ${live_data['coinbase_details'].get('ask', 0.0):,.2f}
        </div>
    </div>
    """, unsafe_allow_html=True)

with c_kraken:
    st.markdown(f"""
    <div class="exchange-card kraken-card">
        <div style="font-size:13px; color:#5741D9; font-weight:bold;">KRAKEN (EU/Global)</div>
        <div style="font-size:26px; font-weight:bold; color:#f0f6fc; margin:4px 0;">${k_price:,.2f}</div>
        <div style="font-size:12px; color:#8b949e;">
            VWAP: ${live_data['kraken_details'].get('vwap_24h', 0.0):,.2f} | 24h Vol: {live_data['kraken_details'].get('volume_24h', 0.0):,.1f}
        </div>
    </div>
    """, unsafe_allow_html=True)

with c_spread:
    st.markdown(f"""
    <div class="exchange-card" style="border-top:3px solid #00F5A0;">
        <div style="font-size:13px; color:#00F5A0; font-weight:bold;">ARBITRAGE SPREAD</div>
        <div style="font-size:26px; font-weight:bold; color:#f0f6fc; margin:4px 0;">${spread:,.2f}</div>
        <div style="font-size:12px; color:#8b949e;">
            Variance: <b>{spread_pct:.3f}%</b> | Buy: <b>{live_data['cheapest_exchange']}</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ----------------- TABS: VISUALIZATION & LLMS -----------------
tab1, tab2, tab3 = st.tabs([
    "📈 Pro Financial Visualizations",
    "🤖 5-LLM Comparative AI Terminal",
    "🌐 Multi-Coin Cross-Exchange Matrix"
])

with tab1:
    col_chart, col_side = st.columns([2.4, 1])
    with col_chart:
        fig_candle = create_pro_candlestick_chart(klines_df, coin=selected_coin)
        st.plotly_chart(fig_candle, use_container_width=True)
    with col_side:
        fig_spread = create_exchange_radar_chart(prices, coin=selected_coin)
        st.plotly_chart(fig_spread, use_container_width=True)
        fig_fng = create_sentiment_meter(fng.get("score", 50), fng.get("classification", "Neutral"))
        st.plotly_chart(fig_fng, use_container_width=True)

with tab2:
    st.markdown("### 🧠 **Five-Model Institutional AI Consensus**")
    st.write("All 5 LLMs analyze this exact multi-exchange snapshot in parallel to detect consensus vs divergence:")

    ai_prompt = f"""
    ASSET: {selected_coin} ({live_data['coin_name']})
    - Binance Price: ${b_price:,.2f} (24h Change: {change_24h:+.2f}%)
    - Coinbase Price: ${c_price:,.2f}
    - Kraken Price: ${k_price:,.2f}
    - Cross-Exchange Spread: ${spread:.2f} ({spread_pct:.3f}%)
    - Lowest Buy On: {live_data['cheapest_exchange']} | Highest Sell On: {live_data['highest_exchange']}
    - Fear & Greed Index: {fng.get('score', 50)}/100 ({fng.get('classification', 'Neutral')})
    """

    col_btn_ai, col_meta = st.columns([1, 3])
    with col_btn_ai:
        execute_ai = st.button("⚡ Run 5-LLM Consensus Analysis", type="primary")

    if "ai_results" not in st.session_state:
        st.session_state.ai_results = None

    if execute_ai or st.session_state.ai_results is None:
        with st.spinner("Broadcasting live market state to 5 LLMs in parallel..."):
            st.session_state.ai_results = query_all_5_models(ai_prompt)

    results = st.session_state.ai_results
    if results:
        cols = st.columns(len(results))
        for i, res in enumerate(results):
            with cols[i]:
                st.markdown(f"""
                <div class="ai-card">
                    <div style="font-size:16px; font-weight:bold; color:#f0f6fc;">{res['name']}</div>
                    <span class="badge-provider">{res['provider']}</span>
                    <div style="color:#8b949e; font-size:12px; margin-top:6px; min-height:36px;">
                        🎯 <i>{res['specialty']}</i>
                    </div>
                    <hr style="border-color:#21262d; margin:8px 0;">
                """, unsafe_allow_html=True)
                if res["success"]:
                    st.markdown(res["analysis"])
                else:
                    st.error(f"Error: {res.get('error')}")
                st.markdown("</div>", unsafe_allow_html=True)

with tab3:
    st.markdown("### 🌐 **Multi-Coin Real-Time Arbitrage Matrix**")
    st.write("Live cross-exchange price discrepancies across the top 8 liquid cryptocurrencies:")
    
    with st.spinner("Ingesting prices across all 8 coins from Binance, Coinbase, and Kraken..."):
        matrix_df = get_all_coins_matrix()
        st.dataframe(
            matrix_df,
            column_config={
                "Binance ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Coinbase ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Kraken ($)": st.column_config.NumberColumn(format="$%.4f"),
                "Spread ($)": st.column_config.NumberColumn(format="$%.4f"),
            },
            hide_index=True,
            use_container_width=True
        )

# Auto refresh loop
if auto_refresh:
    time.sleep(30)
    st.rerun()
