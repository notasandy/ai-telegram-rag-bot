"""Typed application settings, loaded from environment / .env."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Telegram ---
    bot_token: str = Field(..., description="Token from @BotFather")

    # --- LLM (OpenAI-compatible; works with Groq, OpenAI, OpenRouter, ...) ---
    llm_api_key: str = Field(..., description="API key for the LLM provider")
    llm_base_url: str = Field(
        "https://api.groq.com/openai/v1",
        description="OpenAI-compatible base URL. Swap to OpenAI/OpenRouter/etc.",
    )
    llm_model: str = Field("llama-3.3-70b-versatile", description="Chat model name")

    # --- Embeddings ---
    embedding_model: str = Field("all-MiniLM-L6-v2", description="sentence-transformers model")

    # --- Vector store ---
    qdrant_url: str = Field("http://localhost:6333", description="Qdrant HTTP endpoint")
    qdrant_collection: str = Field("knowledge", description="Collection name")

    # --- Retrieval ---
    top_k: int = Field(5, description="How many chunks to retrieve per question")
    min_score: float = Field(0.25, description="Drop retrieved chunks below this score")

    # --- Data ---
    knowledge_dir: Path = Field(Path("data/knowledge"), description="Folder with .md/.txt sources")


settings = Settings()  # type: ignore[call-arg]
