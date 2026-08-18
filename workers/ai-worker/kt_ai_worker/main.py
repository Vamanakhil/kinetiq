"""AI worker entrypoint — consumes BullMQ jobs via Redis."""

from __future__ import annotations

import json

import redis

from kt_ai_worker.llm import LLMRouter

QUEUES = ("research", "script", "voice", "captions", "qa_semantic", "learning")


def poll(conn: redis.Redis, router: LLMRouter) -> None:
    print("ai-worker: listening on research, script, voice, captions, qa_semantic, learning")
    while True:
        for queue in QUEUES:
            item = conn.blpop(queue, timeout=1)
            if item is None:
                continue
            _, payload = item
            job = json.loads(payload)
            print(f"[ai-worker] {queue}: {job.get('kind')} content={job.get('content_id')}")
            # Phase 2+: dispatch to content-brain / research / script-engine / voice / qa
            del router  # Phase 2+: router used for LLM fallback chain


def main() -> None:
    conn = redis.Redis.from_url("redis://localhost:6379")
    poll(conn, LLMRouter())


if __name__ == "__main__":
    main()
