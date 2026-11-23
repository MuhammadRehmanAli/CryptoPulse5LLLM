# CryptoPulse 5LLM: Presentation & Project Guide

## 📌 Project Overview
**Formal Title:**  
*Design and Implementation of a Multi-Source Live Data Visualization Dashboard Using Five Large Language Models: A Case Study of Cryptocurrency Markets*

**Catchy Title:**  
*CryptoPulse 5LLM: Real-Time Multi-Exchange Dashboard with Five-LLM Analytics*

---

## 🎯 The Three Core Pillars (How It Hits the Rubric 100%)

### 1. Multi-Source Live Data Ingestion
- **Binance Public API:** Provides real-time spot price, candlestick (OHLCV) intervals, and 24h delta.
- **Coinbase Exchange API:** Provides institutional US order execution prices and spread benchmark.
- **Kraken Public API:** Provides European/global order book prices and VWAP (Volume Weighted Average Price).
- **Alternative.me API:** Real-time crypto market Fear & Greed sentiment index (0-100).
- **Cross-Exchange Arbitrage:** Real-time calculation of price discrepancies and spread percentages across the 3 exchanges.

### 2. Live Interactive Visualization (Streamlit + Plotly)
- **Interactive OHLCV Candlestick Chart** with 20-period and 50-period Exponential Moving Averages (EMA).
- **Volume Indicator Subplot** linked dynamically with price movements.
- **Cross-Exchange Price Variance Bar Chart** with dynamic Y-axis scaling to showcase real-time micro-spreads.
- **Market Sentiment Gauge Meter** (Fear & Greed index).

### 3. Five-Model AI Analytics & Consensus Engine
Runs 5 distinct large language models in parallel on every live snapshot:
1. **Qwen 3.8 27B (Groq):** Quantitative & technical pattern analysis.
2. **Gemini 3.6 Flash (Google):** Macro liquidity and cross-market assessment.
3. **Gemini 3.5 Flash-Lite (Google):** Real-time volatility and high-speed risk checks.
4. **Gemini 3.1 Flash-Lite (Google):** Exchange arbitrage and momentum verification.
5. **Allam 2 7B (Groq):** Sentiment evaluation and counter-trend viewpoints.

---

## 🎤 Presentation Talking Script (Slide-by-Slide)

### Slide 1: Introduction & Problem Statement
> *"Hello everyone. Today I'm presenting **CryptoPulse 5LLM**, a real-time multi-source data visualization dashboard powered by five large language models. In financial markets, relying on a single exchange or a single analyst model introduces blind spots. CryptoPulse addresses this by fusing multi-exchange order data with a multi-model AI consensus engine in real time."*

### Slide 2: Data Architecture (Multi-Source Ingestion)
> *"For multi-source data integration, our dashboard continuously connects to Binance, Coinbase, and Kraken simultaneously, alongside the Fear & Greed market index. We calculate the inter-exchange price spread in real time, demonstrating live arbitrage potential between global exchanges without requiring any paid API keys or credentials."*

### Slide 3: Visualization & Interactive UI
> *"The visualization engine is built using Plotly and Streamlit. We provide dual-panel interactive candlestick charts with EMA 20 and EMA 50 trend overlays, volume distribution, and dynamic price variance meters that adapt to micro-fluctuations across exchanges."*

### Slide 4: The 5-LLM Consensus Engine
> *"Instead of asking just one AI model for market insight, we feed identical live snapshots into five distinct LLMs in parallel: Qwen 3.8, Gemini 3.6 Flash, Gemini 3.5 Flash-Lite, Gemini 3.1 Flash-Lite, and Allam. Each model evaluates sentiment, risk level, and trend direction. This creates an AI consensus battleground that shows where models agree and disagree."*

### Slide 5: Live Demo & Conclusion
> *(Switch to the running browser dashboard at `http://localhost:8501`, click 'Refresh Data Now' and 'Run 5-LLM Market Analysis', and show the live cards updating).*
