# @kinetiq/content-ir

Zod schemas + validators for the Content IR — the contract between the AI planning
layer and the deterministic renderers. **Mirror of `packages/py/kinetiq-sdk`.** CI runs a
conformance test against shared fixtures so the two never drift.

```ts
import { parseContentIR } from "@kinetiq/content-ir";
const ir = parseContentIR(json);
```

Spec: `docs/IR-SPEC.md`.