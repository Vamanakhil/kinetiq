"""kt-compile CLI — compile a topic into a rendered video, fully offline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from kt_compiler.pipeline import compile_topic


def main() -> None:
    parser = argparse.ArgumentParser(prog="kt-compile", description="Kinetiq Compiler")
    parser.add_argument("topic", help="topic / project / tool to compile")
    parser.add_argument(
        "--format",
        choices=["terminal_trick", "open_source_radar", "under_the_hood", "build_log"],
        default="terminal_trick",
    )
    parser.add_argument("--audience", default="linux-developers")
    parser.add_argument("--duration", type=float, default=30.0)
    parser.add_argument(
        "--no-enrich",
        action="store_true",
        help="skip live GitHub/HN/news research and compile fully offline",
    )
    parser.add_argument(
        "--source",
        action="append",
        default=[],
        metavar="URL",
        help="user-provided repo/article/website URL to research; repeatable",
    )
    parser.add_argument("--out", default="output")
    args = parser.parse_args()

    outdir = Path(args.out) / _slug(args.topic)
    print(f"compiling '{args.topic}' ({args.format}) -> {outdir}")

    result = compile_topic(
        args.topic,
        outdir,
        format_slug=args.format,
        audience=args.audience,
        target_duration=args.duration,
        enrich=not args.no_enrich,
        sources=tuple(args.source),
        progress=lambda stage: print(f"  [{stage}]"),
    )

    print(f"\nvideo:     {result.video}")
    print(f"thumbnail: {result.thumbnail}")
    print(f"captions:  {result.captions_path}")
    if result.research and result.research.sources:
        r = result.research
        print(
            f"research:  {len(r.sources)} sources | "
            f"repo={r.repo.name if r.repo else '-'} "
            f"stars={r.repo.stars if r.repo else 0} "
            f"verified={','.join(r.verified_commands) or '-'}"
        )
    print(f"report:    {json.dumps(result.report['qa'], indent=2)}")


def _slug(topic: str) -> str:
    keep = "".join(c if c.isalnum() or c in "._-" else "-" for c in topic).lower()
    return keep.strip("-_") or "topic"


if __name__ == "__main__":
    main()
