# kt-research

Evidence-backed fact packs with per-claim provenance.

```python
from kt_research import FactPack, Source

pack = FactPack(id="factpack/idea-042", project="zoxide", github="ajeetdsouza/zoxide")
pack.add_fact(
    "zoxide learns your most-used directories.",
    Source(kind="github", url="https://github.com/ajeetdsouza/zoxide", title="README"),
)
```

Commands destined for VHS demos are appended to `verified_commands` and dry-run in a
sandbox before render (PRD §7.2).