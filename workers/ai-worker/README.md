# kt-ai-worker

Python worker for the AI plane of Kinetiq:

- **LLM routing** (`llm.py`) — local Ollama → Groq → Gemini → OpenRouter free tiers
- **research** — fact packs with provenance (GitHub/HN/Google News RSS/Reddit)
- **script** — formats + acting directions → Content IR
- **voice** — Kokoro (local) → Miso ("real human") tier
- **captions** — faster-whisper word timestamps
- **qa_semantic** — narration↔visual, facts, CTA, hook strength
- **learning** — analytics → content-brain feedback

```
make worker    # uv run --directory workers/ai-worker python -m kt_ai_worker
```

Jobs arrive via Redis/BullMQ from apps/api.