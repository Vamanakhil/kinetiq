# kt-sdk

Core models, Content IR types (Pydantic), settings, and crypto helpers for Kinetiq.
This is the Python mirror of `packages/ts/content-ir` — keep the two in parity.

## Content IR

```python
from kt_sdk import ContentIR

ir = ContentIR.model_validate_json(json_bytes)
assert ir.duration > 0
```

Full schema: `docs/IR-SPEC.md`.