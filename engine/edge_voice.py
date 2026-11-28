"""Free Vietnamese voice (Microsoft Edge TTS) + audio-first timing for a motion_composer script.

Every line is spoken and measured BEFORE any picture is timed, so each shot lasts exactly as long as its
sentence. Used by tap-04 (lam_video.py); tap-01 and tap-03 keep their own copies of these helpers.
"""

from __future__ import annotations

import asyncio
import hashlib
import re
import subprocess
import time
import wave
from pathlib import Path

import numpy as np

from host_rig import extract_lip_sync_events
from sfx_bank import SR

LEAD_S = 0.06  # silence before each sentence


TTS_ATTEMPTS = 12


def tts_edge(text: str, voice: str, rate: str, dst_wav: Path, log=print) -> None:
    import edge_tts  # pip install edge-tts

    mp3 = dst_wav.with_suffix(".mp3")
    # The free Edge service often answers "NoAudioReceived" for a sentence it reads fine a few seconds later
    # (measured 2026-11-26: the same sentence failed 3 times in a row, then worked). Retry with capped backoff.
    for attempt in range(1, TTS_ATTEMPTS + 1):
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(mp3)))
            break
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == TTS_ATTEMPTS:
                raise SystemExit(f"Dịch vụ giọng đọc Edge không trả tiếng sau {TTS_ATTEMPTS} lần. Chờ vài phút rồi chạy lại: "
                                 "các câu đã đọc xong được giữ trong .cache/ nên không mất công.")
            log(f"    Edge chưa trả tiếng, thử lại ({attempt}/{TTS_ATTEMPTS - 1})…")
            time.sleep(min(2.0 * attempt, 8.0))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(dst_wav)], check=True)
    mp3.unlink(missing_ok=True)


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32767.0


def write_wav(path: Path, x: np.ndarray) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def trim_silence(x: np.ndarray, thresh: float = 0.02, keep_s: float = 0.04) -> tuple[np.ndarray, float]:
    """Cut leading/trailing silence; also return how many seconds were cut at the head."""
    win = int(0.02 * SR)
    if len(x) < win * 4:
        return x, 0.0
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    loud = np.where(rms > thresh)[0]
    if len(loud) == 0:
        return x, 0.0
    i0, i1 = max(0, loud[0] - int(keep_s * SR)), min(len(x), loud[-1] + int(keep_s * SR))
    return x[i0:i1], i0 / SR


def fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def spoken_text(text: str, pron: dict[str, str]) -> str:
    """Apply the pronunciation dictionary, longest key first ("Edge-TTS" before "TTS")."""
    for k in sorted(pron, key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", pron[k], text)
    return text


def voice_shots(shots: list[dict], voice_cfg: dict, cache: Path, log=print) -> tuple[list[dict], np.ndarray, str]:
    """Speak every shot (cached by provider + voice + text), measure it and return (timed shots, voice track, .srt text).

    voice.yaml `tts.provider`: "edge" (default, free, no key) or "gemini" (needs GEMINI_API_KEY, see gemini_voice.py).
    """
    cache.mkdir(parents=True, exist_ok=True)
    pron = voice_cfg.get("pronunciation_dictionary") or {}
    tts = voice_cfg.get("tts") or {}
    provider = str(tts.get("provider", "edge")).lower()
    if provider == "gemini":
        from gemini_voice import load_key, tts_gemini
        voice, rate = tts.get("gemini_voice", "Aoede"), tts.get("style", "")  # `rate` doubles as the cache tag
        key = load_key([cache.parent.parent, cache.parent.parent.parent])  # episode folder, then kit root
    else:
        voice, rate = tts.get("voice", "vi-VN-NamMinhNeural"), tts.get("rate", "+6%")
    timed, chunks, srt, t = [], [], [], 0.0
    for i, raw in enumerate(shots, 1):
        shot, say = dict(raw), spoken_text(raw["text"], pron)
        wav = cache / f"{hashlib.sha1(f'{provider}|{voice}|{rate}|{say}'.encode()).hexdigest()[:16]}.wav"
        if not wav.exists():
            log(f"  đọc giọng ({provider}): {shot['id']}")
            if provider == "gemini":
                tts_gemini(say, voice, rate, wav, key, log)
            else:
                tts_edge(say, voice, rate, wav, log)
        sound, head_cut = trim_silence(read_wav(wav))
        tail = float(shot.get("pause_after_s", 0.25))
        clip = np.concatenate([np.zeros(int(LEAD_S * SR), np.float32), sound, np.zeros(int(tail * SR), np.float32)])
        shot.update(start=t, duration=len(clip) / SR, voice_dur=len(sound) / SR, voice_lead=LEAD_S,
                    lip_events=[(x, v) for x, v in extract_lip_sync_events(wav, lead_s=LEAD_S - head_cut) if x >= 0])
        timed.append(shot)
        chunks.append(clip)
        srt.append(f"{i}\n{fmt_srt(t + LEAD_S)} --> {fmt_srt(t + LEAD_S + shot['voice_dur'] + 0.08)}\n{shot['text']}\n")
        t += shot["duration"]
    return timed, np.concatenate(chunks), "\n".join(srt)
