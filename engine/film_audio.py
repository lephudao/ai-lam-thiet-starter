"""Sound for no-dialogue films: one music bed + timed SFX, mastered to the channel's YouTube spec.

Reuses the studio SFX bank (whoosh, pop, tick, alert, click) and adds two film-only sounds that the
phone story needs: `buzz` (phone vibrating in its box) and `thud` (box set down / heartbeat).
Measured target from style A: music under ~92% of the film, ~13 SFX per minute, no voice.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

try:  # studio: shared SFX bank + sample rate of the TTS pipeline
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "faceless_5_models_demo"))
    from build_5_models_demo import SFX_BANK  # noqa: E402
    from tts_router import TARGET_SR  # noqa: E402
except ImportError:  # starter kit: same sounds, synthesised by engine/sfx_bank.py
    from sfx_bank import SR as TARGET_SR, sfx_bank  # noqa: E402
    SFX_BANK = sfx_bank()

GAIN = {"whoosh": 0.22, "pop": 0.30, "tick": 0.35, "alert": 0.18, "click": 0.40, "buzz": 0.30, "thud": 0.55}


def _buzz(sr: int = TARGET_SR) -> np.ndarray:
    """Two short 150 Hz rasps, like a phone vibrating against wood."""
    t = np.arange(int(0.18 * sr)) / sr
    burst = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.6 * np.hanning(len(t))
    gap = np.zeros(int(0.08 * sr))
    return np.concatenate([burst, gap, burst]).astype(np.float32)


def _thud(sr: int = TARGET_SR) -> np.ndarray:
    t = np.arange(int(0.35 * sr)) / sr
    return (np.sin(2 * np.pi * 70 * t * (1 - 0.4 * t)) * np.exp(-t * 14)).astype(np.float32)


BANK = {**SFX_BANK, "buzz": _buzz(), "thud": _thud()}


def _decode(path: Path, sr: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def mix_film_audio(music: Path | None, events: list[tuple[float, str]], total_s: float, out_wav: Path,
                   music_gain: float = 0.9, fade_out_s: float = 2.5) -> dict:
    """Music bed (trimmed/padded to the film) + SFX → loudness-normalised stereo 48 kHz WAV."""
    sr = TARGET_SR
    n = int(round(total_s * sr))
    bed = _decode(music, sr)[:n] if music and Path(music).exists() else np.zeros(0, np.float32)  # no music file yet: SFX only
    mix = np.zeros(n, np.float32)
    mix[: len(bed)] = bed * music_gain
    fo = int(fade_out_s * sr)
    mix[n - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
    used = 0
    for t, name in events:
        snd = BANK.get(name)
        i0 = int(round(t * sr))
        if snd is None or not 0 <= i0 < n:
            continue
        end = min(n, i0 + len(snd))
        mix[i0:end] += snd[: end - i0] * GAIN.get(name, 0.3)
        used += 1
    raw = out_wav.with_name(out_wav.stem + "_raw.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", str(raw)],
                   input=pcm, check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-16.0:TP=-1.5:LRA=11",
                    "-ar", "48000", "-ac", "2", str(out_wav)], check=True)
    raw.unlink(missing_ok=True)
    return {"sfx_count": used, "sfx_per_min": round(used / total_s * 60, 1), "duration_s": round(total_s, 2)}
