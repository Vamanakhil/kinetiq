# kt-content-brain

Topic discovery (GitHub, HN, Google News RSS, Reddit) + content scoring
(`novelty + usefulness + visual + relevance + discussion + trend + demand − saturation`).

## Scoring

```python
from kt_content_brain import ContentScore, content_score

score = content_score(
    ContentScore(
        novelty=8,
        usefulness=9,
        visual_demonstrability=9,
        audience_relevance=8,
        discussion_potential=7,
        trend_relevance=8,
        search_demand=8,
        saturation=4,
    )
)
print(score)  # 53.0
```

Discovery providers and scoring threshold live behind the PRD's Content Brain spec
(`docs/PRD.md` §7.1).