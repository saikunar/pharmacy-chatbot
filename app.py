"""
Pharmacy AI Support Chatbot - Backend
--------------------------------------
A FastAPI backend that powers a customer support chatbot for a medical
shop / pharmacy. Works in two modes:

1. SMART MODE (if OPENAI_API_KEY is set in environment) - uses OpenAI's API
   with the store's knowledge base injected as context, so answers are
   natural-language and can handle follow-up questions.

2. FALLBACK MODE (no API key needed) - uses simple keyword matching against
   the knowledge base. This lets you demo and test the chatbot for free,
   and lets clients try it before you wire up their own OpenAI key.

Author: Built for freelance portfolio / client demos.
"""

import os
import json
import re
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).parent
KB_PATH = BASE_DIR / "data" / "knowledge_base.json"

with open(KB_PATH, "r", encoding="utf-8") as f:
    KB = json.load(f)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
SMART_MODE = bool(OPENAI_API_KEY)

app = FastAPI(title="Pharmacy AI Chatbot")

# Serve the frontend chat widget
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []  # [{"role": "user"/"assistant", "content": "..."}]


class ChatResponse(BaseModel):
    reply: str
    mode: str


# ---------------------------------------------------------------------------
# Knowledge base -> system prompt (used only in SMART MODE)
# ---------------------------------------------------------------------------

def build_system_prompt() -> str:
    store = KB["store_info"]
    policies = KB["policies"]
    products = "\n".join(
        f"- {p['name']} ({p['category']}): {p['price_range']}"
        f"{' [Prescription required]' if p['prescription_needed'] else ''}"
        for p in KB["common_products"]
    )
    return f"""You are a friendly, concise customer support assistant for {store['name']}, a pharmacy.

STORE INFO:
- Timings: {store['timings']}
- Location: {store['location']}
- Delivery: {store['delivery']}
- Payment: {store['payment_methods']}

POLICIES:
- Prescriptions: {policies['prescription_required']}
- Returns: {policies['returns']}
- Generic alternatives: {policies['generic_alternatives']}
- Out of stock items: {policies['out_of_stock']}

COMMON PRODUCTS:
{products}

RULES:
- Keep answers short (2-4 sentences), friendly, and clear.
- Never give medical dosage advice or diagnose symptoms — always recommend
  the customer speak to the in-store pharmacist or a doctor for medical
  questions. You only help with store info, product availability, pricing
  ranges, delivery, and policies.
- If asked something outside this scope, politely redirect to store staff.
"""


# ---------------------------------------------------------------------------
# Fallback (rule-based) responder — no API key needed
# ---------------------------------------------------------------------------

def fallback_reply(message: str) -> str:
    msg = message.lower()

    def contains(*keywords):
        # Word-boundary match so "opened" doesn't false-match "open", etc.
        return any(re.search(r"\b" + re.escape(k) + r"\b", msg) for k in keywords)

    store = KB["store_info"]
    policies = KB["policies"]

    if contains("return", "refund"):
        return policies["returns"]
    if contains("open", "timing", "timings", "hours", "close"):
        return store["timings"]
    if contains("deliver", "delivery"):
        return store["delivery"]
    if contains("prescription", "without doctor"):
        return policies["prescription_required"]
    if contains("generic", "cheaper", "cheap alternative"):
        return policies["generic_alternatives"]
    if contains("out of stock", "not available", "stock"):
        return policies["out_of_stock"]
    if contains("payment", "upi", "cash", "card"):
        return store["payment_methods"]
    if contains("location", "address", "where"):
        return f"We're located at {store['location']}."
    if contains("contact", "phone", "call"):
        return store["contact"]

    for product in KB["common_products"]:
        name_words = product["name"].lower().split()
        if any(w in msg for w in name_words if len(w) > 3):
            note = " (prescription required)" if product["prescription_needed"] else ""
            return (
                f"{product['name']} is available, price range {product['price_range']}"
                f"{note}. Would you like to know about delivery or payment options?"
            )

    return (
        "I can help with store timings, delivery, prescriptions, returns, "
        "or product availability. Could you tell me a bit more about what "
        "you're looking for? For medical advice, our in-store pharmacist "
        "is best placed to help."
    )


# ---------------------------------------------------------------------------
# Smart mode (OpenAI) responder
# ---------------------------------------------------------------------------

def smart_reply(message: str, history: list[dict]) -> str:
    import httpx

    messages = [{"role": "system", "content": build_system_prompt()}]
    messages.extend(history[-10:])  # keep last 10 turns for context
    messages.append({"role": "user", "content": message})

    try:
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o-mini",
                "messages": messages,
                "temperature": 0.4,
                "max_tokens": 200,
            },
            timeout=20.0,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        # Graceful degrade to fallback if the API call fails for any reason
        return fallback_reply(message)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
def serve_widget():
    return FileResponse(str(BASE_DIR / "static" / "index.html"))


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "mode": "smart (OpenAI)" if SMART_MODE else "fallback (rule-based, no API key set)",
        "time": datetime.now().isoformat(),
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    message = req.message.strip()
    if not message:
        return ChatResponse(reply="Please type a message.", mode="fallback")

    if SMART_MODE:
        reply = smart_reply(message, req.history)
        return ChatResponse(reply=reply, mode="smart")
    else:
        reply = fallback_reply(message)
        return ChatResponse(reply=reply, mode="fallback")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
