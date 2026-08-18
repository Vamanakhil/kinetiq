# kt-media-worker

TypeScript worker consuming BullMQ jobs and running the media pipeline:

- **`terminal_capture`** — compile a VHS `.tape` to MP4 (deterministic terminal demo)
- **`browser_capture`** — Playwright cinematic shots (open repo → scroll README →
  highlight stats → click demo)
- **`render`** — Remotion composition (from `@kinetiq/motion-engine`) → FFmpeg
  normalization → 9:16 H.264/AAC MP4 per `platform_profile`

```
make media     # bun run src/index.ts
```

Jobs are dispatched by apps/api; the worker picks them up from Redis.