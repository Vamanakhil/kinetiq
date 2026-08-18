"""Content scoring engine.

score = novelty + usefulness + visual_demonstrability + audience_relevance
      + discussion_potential + trend_relevance + search_demand - saturation

Each dimension is 0-10 (float). Override with weights via `ContentScoreWeights`.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ContentScoreWeights:
    novelty: float = 1.0
    usefulness: float = 1.0
    visual_demonstrability: float = 1.0
    audience_relevance: float = 1.0
    discussion_potential: float = 1.0
    trend_relevance: float = 1.0
    search_demand: float = 1.0
    saturation: float = 1.0


@dataclass(frozen=True)
class ContentScore:
    novelty: float
    usefulness: float
    visual_demonstrability: float
    audience_relevance: float
    discussion_potential: float
    trend_relevance: float
    search_demand: float
    saturation: float
    total: float = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "total", self.compute())

    def compute(self) -> float:
        return (
            self.novelty
            + self.usefulness
            + self.visual_demonstrability
            + self.audience_relevance
            + self.discussion_potential
            + self.trend_relevance
            + self.search_demand
            - self.saturation
        )


def content_score(dimensions: ContentScore, weights: ContentScoreWeights | None = None) -> float:
    """Weighted content score. `total` on `ContentScore` is the unweighted sum."""
    w = weights or ContentScoreWeights()
    return (
        dimensions.novelty * w.novelty
        + dimensions.usefulness * w.usefulness
        + dimensions.visual_demonstrability * w.visual_demonstrability
        + dimensions.audience_relevance * w.audience_relevance
        + dimensions.discussion_potential * w.discussion_potential
        + dimensions.trend_relevance * w.trend_relevance
        + dimensions.search_demand * w.search_demand
        - dimensions.saturation * w.saturation
    )
