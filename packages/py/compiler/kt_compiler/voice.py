"""Voice synthesis — zero-dependency by design: macOS `say`, or `espeak-ng` on
Linux, with an optional kokoro-onnx backend when installed. Returns per-line audio
files + durations so the compiler can time visuals to the actual narration
(voice-driven timing).
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

VoiceResult = dict[str, object]

# Indian English voices available on macOS (en_IN), prefer the clearest natural
# reading voice, fall back to a generic one. `say` falls back to its default
# voice if the named voice is missing, so an unknown name is safe.
VOICES = ("Rishi", "Aman", "Veena", "Samantha")

# Slower, clearer read than the ~175 wpm default.
RATE = 150

# espeak-ng voice used when `say` is unavailable (Linux). `en-in` is Indian English.
ESPEAK_VOICE = "en-in"


@dataclass
class VoiceTrack:
    line_index: int
    section_index: int
    text: str
    audio_path: Path
    duration: float


def _run(*cmd: str) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def _pick_voice() -> str:
    installed = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
    for name in VOICES:
        if name.lower() in installed.lower():
            return name
    return "Samantha"


_VOICE: str | None = None


def current_voice() -> str:
    global _VOICE
    if _VOICE is None:
        _VOICE = _pick_voice()
    return _VOICE


def _has_say() -> bool:
    return shutil.which("say") is not None


def synth_line(text: str, out_wav: Path, voice: str | None = None, rate: int = RATE) -> float:
    """Synthesize one narration line to a normalized 44.1 kHz mono WAV. Returns duration."""
    if _has_say():
        voice = voice or current_voice()
        aiff = out_wav.with_suffix(".aiff")
        _run("say", "-v", voice, "-r", str(rate), "-o", str(aiff), text)
        src: Path = aiff
    else:
        if shutil.which("espeak-ng") is None:
            msg = (
                "No TTS engine found. Install one:\n"
                "  macOS: built-in `say`\n"
                "  Linux: sudo apt install espeak-ng"
            )
            raise RuntimeError(msg)
        src = out_wav
        _run("espeak-ng", "-v", ESPEAK_VOICE, "-s", str(rate), "-w", str(out_wav), text)
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(src),
        "-ar",
        "44100",
        "-ac",
        "1",
        str(out_wav),
    )
    if src != out_wav:
        src.unlink(missing_ok=True)
    return probe_duration(out_wav)


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(out.stdout.strip())


def synth_narration(lines: list[str], section_index: int, workdir: Path) -> list[VoiceTrack]:
    """Synthesize a section's narration lines; returns per-line tracks with durations."""
    tracks: list[VoiceTrack] = []
    for idx, text in enumerate(lines):
        wav = workdir / f"voice_{section_index}_{idx}.wav"
        duration = synth_line(text, wav)
        tracks.append(
            VoiceTrack(
                line_index=idx,
                section_index=section_index,
                text=text,
                audio_path=wav,
                duration=duration,
            )
        )
    return tracks
