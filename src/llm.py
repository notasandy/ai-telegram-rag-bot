"""Async chat completion against any OpenAI-compatible endpoint.

Defaults to Groq (free, fast). Switch provider by changing LLM_BASE_URL,
LLM_API_KEY and LLM_MODEL — the code does not change. The same call works for
OpenAI and OpenRouter (incl. Anthropic Claude) out of the box.
"""

from __future__ import annotations

from openai import AsyncOpenAI

from .config import settings

_client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


async def complete(system: str, user: str, *, temperature: float = 0.1) -> str:
    resp = await _client.chat.completions.create(
        model=settings.llm_model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return (resp.choices[0].message.content or "").strip()
