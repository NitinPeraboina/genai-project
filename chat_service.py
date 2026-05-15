import os

from dotenv import load_dotenv
from openai import OpenAI

from data.faqs import COLLEGE_INFO
from faq_search import (
    build_context_from_faqs,
    generate_local_answer,
    search_faqs,
)

load_dotenv()

_groq_client = None

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

ENV_KEY_NAMES = (
    "GROQ_API_KEY",
    "groc_api_key",
    "groq_api_key",
    "GROC_API_KEY",
)


def _get_secret(name: str) -> str | None:
    try:
        import streamlit as st

        if hasattr(st, "secrets") and name in st.secrets:
            value = str(st.secrets[name]).strip()
            if value and "your_" not in value.lower():
                return value
    except Exception:
        pass
    return None


def _get_groq_key() -> str | None:
    for name in ENV_KEY_NAMES:
        value = _get_secret(name) or os.environ.get(name, "").strip()
        if value and value not in ("your_groq_api_key_here", "your_openai_api_key_here"):
            return value
    return None


def _get_groq_client() -> OpenAI | None:
    global _groq_client
    key = _get_groq_key()
    if not key:
        return None
    if _groq_client is None:
        _groq_client = OpenAI(api_key=key, base_url=GROQ_BASE_URL)
    return _groq_client


def _system_prompt() -> str:
    contact = COLLEGE_INFO["contact"]
    return f"""You are a friendly, accurate AI assistant for {COLLEGE_INFO['name']}, a college FAQ chatbot.

Rules:
- Answer ONLY using the FAQ context provided below. Do not invent policies, dates, or fees.
- If the context does not contain enough information, say so politely and suggest contacting {contact['admissions']} or {contact['phone']}.
- Be concise, warm, and helpful. Use short paragraphs or bullet points when listing multiple items.
- Never claim to be a human staff member. You are an AI assistant.
- If the user greets you or asks what you can do, briefly explain you help with admissions, academics, financial aid, and campus life questions."""


def chat(message: str, history: list[dict] | None = None) -> dict:
    trimmed = (message or "").strip()
    if not trimmed:
        raise ValueError("Message cannot be empty")

    history = history or []
    relevant_faqs = search_faqs(trimmed, limit=5)
    context = build_context_from_faqs(relevant_faqs)
    client = _get_groq_client()

    if client is None:
        return generate_local_answer(trimmed, relevant_faqs)

    recent_history = [
        {
            "role": "assistant" if m.get("role") == "assistant" else "user",
            "content": m["content"],
        }
        for m in history[-6:]
    ]

    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            temperature=0.4,
            max_tokens=600,
            messages=[
                {
                    "role": "system",
                    "content": f"{_system_prompt()}\n\n--- FAQ KNOWLEDGE BASE ---\n{context}",
                },
                *recent_history,
                {"role": "user", "content": trimmed},
            ],
        )
        answer = (completion.choices[0].message.content or "").strip()
        if not answer:
            return generate_local_answer(trimmed, relevant_faqs)

        return {
            "answer": answer,
            "sources": [
                {"id": f["id"], "question": f["question"], "category": f["category"]}
                for f in relevant_faqs
            ],
            "mode": "ai",
        }
    except Exception:
        return generate_local_answer(trimmed, relevant_faqs)


def is_ai_enabled() -> bool:
    return _get_groq_client() is not None


def get_ai_provider() -> str:
    return "Groq" if is_ai_enabled() else "FAQ"
