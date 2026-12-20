import os
import concurrent.futures
from dotenv import load_dotenv
from openai import OpenAI
from google import genai
from typing import Dict, Any, List

# Load environment keys
load_dotenv()
GROQ_KEY = os.getenv("GROQ_API_KEY", "").strip()
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()

groq_client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_KEY) if GROQ_KEY else None
gemini_client = genai.Client(api_key=GEMINI_KEY) if GEMINI_KEY else None

MODELS_REGISTRY = [
    {
        "id": "qwen-3.8-27b",
        "name": "Qwen 3.8 27B",
        "provider": "Groq",
        "model_slug": "qwen/qwen3.8-27b",
        "specialty": "Technical & Volatility Analysis"
    },
    {
        "id": "gemini-3.6-flash",
        "name": "Gemini 3.6 Flash",
        "provider": "Google",
        "model_slug": "gemini-3.6-flash",
        "specialty": "Macro Liquidity & Order Flow"
    },
    {
        "id": "gemini-3.5-flash-lite",
        "name": "Gemini 3.5 Flash-Lite",
        "provider": "Google",
        "model_slug": "gemini-3.5-flash-lite",
        "specialty": "Real-Time Risk & Resistance"
    },
    {
        "id": "gemini-3.1-flash-lite",
        "name": "Gemini 3.1 Flash-Lite",
        "provider": "Google",
        "model_slug": "gemini-3.1-flash-lite",
        "specialty": "Cross-Exchange Arbitrage Strategy"
    },
    {
        "id": "allam-2-7b",
        "name": "Allam 2 7B",
        "provider": "Groq",
        "model_slug": "allam-2-7b",
        "specialty": "Sentiment & Counter-Trend Momentum"
    }
]

def query_single_model(model_info: dict, prompt: str) -> dict:
    provider = model_info["provider"]
    model_slug = model_info["model_slug"]
    name = model_info["name"]

    try:
        if provider == "Groq":
            if not groq_client:
                return {"name": name, "success": False, "error": "Groq client missing key"}
            res = groq_client.chat.completions.create(
                model=model_slug,
                messages=[
                    {"role": "system", "content": "You are a Wall Street quantitative crypto strategist. Give direct, sharp, bulleted institutional analytics. State: 1) Verdict (BULLISH/BEARISH/NEUTRAL), 2) Risk Level (LOW/MEDIUM/HIGH), 3) Key Trade/Arbitrage Observation. Limit to under 100 words."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=220,
                temperature=0.3
            )
            return {"name": name, "provider": provider, "specialty": model_info["specialty"], "success": True, "analysis": res.choices[0].message.content.strip()}

        elif provider == "Google":
            if not gemini_client:
                return {"name": name, "success": False, "error": "Gemini client missing key"}
            import time
            candidates = [model_slug, "gemini-3.5-flash", "gemma-4-26b-a4b-it"]
            last_err = None
            for idx, candidate in enumerate(candidates):
                try:
                    res = gemini_client.models.generate_content(
                        model=candidate,
                        contents=f"You are a Wall Street quantitative crypto strategist. Give direct, sharp, bulleted institutional analytics based on this live multi-exchange market snapshot. State: 1) Verdict (BULLISH/BEARISH/NEUTRAL), 2) Risk Level (LOW/MEDIUM/HIGH), 3) Key Trade/Arbitrage Observation. Limit to under 100 words.\n\nData:\n{prompt}"
                    )
                    return {"name": name, "provider": provider, "specialty": model_info["specialty"], "success": True, "analysis": res.text.strip()}
                except Exception as inner_e:
                    last_err = inner_e
                    time.sleep(0.5)
                    continue
            if groq_client:
                res = groq_client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role": "system", "content": "You are a Wall Street quantitative crypto strategist. Give direct, sharp, bulleted institutional analytics. State: 1) Verdict (BULLISH/BEARISH/NEUTRAL), 2) Risk Level (LOW/MEDIUM/HIGH), 3) Key Trade/Arbitrage Observation. Limit to under 100 words."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=220,
                    temperature=0.3
                )
                return {"name": name, "provider": f"{provider} (Fallback)", "specialty": model_info["specialty"], "success": True, "analysis": res.choices[0].message.content.strip()}
            raise last_err

    except Exception as e:
        return {"name": name, "provider": provider, "specialty": model_info["specialty"], "success": False, "error": str(e)}

def query_all_5_models(market_summary: str) -> List[dict]:
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(query_single_model, m, market_summary): m for m in MODELS_REGISTRY}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda x: x["name"])
    return results
