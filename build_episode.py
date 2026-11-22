"""One command: episode.json -> voice (Edge TTS, free) -> measured timing -> HTML scenes -> MP4 + .srt

    python build_episode.py              # build + render out/video.mp4
    python build_episode.py --preview    # build, then open the live HTML preview (edit, save, refresh)
    python build_episode.py --no-render  # build/ only (fast check of timing and HTML)

Audio-first: every line is spoken and measured BEFORE any picture is timed, so scene cuts
always land on the real end of a sentence.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine"))
from host_rig import extract_lip_sync_events  # noqa: E402
from motion_composer import build_motion_html  # noqa: E402

SR = 48000
HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]


# ---------------------------------------------------------------- voice
def tts_edge(text: str, voice: str, rate: str, dst_wav: Path) -> None:
    import edge_tts  # pip install edge-tts

    mp3 = dst_wav.with_suffix(".mp3")
    for attempt in range(6):  # the free Edge service intermittently answers "NoAudioReceived": retry with backoff
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(mp3)))
            break
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == 5:
                raise
            time.sleep(2.0 * (attempt + 1))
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
    win = int(0.02 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    loud = np.where(rms > thresh)[0]
    if len(loud) == 0:
        return x, 0.0
    i0, i1 = max(0, loud[0] - int(keep_s * SR)), min(len(x), loud[-1] + int(keep_s * SR))
    return x[i0:i1], i0 / SR


# ---------------------------------------------------------------- sound effects (synthesised, no files needed)
def sfx_bank() -> dict[str, np.ndarray]:
    rng = np.random.default_rng(7)

    def t(sec: float) -> np.ndarray:
        return np.linspace(0, sec, int(sec * SR), dtype=np.float32)

    tw = t(0.28)
    whoosh = np.convolve(rng.normal(0, 1, len(tw)), np.ones(45) / 45, mode="same") * np.sin(np.pi * tw / 0.28) ** 1.5 * 0.6
    tp = t(0.09)
    pop = np.sin(2 * np.pi * np.cumsum(360 + 8700 * tp) / SR) * np.exp(-36 * tp) * 0.42
    tt = t(0.12)
    tick = (np.sin(2 * np.pi * 1320 * tt) + 0.4 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-28 * tt) * 0.3
    ta = t(0.24)
    gate = ((ta < 0.09) | ((ta > 0.12) & (ta < 0.21))).astype(np.float32)
    alert = (np.sin(2 * np.pi * 660 * ta) + 0.35 * np.sin(2 * np.pi * 990 * ta)) * gate * np.exp(-5 * ta) * 0.25
    tc = t(0.045)
    click = (rng.normal(0, 0.4, len(tc)) + np.sin(2 * np.pi * 1800 * tc)) * np.exp(-95 * tc) * 0.22
    keys = np.zeros(int(0.75 * SR), dtype=np.float32)
    for k, off in enumerate((0.0, 0.08, 0.15, 0.24, 0.31, 0.40, 0.47, 0.57, 0.66)):
        i0 = int(off * SR)
        keys[i0 : i0 + len(click)] += click[: len(keys) - i0] * (0.4 + 0.15 * (k % 2))
    return {k: v.astype(np.float32) for k, v in
            {"whoosh": whoosh, "pop": pop, "tick": tick, "alert": alert, "click": click, "keys": keys}.items()}


SFX_GAIN = {"whoosh": 0.22, "keys": 0.20}


def fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


# ---------------------------------------------------------------- build
def build(ep: dict, voice_cfg: dict, build_dir: Path) -> tuple[list[dict], Path, Path]:
    cache = ROOT / ".cache" / "voice"
    cache.mkdir(parents=True, exist_ok=True)
    pron = voice_cfg.get("pronunciation_dictionary", {}) or {}
    tts = voice_cfg.get("tts", {})
    chunks, timed, srt, t = [], [], [], 0.0
    for i, raw in enumerate(ep["shots"], 1):
        shot = dict(raw)
        spoken = shot["text"]
        for k in sorted(pron, key=len, reverse=True):  # longest key first: "Edge-TTS" before "TTS"
            spoken = re.sub(rf"\b{re.escape(k)}\b", pron[k], spoken)
        key = hashlib.sha1(f'{tts.get("voice")}|{tts.get("rate")}|{spoken}'.encode()).hexdigest()[:16]
        wav = cache / f"{key}.wav"
        if not wav.exists():
            print(f"  giọng đọc: {shot['id']}")
            tts_edge(spoken, tts.get("voice", "vi-VN-NamMinhNeural"), tts.get("rate", "+6%"), wav)
        voice, head_cut = trim_silence(read_wav(wav))
        lead, tail = 0.06, float(shot.get("pause_after_s", 0.22))
        clip = np.concatenate([np.zeros(int(lead * SR), np.float32), voice, np.zeros(int(tail * SR), np.float32)])
        shot.update(start=t, duration=len(clip) / SR, voice_dur=len(voice) / SR, voice_lead=lead,
                    lip_events=[(x, v) for x, v in extract_lip_sync_events(wav, lead_s=lead - head_cut) if x >= 0])
        timed.append(shot)
        chunks.append(clip)
        srt.append(f"{i}\n{fmt_srt(t + 0.06)} --> {fmt_srt(t + shot['duration'] - 0.12)}\n{shot['text']}\n")
        t += shot["duration"]

    html, events = build_motion_html(timed, 1920, 1080, title=ep.get("title", ""), brand=ep.get("brand", "KÊNH CỦA BẠN"))
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / "index.html").write_text(html, encoding="utf-8")
    (build_dir / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")
    shutil.copytree(ROOT / "assets" / "fonts", build_dir / "assets" / "fonts", dirs_exist_ok=True)

    mix = np.concatenate(chunks) * 0.94
    bank = sfx_bank()
    for at, name in events:
        if name in bank and at >= 0:
            i0 = int(at * SR)
            seg = bank[name][: max(0, len(mix) - i0)]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.30)
    raw_wav, audio = build_dir / "mix_raw.wav", build_dir / "mix.wav"
    write_wav(raw_wav, mix)
    bgm = ROOT / "assets" / "bgm.mp3"  # optional: drop your own royalty-free track here
    if bgm.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav), "-stream_loop", "-1", "-i", str(bgm), "-filter_complex",
                        "[1:a]volume=0.12[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1",
                        "-ar", str(SR), "-ac", "1", str(audio)], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav), "-af", "loudnorm=I=-16:TP=-1",
                        "-ar", str(SR), "-ac", "1", str(audio)], check=True)
    srt_path = build_dir / "video.srt"
    srt_path.write_text("\n".join(srt), encoding="utf-8")
    print(f"  {len(timed)} câu thoại · {t:.1f} giây · {len(events)} hiệu ứng âm thanh")
    return timed, audio, srt_path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="mở bản xem trước HTML sống sau khi dựng")
    ap.add_argument("--no-render", action="store_true", help="chỉ dựng build/, không xuất MP4")
    args = ap.parse_args()

    ep = json.loads((ROOT / "episode.json").read_text(encoding="utf-8"))
    voice_cfg = yaml.safe_load((ROOT / "voice.yaml").read_text(encoding="utf-8"))
    build_dir, out_dir = ROOT / "build", ROOT / "out"
    print("[1/2] Đọc giọng, đo độ dài từng câu, dựng cảnh HTML…")
    _, audio, srt_path = build(ep, voice_cfg, build_dir)

    if args.preview:
        print("Mở preview: sửa episode.json → chạy lại lệnh này → trình duyệt tự cập nhật (Ctrl+C để thoát).")
        subprocess.run(HYPERFRAMES + ["preview", str(build_dir)])
        return
    if args.no_render:
        return
    print("[2/2] Render MP4 (một lần duy nhất)…")
    out_dir.mkdir(exist_ok=True)
    silent = build_dir / "silent.mp4"
    subprocess.run(HYPERFRAMES + ["render", str(build_dir), "-o", str(silent), "--fps", "30", "--quiet"], check=True)
    final = out_dir / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", str(final)], check=True)
    shutil.copy(srt_path, out_dir / "video.srt")
    print(f"Xong: {final}  (+ phụ đề {out_dir / 'video.srt'})")


if __name__ == "__main__":
    main()
