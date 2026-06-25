"""Telegram message handlers (aiogram 3)."""

from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from ..rag import RAGPipeline

logger = logging.getLogger(__name__)
router = Router()

WELCOME = (
    "👋 Hi! I'm an AI assistant that answers <b>only</b> from my knowledge base.\n\n"
    "Just send me a question. If the answer isn't in my sources, I'll tell you "
    "instead of making things up.\n\n"
    "Commands: /help"
)

HELP = (
    "Send any question in plain language and I'll answer from the indexed "
    "knowledge base, with the sources I used.\n\n"
    "This bot is powered by a Retrieval-Augmented Generation (RAG) pipeline: "
    "your question is embedded, the most relevant chunks are retrieved from a "
    "vector database, and the LLM answers strictly from them."
)


@router.message(CommandStart())
async def on_start(message: Message) -> None:
    await message.answer(WELCOME)


@router.message(Command("help"))
async def on_help(message: Message) -> None:
    await message.answer(HELP)


@router.message(F.text & ~F.text.startswith("/"))
async def on_question(message: Message, pipeline: RAGPipeline) -> None:
    question = (message.text or "").strip()
    if not question:
        return
    await message.bot.send_chat_action(message.chat.id, "typing")
    try:
        result = await pipeline.answer(question)
    except Exception:  # pragma: no cover - surfaced to the user, logged for us
        logger.exception("Failed to answer question")
        await message.answer("⚠️ Something went wrong while answering. Please try again.")
        return

    text = result.text
    if result.sources:
        sources = "\n".join(f"• {s}" for s in result.sources)
        text += f"\n\n<i>Sources:</i>\n{sources}"
    await message.answer(text)
