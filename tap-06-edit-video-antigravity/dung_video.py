"""Tập 6 · Cắt ghép video quay thô, chèn zoom + thẻ B-roll đồ họa & xuất MP4 16:9 chuẩn YouTube (-16 LUFS).

    python3 dung_video.py --kiem    # kiểm nhanh ban_dung.json
    python3 dung_video.py --xem     # cắt âm thanh sạch + dựng HTML + chụp ảnh nháp out/anh-nhap/
    python3 dung_video.py           # xuất thành phẩm out/video_da_edit.mp4 (1920x1080, -16 LUFS) + .srt
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _ensure_venv() -> None:
    for base in (REPO, *REPO.parents):
        cand = base / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if cand.exists() and Path(sys.executable).resolve() != cand.resolve():
            os.execv(str(cand), [str(cand), *sys.argv])


_ensure_venv()
sys.path.insert(0, str(REPO / "engine"))
if (REPO.parents[1] / "templates").exists():
    sys.path.insert(0, str(REPO.parents[1] / "templates"))

import numpy as np  # noqa: E402
from kiem_ban_dung import BOC_THO, PLAN, check, load_text  # noqa: E402
from motion_composer import build_motion_html, plan_beats  # noqa: E402
from motion_scenes_footage import prepare_screen_recordings  # noqa: E402
from sfx_bank import SR, sfx_bank  # noqa: E402

WIDTH, HEIGHT = 1920, 1080
HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]
DRAFT, OUT = HERE / "nhap" / "comp", HERE / "out"
SFX_GAIN = {"whoosh": 0.18, "keys": 0.16, "pop": 0.20, "tick": 0.16, "alert": 0.18}
FONTS_SRC = (REPO / "assets" / "fonts") if (REPO / "assets" / "fonts").exists() else (REPO.parents[2] / "hyperframes_pilot" / "assets" / "fonts")
YT_ENCODE = [
    "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level:v", "4.1",
    "-pix_fmt", "yuv420p", "-r", "30", "-fps_mode", "cfr",
    "-g", "15", "-keyint_min", "15", "-sc_threshold", "0", "-flags", "+cgop",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
]


def _fmt_srt(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _write_wav(path: Path, samples: np.ndarray) -> None:
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _extract_full_audio(src: Path, cache_wav: Path) -> np.ndarray:
    cache_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(cache_wav)],
        check=True,
    )
    with wave.open(str(cache_wav), "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    return raw.astype(np.float32) / 32768.0


def _slice_words(all_words: list[dict], c0: float, c1: float) -> list[dict]:
    out = []
    for w in all_words:
        if w["t1"] > c0 + 0.02 and w["t0"] < c1 - 0.02:
            out.append({"word": w["w"], "start": round(max(0.0, w["t0"] - c0), 3), "end": round(min(c1 - c0, w["t1"] - c0), 3)})
    return out


def build_edit(spec: dict) -> tuple[list[dict], Path, str]:
    src = HERE / (spec.get("source") or "nguyen-lieu/quay_tho.mp4")
    full_audio = _extract_full_audio(src, HERE / ".cache" / "source_24k.wav")
    boc = json.loads(BOC_THO.read_text(encoding="utf-8")) if BOC_THO.exists() else {}
    all_words = [w for seg in boc.get("segments", []) for w in seg.get("words", [])]

    timed: list[dict] = []
    audio_parts: list[np.ndarray] = []
    srt_blocks: list[str] = []
    cursor = 0.0
    fade_n = int(0.015 * SR)

    for idx, raw_shot in enumerate(spec["shots"], 1):
        shot = copy.deepcopy(raw_shot)
        c0, c1 = float(shot["clip"][0]), float(shot["clip"][1])
        dur = round(c1 - c0, 3)
        s0, s1 = int(c0 * SR), int(c1 * SR)
        seg_audio = full_audio[s0:s1].copy()
        target_len = int(round(dur * SR))
        if len(seg_audio) < target_len:
            seg_audio = np.pad(seg_audio, (0, target_len - len(seg_audio)))
        else:
            seg_audio = seg_audio[:target_len]
        if len(seg_audio) > 2 * fade_n:
            ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            seg_audio[:fade_n] *= ramp
            seg_audio[-fade_n:] *= ramp[::-1]
        audio_parts.append(seg_audio)

        shot["start"] = round(cursor, 3)
        shot["duration"] = dur
        shot["voice_dur"] = dur
        shot["voice_lead"] = 0.0
        shot["asr_words"] = _slice_words(all_words, c0, c1)
        for b in shot["beats"]:
            b["host"] = {"pos": "none"}
        timed.append(shot)
        srt_blocks.append(f"{idx}\n{_fmt_srt(cursor)} --> {_fmt_srt(cursor + dur - 0.04)}\n{shot['text']}\n")
        cursor += dur

    # Auto-lock 1:1 real-time [from, to] on screenrec beats when omitted so video matches voice frame-for-frame
    planned = plan_beats(timed)
    p_idx = 0
    for shot in timed:
        c0 = float(shot["clip"][0])
        for b in shot["beats"]:
            pb = planned[p_idx]
            p_idx += 1
            if b.get("type") == "screenrec":
                b.setdefault("src", spec.get("source") or "nguyen-lieu/quay_tho.mp4")
                rel0 = pb["t0"] - shot["start"]
                b.setdefault("from", round(c0 + rel0, 3))
                b.setdefault("to", round(c0 + rel0 + pb["dur"], 3))

    shutil.rmtree(DRAFT, ignore_errors=True)
    DRAFT.mkdir(parents=True, exist_ok=True)
    prepare_screen_recordings(timed, DRAFT, HERE)
    html, events = build_motion_html(
        timed, WIDTH, HEIGHT,
        title=spec.get("title", "Video Da Edit"),
        brand=spec.get("brand", "AI LÀM THIỆT"),
        progress_labels=spec.get("progress_labels"),
    )
    (DRAFT / "index.html").write_text(html, encoding="utf-8")
    (DRAFT / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")
    shutil.copytree(FONTS_SRC, DRAFT / "assets" / "fonts", dirs_exist_ok=True)

    voice_cat = np.concatenate(audio_parts) if audio_parts else np.zeros(SR, dtype=np.float32)
    mix = voice_cat.copy()
    bank = sfx_bank()
    for at, name in events:
        if name in bank and 0 <= at:
            i0 = int(at * SR)
            seg = bank[name][: max(0, len(mix) - i0)]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.18)
    raw_wav = DRAFT / "mix_raw.wav"
    dst_wav = DRAFT / "tieng.wav"
    _write_wav(raw_wav, mix)
    pr = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw_wav), "-af", "loudnorm=I=-16.0:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", pr.stderr, re.S)
    if m:
        st = json.loads(m.group(0))
        af = (f"loudnorm=I=-16.0:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
              f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
    else:
        af = "loudnorm=I=-16.0:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav), "-af", af, "-ar", "48000", "-ac", "2", str(dst_wav)], check=True)
    raw_wav.unlink(missing_ok=True)
    print(f"  {len(timed)} đoạn sạch · {cursor:.2f}s · {len(planned)} nhịp hình · {len(events)} SFX · chuẩn hóa -16.0 LUFS")
    return timed, dst_wav, "\n".join(srt_blocks)


def main() -> int:
    ap = argparse.ArgumentParser(description="Dựng video đã edit 16:9 từ ban_dung.json")
    ap.add_argument("--kiem", action="store_true", help="chỉ kiểm ban_dung.json")
    ap.add_argument("--xem", action="store_true", help="dựng HTML + kiểm HyperFrames + chụp ảnh nháp out/anh-nhap/")
    args = ap.parse_args()
    t0 = time.time()

    spec, errs = load_text(PLAN.read_text(encoding="utf-8"))
    errs = errs or check(spec)
    if errs:
        print("Chưa dựng được, sửa các lỗi sau:\n- " + "\n- ".join(errs))
        return 1
    if args.kiem:
        print("ban_dung.json đạt chuẩn.")
        return 0

    timed, audio_wav, srt = build_edit(spec)
    subprocess.run(HYPERFRAMES + ["check", str(DRAFT)], check=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if args.xem:
        beats = plan_beats(timed)
        at = ",".join(f"{b['t0'] + b['dur'] * 0.65:.2f}" for b in beats)
        snap_dir = OUT / "anh-nhap"
        shutil.rmtree(snap_dir, ignore_errors=True)
        subprocess.run(HYPERFRAMES + ["snapshot", str(DRAFT), "--at", at, "-o", str(snap_dir)], check=True)
        print(f"Xong ảnh nháp ({time.time() - t0:.1f}s) -> mở xem từng ảnh trong {snap_dir.relative_to(HERE)}/")
        return 0

    silent = DRAFT / "hinh.mp4"
    subprocess.run(HYPERFRAMES + ["render", str(DRAFT), "-o", str(silent), "--fps", "30", "--crf", "15", "--sdr", "--quiet"], check=True)
    final = OUT / "video_da_edit.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio_wav), *YT_ENCODE, "-shortest", str(final)], check=True)
    silent.unlink(missing_ok=True)
    (OUT / "video_da_edit.srt").write_text(srt, encoding="utf-8")
    print(f"Xong thành phẩm ({time.time() - t0:.1f}s) -> {final.relative_to(HERE)} + out/video_da_edit.srt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
