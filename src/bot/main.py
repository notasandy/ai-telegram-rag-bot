"""Bot entry point — long-polling aiogram app."""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from ..config import settings
from ..rag import RAGPipeline
from .handlers import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("bot")


async def main() -> None:
    pipeline = RAGPipeline()
    if not pipeline.store.is_ready():
        logger.warning(
            "Knowledge collection '%s' not found. Run `python -m scripts.ingest` first.",
            settings.qdrant_collection,
        )

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(router)

    logger.info("Bot starting (model=%s, top_k=%d)", settings.llm_model, settings.top_k)
    # `pipeline` is injected into handlers that declare it as an argument.
    await dp.start_polling(bot, pipeline=pipeline)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped")
