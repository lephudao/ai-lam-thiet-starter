"""Tập 4 · Một lệnh: video.json → giọng đọc (Edge TTS, miễn phí) → hình HTML → MP4 chuẩn YouTube + phụ đề .srt

    python lam_video.py --kiem     # chỉ kiểm video.json (dưới 1 giây, không cần mạng)
    python lam_video.py --xem      # kiểm + đọc giọng + dựng hình + chụp ảnh nháp out/anh-nhap/ (chưa xuất MP4)
    python lam_video.py            # làm hết, xuất out/video.mp4 + out/video.srt

Thứ tự luôn là: giọng đọc trước, hình sau. Mỗi câu được đọc và đo độ dài thiệt rồi mới chia nhịp hình,
nên hình đổi đúng lúc giọng nói tới cụm từ ghi ở "at".
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "engine"))
from edge_voice import voice_shots, write_wav  # noqa: E402
from kiem_kich_ban import SECONDS_RANGE, check, load  # noqa: E402
from motion_composer import build_motion_html, plan_beats  # noqa: E402
from sfx_bank import SR, sfx_bank  # noqa: E402

HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]
DRAFT, OUT = HERE / "nhap", HERE / "out"   # nhap/: trang HTML để dựng; out/: ảnh nháp, video, phụ đề
SFX_GAIN = {"whoosh": 0.22, "keys": 0.20}
# Chuẩn tải lên YouTube: H.264 High, yuv420p, BT.709, 30 fps CFR, GOP kín 0,5 s, AAC-LC 48 kHz stereo, faststart.
YOUTUBE_ENCODE = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                  "-r", "30", "-fps_mode", "cfr", "-g", "15", "-keyint_min", "15", "-sc_threshold", "0", "-flags", "+cgop",
                  "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart"]


def step(msg: str) -> None:
    print(f"\n▶ {msg}", flush=True)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def mix_audio(voice: np.ndarray, events: list[tuple[float, str]], dst: Path) -> None:
    """Voice + sound effects on each cut, loudness-normalised to -14 LUFS / -1.5 dBTP (YouTube plays at -14)."""
    mix = voice * 0.94
    bank = sfx_bank()
    for at, name in events:
        if name in bank and 0 <= at:
            i0 = int(at * SR)
            seg = bank[name][: max(0, len(mix) - i0)]
            mix[i0 : i0 + len(seg)] += seg * SFX_GAIN.get(name, 0.30)
    raw = dst.with_name("mix_raw.wav")
    write_wav(raw, mix)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(dst)])
    raw.unlink(missing_ok=True)


def draft(spec: dict, voice_cfg: dict) -> tuple[list[dict], Path, str]:
    """Speak + measure every line, then write the HTML page HyperFrames renders. Returns (timed shots, audio, srt)."""
    timed, voice, srt = voice_shots(spec["shots"], voice_cfg, HERE / ".cache" / "giong")
    html, events = build_motion_html(timed, 1920, 1080, title=spec.get("title", ""), brand=spec.get("brand", "KÊNH CỦA BẠN"))
    DRAFT.mkdir(exist_ok=True)
    (DRAFT / "index.html").write_text(html, encoding="utf-8")
    (DRAFT / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}), encoding="utf-8")
    shutil.copytree(REPO / "assets" / "fonts", DRAFT / "assets" / "fonts", dirs_exist_ok=True)
    audio = DRAFT / "tieng.wav"
    mix_audio(voice, events, audio)
    total = sum(s["duration"] for s in timed)
    lo, hi = SECONDS_RANGE
    note = "" if lo <= total <= hi else f"  ⚠ cần {lo}–{hi} giây: {'thêm' if total < lo else 'bớt'} câu thoại"
    print(f"  {len(timed)} câu thoại · {total:.1f} giây · {len(events)} tiếng động{note}")
    return timed, audio, srt


def snapshots(timed: list[dict]) -> Path:
    """One still per picture beat, taken at 70 % of the beat (after its words and numbers have landed)."""
    beats = plan_beats(timed)
    at = ",".join(f"{b['t0'] + b['dur'] * 0.7:.2f}" for b in beats)
    dst = OUT / "anh-nhap"
    shutil.rmtree(dst, ignore_errors=True)
    run(HYPERFRAMES + ["snapshot", str(DRAFT), "--at", at, "-o", str(dst)])
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description="Dựng video 60 giây từ video.json")
    ap.add_argument("--kiem", action="store_true", help="chỉ kiểm video.json")
    ap.add_argument("--xem", action="store_true", help="dựng + chụp ảnh nháp, chưa xuất MP4")
    args = ap.parse_args()
    t_start = time.time()

    step("Kiểm video.json")
    spec, errs = load(HERE / "video.json")
    errs = errs or check(spec)
    if errs:
        print("  Chưa dựng được, sửa các lỗi sau:\n  - " + "\n  - ".join(errs))
        return 1
    print("  Đạt.")
    if args.kiem:
        return 0

    step("Đọc giọng, đo từng câu, dựng hình HTML")
    voice_cfg = yaml.safe_load((HERE / "voice.yaml").read_text(encoding="utf-8"))
    timed, audio, srt = draft(spec, voice_cfg)

    step("HyperFrames kiểm trang HTML")
    run(HYPERFRAMES + ["check", str(DRAFT)])
    OUT.mkdir(exist_ok=True)
    if args.xem:
        step("Chụp ảnh nháp từng nhịp hình")
        dst = snapshots(timed)
        print(f"\nXong bản nháp ({time.time() - t_start:.0f} giây). Mở ảnh trong {dst.relative_to(HERE)}/ soi bằng mắt:"
              " chữ có bị che, tràn mép, đè lên nhân vật không. Ưng rồi chạy: python lam_video.py")
        return 0

    step("Xuất MP4 (lần đầu tải HyperFrames sẽ lâu hơn)")
    silent = DRAFT / "hinh.mp4"
    run(HYPERFRAMES + ["render", str(DRAFT), "-o", str(silent), "--fps", "30", "--crf", "15", "--sdr", "--quiet"])
    final = OUT / "video.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), *YOUTUBE_ENCODE, "-shortest", str(final)])
    silent.unlink(missing_ok=True)
    (OUT / "video.srt").write_text(srt, encoding="utf-8")
    print(f"\nXong ({time.time() - t_start:.0f} giây): {final.relative_to(HERE)} + phụ đề out/video.srt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
