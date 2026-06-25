# 🤖 AI Telegram RAG Bot

> A Telegram bot that answers questions **from your own data** — docs, FAQs, or
> video transcripts — and cites its sources. No hallucinations, no "as an AI
> language model", just grounded answers from a knowledge base you control.

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0.svg)](https://docs.aiogram.dev)
[![Qdrant](https://img.shields.io/badge/Qdrant-vector%20db-red.svg)](https://qdrant.tech)
[![LLM](https://img.shields.io/badge/LLM-OpenAI--compatible-orange.svg)](https://console.groq.com)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen.svg)](.github/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 💡 What it does

Point it at a folder of your documents, run one command to index them, and you
get a Telegram bot that:

- **Answers only from your content** — Retrieval-Augmented Generation (RAG)
  retrieves the most relevant passages and the LLM answers strictly from them.
- **Cites its sources** — every answer lists the files it used.
- **Says "I don't know"** instead of making things up when the answer isn't in
  the knowledge base.
- **Speaks the user's language** — replies in whatever language the question
  was asked.

This is the exact pattern behind "a bot trained on our FAQ / our docs / our
YouTube videos."

## 🏗️ How it works

```mermaid
flowchart LR
    U([User in Telegram]) -->|question| BOT[aiogram bot]
    BOT -->|embed| EMB[sentence-transformers]
    EMB -->|vector| QD[(Qdrant)]
    QD -->|top-k chunks| BOT
    BOT -->|context + question| LLM[LLM<br/>Groq / OpenAI / Claude]
    LLM -->|grounded answer| BOT
    BOT -->|answer + sources| U

    subgraph Ingest [One-time indexing]
        D[Your .md / .txt docs] --> C[Header-aware chunker]
        C --> E[Embedder] --> QD
    end
```

1. **Ingest** — your documents are split into smart, header-aware chunks,
   embedded with `all-MiniLM-L6-v2`, and stored in Qdrant.
2. **Ask** — a user's question is embedded, the top-k most similar chunks are
   retrieved, and the LLM answers **only** from them.
3. **Answer** — the reply comes back with the list of source files used.

## 🛠️ Tech stack

| Layer | Choice |
|-------|--------|
| Bot framework | [aiogram 3](https://docs.aiogram.dev) (async) |
| Vector store | [Qdrant](https://qdrant.tech) |
| Embeddings | `sentence-transformers` · `all-MiniLM-L6-v2` |
| LLM | Any OpenAI-compatible API — Groq (default), OpenAI, or Claude via OpenRouter |
| Config | `pydantic-settings` |
| Deploy | Docker Compose (Qdrant + ingest + bot) |

The LLM layer is provider-agnostic: switch between Groq, OpenAI and Claude by
changing three environment variables — no code changes.

## 🚀 Quick start

### 1. Prerequisites
- Python 3.11+
- Docker (for Qdrant)
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- A free LLM key from [Groq](https://console.groq.com/keys) (or OpenAI/OpenRouter)

### 2. Setup
```bash
git clone https://github.com/notasandy/ai-telegram-rag-bot.git
cd ai-telegram-rag-bot

cp .env.example .env      # fill in BOT_TOKEN and LLM_API_KEY
pip install -e .
```

### 3. Add your knowledge
Drop your `.md` / `.txt` files into `data/knowledge/` (a sample is included).

### 4. Run
```bash
docker compose up -d qdrant   # start the vector DB
python -m scripts.ingest      # index your documents
python -m src.bot.main        # start the bot
```

Now message your bot in Telegram and ask a question about your content.

### Or run everything in Docker
```bash
docker compose up --build     # qdrant + ingest + bot, all wired together
```

## ⚙️ Configuration

All settings live in `.env` (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `BOT_TOKEN` | — | Telegram token from @BotFather |
| `LLM_API_KEY` | — | Key for your LLM provider |
| `LLM_BASE_URL` | Groq | OpenAI-compatible endpoint |
| `LLM_MODEL` | `llama-3.3-70b-versatile` | Chat model |
| `TOP_K` | `5` | Chunks retrieved per question |
| `MIN_SCORE` | `0.25` | Drop weak matches below this score |

**Use OpenAI instead:** `LLM_BASE_URL=https://api.openai.com/v1`, `LLM_MODEL=gpt-4o-mini`
**Use Claude (via OpenRouter):** `LLM_BASE_URL=https://openrouter.ai/api/v1`, `LLM_MODEL=anthropic/claude-3.5-sonnet`

## 🧪 Tests
```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## 💼 Need a bot like this for your business?

I build custom AI chatbots and LLM integrations — bots trained on your own
data (docs, FAQs, video transcripts), Claude/GPT integrations, and Telegram &
API backends.

📩 **notasandy@proton.me** · [GitHub](https://github.com/notasandy)

## 📄 License

MIT — see [LICENSE](LICENSE).
