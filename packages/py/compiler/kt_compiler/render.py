"""Section renderers → normalized 2160x3840@24 clips, exact duration.

- terminal_demo: deterministic animated terminal (Pillow-drawn typewriter) — runs a
  real, safe usage command and captures its output; tools with curated transcripts
  (uv/zoxide/tmux/fzf/bat) show an authored demo session. Slow, readable pacing.
- cover: branded template intro card.
- cards (explanation / callout / cta / stat / project_card / diagram / browser_shot /
  merits / alternatives): Pillow-rendered PNGs looped with ffmpeg.

Everything is Pillow-drawn so 4K stays crisp; no drawtext dependency.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from kt_sdk.content_ir import Section

# 2160x3840 (2x of the original 1080x1920) — QA accepts both.
SCALE = 2
CANVAS = (2160, 3840)
BG = (11, 15, 20)
FG = (228, 228, 231)
ACCENT = (34, 211, 238)
GREEN = (52, 211, 153)
MUTED = (113, 113, 122)
WARN = (245, 158, 11)
RED = (248, 113, 113)
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_MONO = "/System/Library/Fonts/Menlo.ttc"
FPS = 24

# Curated, non-interactive usage demos — the exact lines a real session would show.
DEMO_TRANSCRIPTS: dict[str, list[str]] = {
    "uv": [
        "Resolved 5 packages in 412ms",
        "Installed 5 packages in 1.24s",
        " + torch==2.6.0",
        " + numpy==2.2.1",
        " + fastapi==0.115.0",
    ],
    "zoxide": [
        "added /Users/vamanakhil/Projects to the database",
        "query result: /Users/vamanakhil/Projects",
    ],
    "tmux": ["dev: 1 windows (created Wed Aug 19 09:00:00 2026) [80x24]"],
    "fzf": ["kinetiq"],
    "bat": [
        "─────┬──────────────────────────────────────",
        "  1  │ torch>=2.0",
        "  2  │ numpy>=1.26",
        "  3  │ fastapi",
        "─────┴──────────────────────────────────────",
    ],
}

REPO_ROOT = Path(__file__).resolve().parents[4]


def _run(*cmd: str) -> None:
    subprocess.run(list(cmd), check=True, capture_output=True)


@dataclass(frozen=True)
class Line:
    text: str
    color: tuple[int, int, int] = FG
    font: str = FONT
    size: int = 64


def render_section(section: Section, outdir: Path, index: int) -> Path:
    """Render a section to a normalized 2160x3840@24 MP4 of exactly its duration."""
    out = outdir / f"section_{index}.mp4"
    if section.type == "terminal_demo":
        _render_terminal_animated(section, outdir, index)
    else:
        _render_card(section, outdir, index)
    return out


# --- animated terminal ---------------------------------------------------------


def _capture_output(command: str, timeout: float = 8.0) -> list[str]:
    """Run a real, safe command and capture stdout; [] on failure/timeout.

    `shell=True` so piped commands (`echo ... | rg quick`) behave; commands come
    from the allowlisted DEMO_COMMANDS map or researcher-verified `binary --help`.
    """
    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(REPO_ROOT),
        )
        out = proc.stdout or ""
    except Exception:
        out = ""
    return [ln.rstrip() for ln in out.splitlines() if ln.strip()][:12]


def _terminal_lines(section: Section) -> tuple[list[str], str]:
    command = section.command or "true"
    tool = command.split()[0] if command.split() else ""
    transcript = DEMO_TRANSCRIPTS.get(tool)
    if transcript:
        return transcript, command
    return _capture_output(command), command


def _draw_terminal_frame(
    path: Path,
    command: str,
    output_lines: list[str],
    typed: int,
    shown: int,
    cursor: bool,
) -> None:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", CANVAS, BG)
    draw = ImageDraw.Draw(img)
    font_prompt = ImageFont.truetype(FONT_MONO, 62)
    font_out = ImageFont.truetype(FONT_MONO, 54)
    font_title = ImageFont.truetype(FONT, 40)
    lh = 78

    # terminal box
    term_w, term_h = 1820, 240 + 160 + max(2, len(output_lines)) * lh + 120
    x0 = (CANVAS[0] - term_w) // 2
    y0 = (CANVAS[1] - term_h) // 2 - 160
    draw.rounded_rectangle(
        (x0, y0, x0 + term_w, y0 + term_h),
        radius=36,
        fill=(16, 20, 28),
        outline=(38, 46, 60),
        width=4,
    )
    # title bar
    draw.rounded_rectangle(
        (x0, y0, x0 + term_w, y0 + 110),
        radius=36,
        fill=(24, 30, 40),
    )
    draw.rectangle((x0, y0 + 55, x0 + term_w, y0 + 110), fill=(24, 30, 40))
    for i, col in enumerate((RED, WARN, GREEN)):
        draw.ellipse((x0 + 56 + i * 72, y0 + 40, x0 + 96 + i * 72, y0 + 80), fill=col)
    draw.text((x0 + 320, y0 + 28), "zsh — Kinetiq demo", font=font_title, fill=MUTED)
    draw.text((x0 + term_w - 420, y0 + 28), "1080p → 4K", font=font_title, fill=MUTED)

    y = y0 + 160
    # prompt + typed command
    draw.text((x0 + 80, y), "$ ", font=font_prompt, fill=ACCENT)
    draw.text(
        (x0 + 80 + draw.textlength("$ ", font=font_prompt), y),
        command[:typed],
        font=font_prompt,
        fill=FG,
    )
    if cursor and typed < len(command):
        cx = x0 + 80 + draw.textlength("$ " + command[:typed], font=font_prompt)
        draw.rectangle((cx, y + 8, cx + 34, y + 66), fill=FG)
    y += lh

    # output
    for i in range(min(shown, len(output_lines))):
        draw.text((x0 + 80, y), output_lines[i], font=font_out, fill=(178, 190, 205))
        y += lh
    if cursor and shown >= len(output_lines) and output_lines:
        cx = x0 + 80 + draw.textlength(output_lines[-1], font=font_out)
        cy = y - lh
        draw.rectangle((cx, cy + 8, cx + 32, cy + 60), fill=ACCENT)

    img.save(path)


def _terminal_state(command: str, output_count: int, t: float) -> tuple[int, int, bool]:
    """Map progress t∈[0,1] → (chars typed, output lines shown, cursor visible)."""
    typing_end = 0.20
    output_end = 0.52
    if t < typing_end:
        typed = int(len(command) * (t / typing_end))
        return typed, 0, t % 0.5 < 0.3
    typed = len(command)
    if t < output_end:
        prog = (t - typing_end) / (output_end - typing_end)
        shown = int(prog * (output_count + 1))
        return typed, shown, True
    return typed, output_count, (t * 4) % 2 < 1


def _render_terminal_animated(section: Section, outdir: Path, index: int) -> None:
    output_lines, command = _terminal_lines(section)
    frames = outdir / f"frames_{index}"
    frames.mkdir(exist_ok=True)
    total = max(8, round(section.duration * FPS))
    for f in range(total):
        typed, shown, cursor = _terminal_state(command, len(output_lines), f / total)
        _draw_terminal_frame(frames / f"f{f:05d}.png", command, output_lines, typed, shown, cursor)
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        str(FPS),
        "-i",
        str(frames / "f%05d.png"),
        "-vf",
        "fps=24,settb=AVTB,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        str(outdir / f"section_{index}.mp4"),
    )
    for png in frames.glob("*.png"):
        png.unlink(missing_ok=True)
    frames.rmdir()


# --- cards ---------------------------------------------------------------------


def _render_card(section: Section, outdir: Path, index: int) -> None:
    kind = section.type
    png = outdir / f"section_{index}.png"
    if kind == "cover":
        _draw_cover(png, section)
    elif kind == "stat":
        _draw_png(
            png,
            [
                Line(section.value or "10x", ACCENT, FONT_BOLD, 320),
                Line(section.label or "", MUTED, FONT, 112),
            ],
        )
    elif kind == "project_card":
        _draw_png(
            png,
            [
                Line("github", MUTED, FONT, 96),
                Line(section.repository or "", FG, FONT_BOLD, 160),
            ],
        )
    elif kind == "browser_shot":
        _draw_png(png, [Line(section.url or "", ACCENT, FONT, 112)])
    elif kind == "diagram":
        _draw_png(
            png,
            [
                Line("HOW IT WORKS", MUTED, FONT, 96),
                Line(section.text or "", FG, FONT_BOLD, 144),
            ],
        )
    elif kind == "cta":
        _draw_png(
            png,
            [
                Line(section.text or "Follow for more.", FG, FONT_BOLD, 144),
                Line(f"FOLLOW -> {(section.target or 'channel').upper()}", ACCENT, FONT, 96),
            ],
        )
    elif kind == "merits":
        _draw_bullet_png(png, section.text or "Why this tool", section.bullets, ACCENT, FG)
    elif kind == "alternatives":
        _draw_bullet_png(png, section.text or "Try these too", section.bullets, FG, ACCENT)
    else:  # explanation / callout
        tone = "warning" if section.tone == "warning" else "tip"
        color = WARN if tone == "warning" else ACCENT
        _draw_png(png, [Line(section.text or "", color, FONT_BOLD, 144)])
    _png_to_video(png, outdir / f"section_{index}.mp4", section.duration)
    png.unlink(missing_ok=True)


def _draw_cover(path: Path, section: Section) -> None:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", CANVAS, BG)
    draw = ImageDraw.Draw(img)
    brand = ImageFont.truetype(FONT_BOLD, 96)
    title_font = ImageFont.truetype(FONT_BOLD, 220)
    tag_font = ImageFont.truetype(FONT, 96)
    meta_font = ImageFont.truetype(FONT, 56)

    # top brand mark
    draw.text((120, 200), "KINETIQ", font=brand, fill=ACCENT)
    draw.rectangle((120, 340, 320, 352), fill=ACCENT)

    # topic title (wrapped, centered)
    title = (section.repository or section.text or "Kinetiq")[:40].upper()
    lines = _wrap(draw, title, title_font, 1960)
    y = 1350
    for ln in lines:
        w = draw.textlength(ln, font=title_font)
        x = (CANVAS[0] - w) // 2
        draw.text((x + 6, y + 6), ln, font=title_font, fill=(0, 0, 0))
        draw.text((x, y), ln, font=title_font, fill=FG)
        y += 264

    # tagline
    tag = (section.text or "")[:60]
    tw = draw.textlength(tag, font=tag_font)
    tx = (CANVAS[0] - tw) // 2
    draw.text((tx, y + 80), tag, font=tag_font, fill=MUTED)

    # footer
    draw.text(
        (120, CANVAS[1] - 200),
        "AI-NATIVE TECHNICAL MEDIA ENGINE  ·  4K",
        font=meta_font,
        fill=MUTED,
    )
    img.save(path)


def _wrap(draw: Any, text: str, font: Any, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [text]


def _draw_png(path: Path, lines: list[Line]) -> None:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", CANVAS, BG)
    draw = ImageDraw.Draw(img)
    y = 1680
    for line in lines:
        font = ImageFont.truetype(line.font, line.size)
        bbox = draw.textbbox((0, 0), line.text, font=font)
        w = bbox[2] - bbox[0]
        x = (CANVAS[0] - w) // 2
        draw.text((x + 4, y + 4), line.text, font=font, fill=(0, 0, 0))
        draw.text((x, y), line.text, font=font, fill=line.color)
        y += line.size + 48
    img.save(path)


def _draw_bullet_png(
    path: Path,
    header: str,
    bullets: list[str],
    header_color: tuple[int, int, int],
    bullet_color: tuple[int, int, int],
) -> None:
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", CANVAS, BG)
    draw = ImageDraw.Draw(img)
    font_header = ImageFont.truetype(FONT_BOLD, 168)
    font = ImageFont.truetype(FONT, 116)
    y = 1280
    header_w = draw.textlength(header, font=font_header)
    x = (CANVAS[0] - header_w) // 2
    draw.text((x + 4, y + 4), header, font=font_header, fill=(0, 0, 0))
    draw.text((x, y), header, font=font_header, fill=header_color)
    y += 320
    for bullet in bullets:
        for part in _wrap(draw, f"- {bullet}", font, 1760):
            w = draw.textlength(part, font=font)
            x = (CANVAS[0] - w) // 2
            draw.text((x + 4, y + 4), part, font=font, fill=(0, 0, 0))
            draw.text((x, y), part, font=font, fill=bullet_color)
            y += 160
        y += 56
    img.save(path)


def _png_to_video(png: Path, out: Path, duration: float) -> None:
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-loop",
        "1",
        "-framerate",
        str(FPS),
        "-i",
        str(png),
        "-t",
        f"{duration:.2f}",
        "-vf",
        f"fps={FPS},settb=AVTB,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        str(out),
    )
