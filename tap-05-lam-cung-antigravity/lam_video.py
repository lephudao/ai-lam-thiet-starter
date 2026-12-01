"""Tập 5 · Một lệnh dựng video Shorts dọc 9:16 (1080x1920 @ 30fps) chuẩn YouTube Shorts + Reels.

    python3 lam_video.py --kiem     # kiểm nhanh video.json (dưới 0,5 giây)
    python3 lam_video.py --xem      # đọc giọng + dựng HTML 9:16 + chụp ảnh nháp out/anh-nhap/
    python3 lam_video.py            # xuất thành phẩm out/video.mp4 (1080x1920, -14.8 LUFS) + out/video.srt
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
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
import yaml  # noqa: E402
from edge_voice import voice_shots, write_wav  # noqa: E402
from kiem_kich_ban import SECONDS_RANGE, check, load_text  # noqa: E402
from motion_composer import build_motion_html, plan_beats  # noqa: E402
from sfx_bank import SR, sfx_bank  # noqa: E402

WIDTH, HEIGHT = 1080, 1920
SHORTS_MAX_CHARS, SHORTS_SOFT_CHARS = 50, 26
HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]
DRAFT, OUT = HERE / "nhap", HERE / "out"
SFX_GAIN = {"whoosh": 0.22, "keys": 0.20, "pop": 0.24, "tick": 0.20, "alert": 0.22}
FONTS_SRC = (REPO / "assets" / "fonts") if (REPO / "assets" / "fonts").exists() else (REPO.parents[2] / "hyperframes_pilot" / "assets" / "fonts")
YOUTUBE_SHORTS_ENCODE = [
    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", "-level:v", "4.1",
    "-pix_fmt", "yuv420p", "-r", "30", "-fps_mode", "cfr",
    "-g", "15", "-keyint_min", "15", "-sc_threshold", "0", "-flags", "+cgop",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
]


def step(msg: str) -> None:
    print(f"\n▶ {msg}", flush=True)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def build_shorts_captions(timed: list[dict]) -> list[tuple[float, float, str]]:
    """Chia mỗi câu thoại thành các cue ngắn <= 50 ký tự in lên vùng an toàn Shorts (y: 1004..1134)."""
    cues: list[tuple[float, float, str]] = []
    for shot in timed:
        text = shot["text"].strip()
        tokens = text.split()
        if not tokens:
            continue
        t0 = float(shot["start"]) + float(shot.get("voice_lead", 0.06))
        dur = max(0.4, float(shot["voice_dur"]))
        total_chars = max(1, sum(len(w) for w in tokens))
        chunks, cur = [], []
        for idx, tok in enumerate(tokens):
            cur.append(tok)
            cur_str = " ".join(cur)
            nxt_len = len(cur_str) + 1 + (len(tokens[idx + 1]) if idx + 1 < len(tokens) else 0)
            is_end = idx + 1 == len(tokens)
            is_punct = tok[-1] in ".?!…" or (tok[-1] in ",;:" and len(cur_str) >= SHORTS_SOFT_CHARS)
            if is_end or is_punct or nxt_len > SHORTS_MAX_CHARS:
                chunks.append(cur_str)
                cur = []
        if len(chunks) >= 2 and len(chunks[-1].split()) == 1 and len(chunks[-2]) + 1 + len(chunks[-1]) <= SHORTS_MAX_CHARS + 4:
            chunks[-2] = f"{chunks[-2]} {chunks[-1]}"
            chunks.pop()
        pos = t0
        for k, ch in enumerate(chunks):
            ch_chars = sum(len(w) for w in ch.split())
            seg = (t0 + dur - pos) if k + 1 == len(chunks) else dur * (ch_chars / total_chars)
            cues.append((round(pos, 3), round(pos + max(0.32, seg), 3), ch))
            pos += seg
    return cues


def mix_audio(voice: np.ndarray, events: list[tuple[float, str]], dst: Path) -> None:
    """Trộn giọng đọc + SFX và chuẩn hóa âm lượng EBU R128 2-pass về -14.8 LUFS, True Peak <= -1.5 dBTP."""
    mix = voice * 0.92
    bank = sfx_bank()
    for at, name in events:
        if name in bank and 0 <= at:
            i0 = int(at * SR)
            seg = bank[name][: max(0, len(mix) - i0)]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.24)
    raw = dst.with_name("mix_raw.wav")
    write_wav(raw, mix)
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", "loudnorm=I=-14.8:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", probe.stderr, re.S)
    if m:
        st = json.loads(m.group(0))
        af = (f"loudnorm=I=-14.8:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
              f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
    else:
        af = "loudnorm=I=-14.8:TP=-1.5:LRA=11"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", "48000", "-ac", "2", str(dst)])
    raw.unlink(missing_ok=True)


def draft(spec: dict, voice_cfg: dict) -> tuple[list[dict], Path, str]:
    timed, voice, srt = voice_shots(spec["shots"], voice_cfg, HERE / ".cache" / "giong")
    cues = build_shorts_captions(timed)
    html, events = build_motion_html(
        timed, WIDTH, HEIGHT,
        title=spec.get("title", "Shorts 60s"),
        brand=spec.get("brand", "AI LÀM THIỆT"),
        captions=cues,
    )
    DRAFT.mkdir(exist_ok=True)
    (DRAFT / "index.html").write_text(html, encoding="utf-8")
    (DRAFT / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")
    shutil.copytree(FONTS_SRC, DRAFT / "assets" / "fonts", dirs_exist_ok=True)
    audio = DRAFT / "tieng.wav"
    mix_audio(voice, events, audio)
    total = sum(s["duration"] for s in timed)
    lo, hi = SECONDS_RANGE
    note = "" if lo <= total <= hi else f"  ⚠ cần {lo}–{hi} giây: {'thêm' if total < lo else 'bớt'} câu thoại"
    print(f"  {len(timed)} câu thoại · {total:.1f} giây · {len(cues)} phụ đề ngắn · {len(events)} SFX{note}")
    return timed, audio, srt


def snapshots(timed: list[dict]) -> Path:
    beats = plan_beats(timed)
    at = ",".join(f"{b['t0'] + b['dur'] * 0.7:.2f}" for b in beats)
    dst = OUT / "anh-nhap"
    shutil.rmtree(dst, ignore_errors=True)
    run(HYPERFRAMES + ["snapshot", str(DRAFT), "--at", at, "-o", str(dst)])
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description="Dựng video Shorts 9:16 (60s) từ video.json")
    ap.add_argument("--kiem", action="store_true", help="chỉ kiểm video.json")
    ap.add_argument("--xem", action="store_true", help="dựng + chụp ảnh nháp 9:16, chưa xuất MP4")
    args = ap.parse_args()
    t_start = time.time()

    step("Kiểm video.json theo chuẩn vùng an toàn Shorts 9:16")
    spec, errs = load_text((HERE / "video.json").read_text(encoding="utf-8"))
    errs = errs or check(spec)
    if errs:
        print("  Chưa dựng được, sửa các lỗi sau:\n  - " + "\n  - ".join(errs))
        return 1
    print("  Đạt.")
    if args.kiem:
        return 0

    step("Đọc giọng, đo từng câu, dựng khung dọc 1080x1920")
    voice_cfg = yaml.safe_load((HERE / "voice.yaml").read_text(encoding="utf-8"))
    timed, audio, srt = draft(spec, voice_cfg)

    step("HyperFrames kiểm trang HTML")
    run(HYPERFRAMES + ["check", str(DRAFT)])
    OUT.mkdir(exist_ok=True)
    if args.xem:
        step("Chụp ảnh nháp từng nhịp hình 9:16")
        dst = snapshots(timed)
        print(f"\nXong bản nháp ({time.time() - t_start:.0f} giây). Mở từng ảnh trong {dst.relative_to(HERE)}/ soi bằng mắt."
              " Ưng rồi chạy: python3 lam_video.py")
        return 0

    step("Xuất MP4 chuẩn YouTube Shorts (1080x1920 @ 30fps, -14.8 LUFS, BT.709, faststart)")
    silent = DRAFT / "hinh.mp4"
    run(HYPERFRAMES + ["render", str(DRAFT), "-o", str(silent), "--fps", "30", "--crf", "15", "--sdr", "--quiet"])
    final = OUT / "video.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), *YOUTUBE_SHORTS_ENCODE, "-shortest", str(final)])
    silent.unlink(missing_ok=True)
    (OUT / "video.srt").write_text(srt, encoding="utf-8")
    print(f"\nXong ({time.time() - t_start:.0f} giây): {final.relative_to(HERE)} + phụ đề out/video.srt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
