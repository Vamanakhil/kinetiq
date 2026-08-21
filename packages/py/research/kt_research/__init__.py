"""Research engine — evidence-backed fact packs with full provenance."""

from kt_research.fact_pack import Fact, FactPack, Source
from kt_research.researcher import (
    Alternative,
    Document,
    HnStory,
    NewsItem,
    RepoInfo,
    ResearchResult,
    research_topic,
)

__all__ = [
    "Alternative",
    "Document",
    "Fact",
    "FactPack",
    "HnStory",
    "NewsItem",
    "RepoInfo",
    "ResearchResult",
    "Source",
    "research_topic",
]
__version__ = "0.1.0"
