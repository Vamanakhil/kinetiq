"""Assembly — concat section clips, mux narration audio, embed subtitle track,
extract a thumbnail frame. All via ffmpeg.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from kt_compiler.voice import probe_duration


def _run(*cmd: str) -> None:
    subprocess.run(list(cmd), check=True, capture_output=True)


def _concat_list(parts: list[Path]) -> str:
    return "\n".join(f"file '{p.resolve()}'" for p in parts) + "\n"


def build_ambient_bed(duration: float, workdir: Path) -> Path:
    """A minimal ambient bed: warm filtered brown noise with a slow tremolo.

    Keeps padded sections from feeling like dead air without fighting the voice.
    """
    out = workdir / "bed.wav"
    fade_in = min(1.2, duration / 2)
    fade_out = min(1.2, duration / 2)
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"anoisesrc=color=brown:amplitude=0.3:seed=42:duration={duration:.2f}",
        "-af",
        (
            "highpass=f=90,lowpass=f=1500,tremolo=f=0.12:d=0.35,volume=0.22,"
            f"afade=t=in:st=0:d={fade_in:.2f},"
            f"afade=t=out:st={max(0.0, duration - fade_out):.2f}:d={fade_out:.2f}"
        ),
        "-ar",
        "44100",
        "-ac",
        "1",
        str(out),
    )
    return out


def duck_mix(bed: Path, narration: Path, out: Path) -> None:
    """Mix narration over the bed, ducking the bed while the voice is active."""
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(bed),
        "-i",
        str(narration),
        "-filter_complex",
        (
            "[0:a]asplit=2[bedmix][key];"
            "[bedmix][key]sidechaincompress="
            "threshold=0.02:ratio=10:attack=8:release=400:makeup=1[duck];"
            "[duck][1:a]amix=inputs=2:duration=first:dropout_transition=1,"
            "alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
        ),
        "-map",
        "[a]",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        str(out),
    )


def concat_sections(sections: list[Path], concat_list: Path, out: Path) -> None:
    concat_list.write_text(_concat_list(sections), encoding="utf-8")
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_list),
        "-c",
        "copy",
        str(out),
    )


def concat_audio(tracks: list[Path], workdir: Path, out: Path) -> None:
    """Concat audio segments. WAVs → ADTS AAC (identical params), then concat -c copy."""
    segments: list[Path] = []
    for i, wav in enumerate(tracks):
        seg = workdir / f"seg_{i}.aac"
        _run(
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(wav),
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-f",
            "adts",
            str(seg),
        )
        segments.append(seg)
    concat_list = workdir / "audio.txt"
    concat_list.write_text(_concat_list(segments), encoding="utf-8")
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_list),
        "-c",
        "copy",
        str(out),
    )


def mux(video: Path, audio: Path | None, srt: Path, out: Path) -> float:
    """Mux video + audio, embed SRT as a soft subtitle track. Returns duration."""
    args = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(video),
    ]
    if audio is not None and audio.exists():
        args += ["-i", str(audio)]
    args += [
        "-i",
        str(srt),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0" if audio is not None and audio.exists() else "1:d?",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-c:s",
        "mov_text",
        str(out),
    ]
    _run(*args)
    return probe_duration(out)


def extract_thumbnail(video: Path, out: Path, at_fraction: float = 0.15) -> None:
    dur = probe_duration(video)
    at = max(0.0, dur * at_fraction)
    _run(
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-ss",
        f"{at:.2f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        str(out),
    )
