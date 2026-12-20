# Project Master Technical Handover & Presentation Blueprint
**Project Title:** CryptoPulse 5LLM: Institutional Multi-Exchange Data Visualization Dashboard with 5-Model AI Consensus Engine  
**Course:** Data Visualization  
**Author:** Solo Student Project  
**Status:** 100% Free, Zero-Billing, Live & Production-Grade  

---

## 1. Executive Summary & Problem Statement

### The Problem
- **Exchange Fragmentation:** In cryptocurrency markets, trading does not happen on a single centralized exchange. The exact same asset (e.g., Bitcoin) trades at different prices across global exchanges (Binance, Coinbase, Bybit) due to differing geographic order books, local liquidity, and fees.
- **Single-Analyst Bias:** Most dashboards either show pure raw charts or rely on a single AI model, which frequently hallucinates or gives one-sided sentiment.

### The Solution: CryptoPulse 5LLM
A professional financial terminal built with **Python, Streamlit, and Plotly** that fulfills the class rubric's three mandatory pillars:
1. **Multi-Source Live Ingestion:** Concurrently streams live tick data, order books, and OHLCV klines from **Binance**, **Coinbase**, and **Bybit**, plus market sentiment from **Alternative.me**.
2. **Real-Time Data Visualization:** Displays interactive Bollinger Bands, EMAs (20 & 50), Candlesticks, Volume histograms, and dynamic micro-spread arbitrage divergence meters.
3. **5-Model AI Consensus Engine:** Dispatches identical real-time market snapshots to **five independent Large Language Models** running across **Groq** and **Google GenAI** in parallel. The models debate trend direction, evaluate risk levels, and provide quantitative trade insights without blocking the UI.

---

## 2. Complete System Architecture

```mermaid
flowchart TD
    subgraph External_APIs ["Tier 1: Free Public Web APIs (No Keys, No Credit Card)"]
        A1["Binance REST API<br/>(Global Liquidity, Klines, Volume)"]
        A2["Coinbase Advanced API<br/>(US Institutional Bid/Ask)"]
        A3["Bybit Spot REST API<br/>(Asian Orderbook & Turnover)"]
        A4["Alternative.me API<br/>(Fear & Greed Index 0-100)"]
    end

    subgraph Data_Pipeline ["Tier 2: Python Ingestion Engine (crypto_data.py)"]
        B1["ThreadPoolExecutor (Concurrent GET Fetch)"]
        B2["Spread & Arbitrage Calculator<br/>Spread = Max(Price) - Min(Price)<br/>Variance % = (Spread / Min) * 100"]
        B3["Best Buy / High Sell Routing Classifier"]
        B4["Data Normalizer & Kline Processor"]
    end

    subgraph Presentation_Layer ["Tier 3: Institutional UI Terminal (app.py & charts.py)"]
        C1["Venue Ingestion Protocol Table"]
        C2["Candlestick Terminal (Plotly OHLC + EMA 20/50 + BB)"]
        C3["Micro-Spread Divergence Horizontal Meter"]
        C4["8-Asset Altcoin Arbitrage Matrix (BTC, ETH, SOL, XRP, ADA, DOGE, AVAX, LINK)"]
    end

    subgraph AI_Engine ["Tier 4: 5-LLM Consensus Engine (llm_engine.py)"]
        D1["Model 1: Qwen 3.8 27B (Groq)<br/>Role: Technical & Volatility Analyst"]
        D2["Model 2: Allam 2 7B (Groq)<br/>Role: Sentiment & Counter-Trend Analyst"]
        D3["Model 3: Gemini 3.6 Flash (Google)<br/>Role: Macro Liquidity & Order Flow"]
        D4["Model 4: Gemini 3.5 Flash-Lite (Google)<br/>Role: Real-Time Risk & Resistance"]
        D5["Model 5: Gemini 3.1 Flash-Lite (Google)<br/>Role: Cross-Exchange Arbitrage Strategy"]
    end

    A1 & A2 & A3 & A4 --> B1
    B1 --> B2 & B3 & B4
    B2 & B3 & B4 --> C1 & C2 & C3 & C4
    B2 & B3 -->|Market Snapshot Payload| D1 & D2 & D3 & D4 & D5
    D1 & D2 & D3 & D4 & D5 -->|Parallel JSON Responses| Presentation_Layer
```

---

## 3. Detailed Technical Components

### A. Data Ingestion Pipeline (`src/crypto_data.py`)
- **Binance:** `https://api.binance.com/api/v3/ticker/24hr` (24h price delta, high, low, volume) & `.../klines` (1h OHLCV candlesticks).
- **Coinbase:** `https://api.exchange.coinbase.com/products/{sym}/ticker` (Institutional US Bid/Ask depth).
- **Bybit:** `https://api.bybit.com/v5/market/tickers?category=spot` (Ultra-fast spot ticker and turnover).
- **Alternative.me:** `https://api.alternative.me/fng/` (Multi-factor sentiment index).
- **Multi-threading:** Uses `concurrent.futures.ThreadPoolExecutor(max_workers=8)` to fetch all sources in parallel in under **1.2 seconds**.
- **Arbitrage Math:**
  $$\text{Spread} = \max(P_{\text{Binance}}, P_{\text{Coinbase}}, P_{\text{Bybit}}) - \min(P_{\text{Binance}}, P_{\text{Coinbase}}, P_{\text{Bybit}})$$
  $$\text{Variance \%} = \frac{\text{Spread}}{\min(P)} \times 100$$

### B. Pro Visualizations (`src/charts.py`)
- **Plotly OHLC + Bollinger Bands (20, 2):** Uses dark palette (`#0d1117`), customized tick formatting, and synchronized subplots for volume.
- **Horizontal Spread Bar:** Visualizes exact dollar variances across venues with auto-scaled axes so $30-$100 gaps are visually prominent.
- **Macro Sentiment Meter:** Clean numerical and classification breakdown.

### C. 5-LLM Parallel Engine (`src/llm_engine.py`)
- Decoupled from the main rendering loop to eliminate UI lag.
- Triggered asynchronously; formats market metrics into an institutional prompt.
- Queries **Qwen 3.8 27B**, **Allam 2 7B**, **Gemini 3.6 Flash**, **Gemini 3.5 Flash-Lite**, and **Gemini 3.1 Flash-Lite** simultaneously, parsing each model's Verdict (BULLISH/BEARISH/NEUTRAL), Risk Level, and Key Observations into side-by-side comparative cards.

---

## 4. Slide-by-Slide Presentation Structure (Plain Language)

### Slide 1: Title & Introduction
- **Slide Title:** CryptoPulse 5LLM
- **Subtitle:** A Real-Time Multi-Exchange Data Visualization Dashboard & 5-Model AI Consensus Engine
- **Talking Point:** "In crypto, no single exchange represents the true global price. Today I present CryptoPulse 5LLM, a production-grade system that unifies real-time multi-exchange feeds with a 5-model AI consensus engine."

### Slide 2: The Core Problem & Motivation
- **Visual:** Comparison graphic showing Binance at $60,886 vs Coinbase at $60,781.
- **Key Concepts:** Price fragmentation, arbitrage opportunities, and the risk of relying on a single AI or exchange.

### Slide 3: Multi-Source Architecture & Free Public APIs
- **Visual:** Flow diagram showing 4 incoming data feeds into the Python backend.
- **Key Highlight:** 100% free, zero credit cards, using official REST endpoints from Binance, Coinbase, Bybit, and Alternative.me.

### Slide 4: Data Visualization & Financial Terminal Design
- **Visual:** Screenshot of the live Candlestick chart with Bollinger Bands, EMA 20/50, and the horizontal Spread Meter.
- **Design Philosophy:** "Zero AI Slop" — no decorative toy graphics, but high-density financial typography (`JetBrains Mono`), tabular numbers, and institutional dark aesthetics.

### Slide 5: The 5-Model AI Consensus Engine
- **Visual:** 5-column breakdown of the models:
  1. Qwen 3.8 27B (Groq) — Technical analysis
  2. Allam 2 7B (Groq) — Sentiment & counter-trend
  3. Gemini 3.6 Flash (Google) — Macro order flow
  4. Gemini 3.5 Flash-Lite (Google) — Risk & resistance
  5. Gemini 3.1 Flash-Lite (Google) — Arbitrage strategy
- **Talking Point:** "Instead of asking one AI, we feed the live numbers to five independent models simultaneously to see where algorithms agree and where they diverge."

### Slide 6: Multi-Coin Coverage & Live Demonstration
- **Visual:** The 8-coin Arbitrage Matrix (BTC, ETH, SOL, XRP, ADA, DOGE, AVAX, LINK).
- **Demo Cue:** Switch to `http://localhost:8501`, trigger live inference, and demonstrate real-time cross-exchange spreads.

### Slide 7: Conclusion & Key Learnings
- **Summary:** Fulfilled all 3 project pillars (Multi-Source Ingestion, Interactive Real-Time Visualizations, 5 LLM Models) with zero cloud spend and sub-second rendering.
