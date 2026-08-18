# Content IR Specification

Version: **1.0 (draft)** · Owner: `packages/ts/content-ir` (Zod) & `packages/py/kinetiq-sdk`

The Content IR is the contract between the AI planning layer and the deterministic
renderers. It is JSON. It is versioned. Breaking changes bump `MAJOR` (SemVer) and
require an RFC (see `GOVERNANCE.md`).

## 1. Top-level document

```ts
interface ContentIR {
  schemaVersion: "1.0";
  id: string;               // content_idea id (provenance root)
  topic: string;
  audience: Audience;
  duration: number;         // target seconds
  hook: Hook;
  sections: Section[];
  voice: VoiceDirective;
  visual: VisualDirective;
  factRefs: string[];       // resolve to research fact packs
  meta: Record<string, unknown>;
}
```

## 2. Hook

```ts
interface Hook {
  text: string;             // the first line a viewer reads/hears
  style: "question" | "stat" | "paradox" | "command" | "stakes";
}
```

## 3. Section

Discriminated union on `type`:

| `type` | Fields (required) | Renderer |
|---|---|---|
| `terminal_demo` | `command`, `duration`, `options?: { typingSpeed, theme, prelude }` | VHS |
| `explanation` | `text` | Motion graphics / caption overlay |
| `project_card` | `repository` (owner/name) | Remotion `<ProjectCard/>` |
| `browser_shot` | `url`, `action` (open/scroll/click/highlight), `duration` | Playwright |
| `diagram` | `kind` (system/flow/architecture), `nodes[]`, `edges[]` | Remotion `<Diagram/>` |
| `stat` | `value`, `label`, `source` | Remotion `<Stat/>` |
| `callout` | `text`, `tone` (tip/warning/note) | Remotion `<Callout/>` |
| `cta` | `text`, `target` (channel/subscribe/link) | Remotion `<CTA/>` |

Rules:

- Section `duration`s must sum to `duration ± 5%`.
- A `terminal_demo` must reference an entry in the fact pack's `verified_commands` or be
  marked `unverified: true` (QA must then gate it).
- Every section may carry `voice?: Line[]` (see §4) overriding the top-level voice.

## 4. Voice directive & acting directions

```ts
interface VoiceDirective {
  style: "confident_technical" | "curious" | "calm" | "story";
  pace: number;             // 0.8 – 1.3
  provider: "auto" | "kokoro" | "miso" | "fish" | "elevenlabs";
  voiceId?: string;         // canonical narrator id
}

interface Line {
  text: string;
  delivery?: {
    energy: number;         // 0 – 1
    pauseAfter: number;     // seconds
    emphasis?: string[];    // words or phrases to stress
  };
}
```

Providers map `delivery` best-effort (Miso emotion controls, Kokoro SSML); unsupported
controls degrade without failing the render (warn in QA).

## 5. Visual directive

```ts
interface VisualDirective {
  theme: string;                    // BrandProfile terminal/theme key
  captionStyle: "kinetiq_captions_v1";
  changeCadence: number;            // seconds between visual changes (≤ 3 for shorts)
  transitions: "cut" | "fade" | "slide";  // limited vocabulary, brand-consistent
  platformProfile: "master" | "youtube" | "instagram" | "tiktok";
}
```

`platformProfile` drives watermark/logo/safe-zone treatment (e.g., TikTok excludes
overlay branding per platform guidelines).

## 6. Example (complete)

```json
{
  "schemaVersion": "1.0",
  "id": "idea_042",
  "topic": "zoxide",
  "audience": "linux-developers",
  "duration": 40,
  "hook": { "text": "Still typing cd everywhere?", "style": "question" },
  "sections": [
    { "type": "terminal_demo", "command": "z foo", "duration": 9 },
    { "type": "explanation", "text": "zoxide learns your most-used directories and jumps there instantly." },
    { "type": "browser_shot", "url": "https://github.com/ajeetdsouza/zoxide", "action": "scroll_readme", "duration": 8 },
    { "type": "project_card", "repository": "ajeetdsouza/zoxide" },
    { "type": "cta", "text": "Stop typing cd. Follow for more Linux speedups.", "target": "channel" }
  ],
  "voice": { "style": "confident_technical", "pace": 1.05, "provider": "auto" },
  "visual": { "theme": "kinetiq_terminal_v1", "captionStyle": "kinetiq_captions_v1", "changeCadence": 2.6, "transitions": "cut", "platformProfile": "master" },
  "factRefs": ["factpack/idea-042#description", "factpack/idea-042#installation"],
  "meta": { "format": "open_source_radar", "score": 91 }
}
```

## 7. Validation

- `packages/ts/content-ir` provides Zod schemas; `packages/py/kinetiq-sdk` provides
  Pydantic models. Both implement the same shape — **do not let them drift** (a conformance
  test in CI enforces parity on fixtures).
- Fixtures live in `tests/fixtures/ir/*.json` (valid + intentionally-invalid cases).

## 8. Migration policy

- Additive fields: `MINOR`.
- Renames/removals/semantic changes: `MAJOR` + RFC + migration adapter in
  `packages/ts/content-ir/migrations/`.