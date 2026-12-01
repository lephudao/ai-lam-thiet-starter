"""Tập 6 · Đo thông số nhịp dựng của video mẫu & xuất lưới 12 khung hình (4x3) để AI nhìn bằng mắt thật.

    python3 do_video_mau.py                                  # đo nguyen-lieu/video_mau_nhip.mp4
    python3 do_video_mau.py duong/dan/video_mau_bat_ky.mp4
"""

from __future__ import annotations

import json
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _ensure_venv() -> None:
    for base in (REPO, *REPO.parents):
        cand = base / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if cand.exists() and Path(sys.executable).resolve() != cand.resolve():
            os.execv(str(cand), [str(cand), *sys.argv])


_ensure_venv()


def measure_reference(src: Path, out_dir: Path) -> dict:
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(src)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(pr.stdout)
    dur = float(info["format"]["duration"])
    st = info["streams"][0]

    sc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-vf", "select='gt(scene,0.22)',showinfo", "-an", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    cut_times = [0.0] + [float(x) for x in re.findall(r"pts_time:([0-9.]+)", sc.stderr)] + [dur]
    shot_durs = [round(cut_times[i + 1] - cut_times[i], 3) for i in range(len(cut_times) - 1) if cut_times[i + 1] - cut_times[i] >= 0.4]
    cuts_count = max(0, len(shot_durs) - 1)
    cuts_per_min = round(len(shot_durs) / max(0.1, dur / 60.0), 2)
    median_shot_s = round(statistics.median(shot_durs), 2) if shot_durs else round(dur, 2)

    ln = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", ln.stderr, re.S)
    lufs = round(float(json.loads(m.group(0))["input_i"]), 2) if m else None

    grid_path = out_dir / "luoi_khung_mau.jpg"
    step_s = max(0.5, dur / 12.2)
    vf = f"fps=1/{step_s:.4f},scale=400:224,tile=4x3"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(grid_path)],
        check=True,
    )
    try:
        from PIL import Image, ImageDraw
        im = Image.open(grid_path)
        dr = ImageDraw.Draw(im)
        for idx in range(12):
            cx, cy = (idx % 4) * 400 + 8, (idx // 4) * 224 + 8
            dr.rectangle([cx, cy, cx + 86, cy + 26], fill=(10, 14, 24))
            dr.text((cx + 8, cy + 6), f"#{idx+1:02d} {idx * step_s:4.1f}s", fill=(255, 200, 61))
        im.save(grid_path, quality=88)
    except Exception:
        pass
    return {
        "reference_file": src.name,
        "resolution": f"{st['width']}x{st['height']}",
        "duration_s": round(dur, 2),
        "shots_detected": len(shot_durs),
        "cuts_count": cuts_count,
        "beats_per_min": cuts_per_min,
        "median_beat_duration_s": median_shot_s,
        "loudness_lufs": lufs,
        "contact_sheet": str(grid_path.relative_to(HERE)),
    }


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "nguyen-lieu" / "video_mau_nhip.mp4"
    if not src.exists():
        print(f"Không tìm thấy video mẫu: {src}", file=sys.stderr)
        return 1
    out_dir = HERE / "nhap"
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics = measure_reference(src, out_dir)
    dst = out_dir / "thong_so_mau.json"
    dst.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã đo video mẫu {src.name} -> {dst.relative_to(HERE)} + {metrics['contact_sheet']}")
    print(f"  • Nhịp đổi cảnh: {metrics['beats_per_min']} nhịp/phút (trung vị {metrics['median_beat_duration_s']}s/nhịp)")
    print(f"  • Âm lượng chuẩn: {metrics['loudness_lufs']} LUFS · Hãy mở xem ảnh {metrics['contact_sheet']} để đối chiếu bố cục!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
