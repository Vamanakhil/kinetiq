"""Connector + capability matrix.

Publishing is NOT "one API call publishes everywhere". Each platform connector
declares its capabilities; the scheduler respects them.

Note (2026): YouTube unverified API uploads are private-only until API audit;
TikTok cautions against logo/watermark overlays in posting integrations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Platform = Literal["youtube", "instagram", "tiktok", "linkedin", "x"]


@dataclass(frozen=True)
class PlatformCapabilities:
    platform: Platform
    upload: bool
    schedule: bool
    draft: bool
    analytics: bool
    watermark_allowed: bool = True
    gate: str = ""


CAPABILITIES: dict[Platform, PlatformCapabilities] = {
    "youtube": PlatformCapabilities(
        "youtube",
        upload=True,
        schedule=True,
        draft=False,
        analytics=True,
        gate="API audit → private-only until approved",
    ),
    "instagram": PlatformCapabilities(
        "instagram",
        upload=True,
        schedule=True,
        draft=True,
        analytics=True,
        gate="Professional account required",
    ),
    "tiktok": PlatformCapabilities(
        "tiktok",
        upload=True,
        schedule=False,
        draft=True,
        analytics=True,
        watermark_allowed=False,
        gate="audit / authz; branding cautions",
    ),
    "linkedin": PlatformCapabilities(
        "linkedin",
        upload=False,
        schedule=False,
        draft=False,
        analytics=False,
        gate="not implemented",
    ),
    "x": PlatformCapabilities(
        "x", upload=False, schedule=False, draft=False, analytics=False, gate="not implemented"
    ),
}


def capabilities(platform: Platform) -> PlatformCapabilities:
    return CAPABILITIES[platform]
