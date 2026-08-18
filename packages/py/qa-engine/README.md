# kt-qa-engine

Technical QA (resolution/FPS/duration/codec/audio/clipping/black frames/missing assets/
caption overflow/safe zones/file size) + voice budget QA. Semantic QA runs in ai-worker
against the LLM router. Gate: `generated → ai_qa → human_review → approved`. (PRD §7.10)