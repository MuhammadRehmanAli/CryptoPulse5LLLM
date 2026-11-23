# CryptoPulse 5LLM: Institutional Multi-Exchange Analytics & AI Consensus Terminal

> **Academic Submission:** Data Visualization Class Project  
> **Formal Title:** *Design and Implementation of a Multi-Source Live Data Visualization Dashboard Using Five Large Language Models: A Case Study of Cryptocurrency Markets*  
> **Short Title:** *CryptoPulse 5LLM*  
> **Domain:** Cryptocurrency / Quantitative Market Data  
> **Cost Profile:** 100% Free / Zero Paid Subscriptions / Zero API Fees  

---

## 📌 Executive Summary
**CryptoPulse 5LLM** is an institutional-grade cryptocurrency terminal designed to address two primary challenges in modern quantitative finance:
1. **Cross-Exchange Fragmentation:** Fragmented order flow and micro-pricing discrepancies between global crypto exchanges.
2. **Single-Model Analytical Bias:** Over-reliance on single AI architectures for market interpretation.

The system ingests real-time market data across **three major spot exchanges (Binance, Coinbase, Kraken)** alongside macroeconomic sentiment data, processes live arbitrage spreads, renders interactive financial visualizations, and evaluates market conditions concurrently across **five distinct Large Language Models (LLMs)**.

---

## 🏛️ System Architecture

```
[Public Web Endpoints]
  ├── Binance REST API (v3/ticker, v3/klines)
  ├── Coinbase Advanced Trade (products/ticker)
  ├── Kraken Public Market (0/public/Ticker)
  └── Alternative.me Market Sentiment (fng)
           │
           ▼
[Concurrent Data Ingestion Pipeline (src/crypto_data.py)]
  ├── Multi-Threaded HTTP Polling (ThreadPoolExecutor)
  ├── Price Normalization & Anomaly Filter
  ├── Real-time Arbitrage Calculation: Spread = Max(P) - Min(P)
  └── Multi-Asset Matrix Engine (8 Liquid Pairs)
           │
     ┌─────┴────────────────────────────────────────┐
     ▼                                              ▼
[Institutional Terminal UI (src/app.py & charts.py)] [5-LLM Consensus Engine (src/llm_engine.py)]
  ├── Cross-Venue Benchmark Table                     ├── Qwen 3.8 27B (Groq)
  ├── OHLC Candlestick + EMA 20/50 + Volume          ├── Allam 2 7B (Groq)
  ├── Micro-Divergence Relative Spread Meter          ├── Gemini 3.6 Flash (Google)
  └── 8-Asset Live Arbitrage Matrix                   ├── Gemini 3.5 Flash-Lite (Google)
                                                      └── Gemini 3.1 Flash-Lite (Google)
```

---

## 🔑 Key Assignment Criteria & Compliance

| Core Assignment Requirement | CryptoPulse 5LLM Implementation | Status |
| :--- | :--- | :--- |
| **1. Multi-Source / Multi-Website Ingestion** | Live, concurrent REST requests to **Binance**, **Coinbase**, and **Kraken**, plus **Alternative.me** sentiment API. Zero simulated data. | ✅ 100% Verified |
| **2. Live / Real-Time Data Visualization** | Full-width interactive OHLC Candlestick charts, Moving Average overlays (EMA 20/50), volume histograms, and micro-spread divergence bar charts. | ✅ 100% Verified |
| **3. 5 LLM Models AI Engine** | Parallel concurrent inference queries across **5 distinct active models** (Qwen 3.8 27B, Allam 2 7B, Gemini 3.6 Flash, Gemini 3.5 Flash-Lite, Gemini 3.1 Flash-Lite) comparing sentiment, risk, and arbitrage verdict. | ✅ 100% Verified |
| **4. Zero Cost / No Credit Cards** | Built entirely with free public endpoints, free-tier Groq API, and free Google AI Studio keys. | ✅ 100% Verified |

---

## 🚀 Setup & Execution Instructions

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Active internet connection for live data feeds

### 1. Clone & Navigate
```bash
git clone <your-repo-url>
cd "Presentation Data Visualization"
```

### 2. Environment Configuration
Create a `.env` file in the root directory (refer to `.env.example`):
```env
GROQ_API_KEY=your_free_groq_key
GEMINI_API_KEY=your_free_gemini_key
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Terminal
```bash
python run.py
# Or directly via streamlit:
streamlit run src/app.py
```
Open your browser at **`http://localhost:8501`**.

---

## 📂 Project Structure
```
Presentation Data Visualization/
├── docs/                                  # Academic presentation guide & project rubric
│   ├── CryptoPulse_Presentation_Guide.md  # Slide-by-slide script & Q&A preparation
│   └── Project_Heading_Ideas.pdf          # Original assignment guideline document
├── src/                                   # Production source code
│   ├── app.py                             # High-density institutional terminal interface
│   ├── charts.py                          # Precision Plotly financial visualizations
│   ├── crypto_data.py                     # Multi-exchange concurrent data pipeline
│   └── llm_engine.py                      # Multi-model parallel AI consensus executor
├── .env                                   # Local protected credentials (git-ignored)
├── .env.example                           # Sample template for configuration
├── .gitignore                             # Prevents keys and caches from being tracked
├── README.md                              # Technical report & documentation
├── requirements.txt                       # Project dependencies
└── run.py                                 # Root execution entrypoint
```
