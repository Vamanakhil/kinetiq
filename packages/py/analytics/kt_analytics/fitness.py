"""Content fitness scoring.

fitness = retention*R + share_rate*S + save_rate*V + follower_conversion*F
        + comment_quality*C   (weighted, 0-1)

Weights are configurable; defaults reward retention and saves/shares over raw views.
The analytics brain uses fitness + metadata to answer "why did this work?".
"""

from __future__ import annotations

from dataclasses import dataclass

EPSILON = 1e-6


@dataclass(frozen=True)
class VideoMetrics:
    video_id: str
    platform: str
    views: int = 0
    impressions: int = 0
    watch_time_s: float = 0.0
    duration_s: float = 1.0
    completion_rate: float = 0.0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    followers_gained: int = 0


@dataclass(frozen=True)
class FitnessWeights:
    retention: float = 0.35
    share_rate: float = 0.2
    save_rate: float = 0.2
    follower_conversion: float = 0.15
    comment_quality: float = 0.1


def content_fitness(m: VideoMetrics, w: FitnessWeights | None = None) -> float:
    w = w or FitnessWeights()
    retention = max(0.0, min(1.0, m.completion_rate))
    share_rate = min(1.0, m.shares / (m.views + EPSILON))
    save_rate = min(1.0, m.saves / (m.views + EPSILON))
    follower_conversion = min(1.0, m.followers_gained / (m.views + EPSILON))
    comment_quality = min(1.0, m.comments / (m.views + EPSILON))
    return (
        retention * w.retention
        + share_rate * w.share_rate
        + save_rate * w.save_rate
        + follower_conversion * w.follower_conversion
        + comment_quality * w.comment_quality
    )
