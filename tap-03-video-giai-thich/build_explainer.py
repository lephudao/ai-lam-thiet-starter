"""Tập 3 · Dựng video giải thích có lời + 4 loại đồ thị sống + 3 nhân vật từ explainer_demo.json.

    python build_explainer.py --xem       # kiểm tra + chụp lưới ảnh từng cảnh (nhanh, chưa xuất MP4)
    python build_explainer.py             # xuất out/video-giai-thich.mp4 (16:9) + phụ đề .srt
    python build_explainer.py --doc       # xuất bản dọc 9:16 out/video-giai-thich-doc.mp4 (Shorts)

Giọng đọc mặc định dùng Edge-TTS miễn phí (không cần khoá API). Đổi gói nhân vật tại khoá "style_pack"
trong explainer_demo.json: "vault_capsule" | "flat_office" | "thiet_signature" (nhân vật áo cam chung).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

EP = Path(__file__).resolve().parent
REPO = EP.parent
sys.path.insert(0, str(REPO / "engine"))

from explainer_composer import build_explainer_html, expand_visual_scenes  # noqa: E402
from sfx_bank import SR, sfx_bank  # noqa: E402

HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]
SFX_GAIN = {"whoosh": 0.24, "pop": 0.30, "tick": 0.34, "alert": 0.22, "click": 0.32}


def tts_edge(text: str, voice: str, rate: str, dst_wav: Path) -> None:
    import edge_tts

    mp3 = dst_wav.with_suffix(".mp3")
    for attempt in range(6):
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


def trim_silence(x: np.ndarray, thresh: float = 0.02, keep_s: float = 0.04) -> np.ndarray:
    win = int(0.02 * SR)
    if len(x) < win * 4:
        return x
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    loud = np.where(rms > thresh)[0]
    if len(loud) == 0:
        return x
    i0, i1 = max(0, loud[0] - int(keep_s * SR)), min(len(x), loud[-1] + int(keep_s * SR))
    return x[i0:i1]


def synth_story_bed(duration_s: float, bpm: float = 96.0) -> np.ndarray:
    n = int(round(duration_s * SR))
    t = np.arange(n, dtype=np.float32) / SR
    beat_s = 60.0 / bpm
    bar_idx = (t / (beat_s * 4.0)).astype(np.int32) % 4
    pluck = np.exp(-6.0 * ((t % beat_s) / beat_s)).astype(np.float32)
    chords = [(130.81, 155.56, 196.00), (103.83, 130.81, 155.56), (155.56, 196.00, 233.08), (116.54, 146.83, 174.61)]
    sig = np.zeros(n, dtype=np.float32)
    for idx, (r, m3, fifth) in enumerate(chords):
        m = bar_idx == idx
        tm = t[m]
        sig[m] = 0.22 * (np.sin(2 * np.pi * r * tm) + 0.7 * np.sin(2 * np.pi * m3 * tm) + 0.5 * np.sin(2 * np.pi * fifth * tm))
        sig[m] += 0.24 * np.sin(2 * np.pi * (r * 2.0) * tm) * pluck[m]
    return sig * 0.20


def fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="explainer_demo.json")
    ap.add_argument("--xem", action="store_true", help="kiểm tra + chụp ảnh nháp, chưa xuất MP4")
    ap.add_argument("--doc", action="store_true", help="dàn lại khung dọc 9:16 (1080x1920)")
    args = ap.parse_args()

    spec_path = Path(args.spec) if Path(args.spec).exists() else (EP / args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    w, h = (1080, 1920) if args.doc else (1920, 1080)
    build_dir = EP / ("build-doc" if args.doc else "build")
    out_dir = EP / "out"
    cache = EP / ".cache" / "voice"
    cache.mkdir(parents=True, exist_ok=True)
    (build_dir / "assets").mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(exist_ok=True)
    shutil.copytree(REPO / "assets" / "fonts", build_dir / "assets" / "fonts", dirs_exist_ok=True)

    voice_name = spec.get("edge_voice", "vi-VN-NamMinhNeural")
    timed_lines, chunks, duck, srt_rows, cursor = [], [], [], [], 0.0
    for idx, raw in enumerate(spec["lines"], 1):
        key = hashlib.sha1(f"{voice_name}|{raw['text']}".encode()).hexdigest()[:16]
        wav = cache / f"{raw['id']}_{key}.wav"
        if not wav.exists():
            print(f"  tạo giọng đọc: {raw['id']}")
            tts_edge(raw["text"], voice_name, "+5%", wav)
        samples = trim_silence(read_wav(wav))
        lead, tail = 0.14, float(raw.get("pause_after_s", 0.62))
        clip = np.concatenate([np.zeros(int(lead * SR), np.float32), samples, np.zeros(int(tail * SR), np.float32)])
        dur, vdur = len(clip) / SR, len(samples) / SR
        timed_lines.append({**raw, "start": round(cursor, 3), "dur": round(dur, 3), "voice_dur": round(vdur, 3), "voice_lead": lead})
        chunks.append(clip)
        duck.extend([(cursor, cursor + lead + vdur, 0.42), (cursor + lead + vdur, cursor + dur, 0.88)])
        srt_rows.append(f"{idx}\n{fmt_srt(cursor + lead)} --> {fmt_srt(cursor + lead + vdur + 0.08)}\n{raw['text']}\n")
        cursor += dur

    html, events = build_explainer_html(spec, timed_lines, w, h)
    (build_dir / "index.html").write_text(html, encoding="utf-8")
    (build_dir / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")
    vscenes = expand_visual_scenes(timed_lines)
    print(f"Video {cursor:.1f} giây · {len(vscenes)} cảnh hình · {len(events)} tiếng động")

    subprocess.run(HYPERFRAMES + ["check", str(build_dir)], check=True)
    if args.xem:
        step = max(1, len(vscenes) // 8)
        pts = [f"{vscenes[i]['t0'] + vscenes[i]['dur'] * 0.65:.2f}" for i in range(0, len(vscenes), step)][:9]
        snaps = out_dir / ("anh-canh-doc" if args.doc else "anh-canh")
        subprocess.run(HYPERFRAMES + ["snapshot", str(build_dir), "--at", ",".join(pts), "-o", str(snaps)], check=True)
        print(f"Ảnh nháp: {snaps} (mở contact-sheet-1.jpg để soi bằng mắt trước khi xuất MP4)")
        return

    full_voice = np.concatenate(chunks)
    bed = synth_story_bed(len(full_voice) / SR, bpm=float(spec.get("bpm", 96.0)))[: len(full_voice)]
    env = np.ones(len(full_voice), dtype=np.float32) * 0.5
    for s0, s1, g in duck:
        env[int(s0 * SR) : min(len(env), int(s1 * SR))] = g
    mix = full_voice * 0.92 + bed * env * float(spec.get("music_level", 0.50))
    bank = sfx_bank()
    for ts, name in events:
        if name in bank and 0 <= int(ts * SR) < len(mix):
            i0 = int(ts * SR)
            seg = bank[name][: len(mix) - i0]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.28)
    raw_wav, norm_wav = build_dir / "mix_raw.wav", build_dir / "mix.wav"
    write_wav(raw_wav, mix)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav), "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-ac", "2", str(norm_wav)], check=True)
    raw_wav.unlink(missing_ok=True)

    silent = build_dir / "silent.mp4"
    subprocess.run(HYPERFRAMES + ["render", str(build_dir), "-o", str(silent), "--fps", "30", "--crf", "15", "--sdr", "--quiet"], check=True)
    stem = "video-giai-thich-doc" if args.doc else "video-giai-thich"
    final_mp4, final_srt = out_dir / f"{stem}.mp4", out_dir / f"{stem}.srt"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(norm_wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-r", "30", "-vsync", "cfr",
        "-g", "15", "-keyint_min", "15", "-sc_threshold", "0", "-bf", "2", "-flags", "+cgop",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-ar", "48000",
        "-movflags", "+faststart", "-shortest", str(final_mp4),
    ], check=True)
    silent.unlink(missing_ok=True)
    final_srt.write_text("\n".join(srt_rows), encoding="utf-8")
    print(f"Xong: {final_mp4} (+ phụ đề {final_srt})")


if __name__ == "__main__":
    main()
