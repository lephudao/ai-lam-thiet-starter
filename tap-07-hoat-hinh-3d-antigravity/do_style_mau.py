"""Tập 7 · Công cụ của Skill /mo-style: Đo DNA phong cách video mẫu & xuất lưới 12 khung hình.

    python3 do_style_mau.py                                  # đo mọi file *.mp4 trong nguyen-lieu/
    python3 do_style_mau.py nguyen-lieu/mau_3d_co_che.mp4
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


def measure_style_dna(src: Path, out_dir: Path) -> dict:
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(src)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(pr.stdout)
    dur = float(info["format"]["duration"])
    st = info["streams"][0]
    w, h = int(st["width"]), int(st["height"])

    sc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
         "-vf", "select='gt(scene,0.20)',showinfo", "-an", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    cut_times = [0.0] + [float(x) for x in re.findall(r"pts_time:([0-9.]+)", sc.stderr)] + [dur]
    shot_durs = [
        round(cut_times[i + 1] - cut_times[i], 3)
        for i in range(len(cut_times) - 1)
        if cut_times[i + 1] - cut_times[i] >= 0.35
    ]
    beats_per_min = round(len(shot_durs) / max(0.1, dur / 60.0), 2)
    median_shot_s = round(statistics.median(shot_durs), 2) if shot_durs else round(dur, 2)

    sig = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
         "-vf", "fps=2,signalstats,metadata=print:file=-", "-an", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    yavgs = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", sig.stdout)]
    satavgs = [float(x) for x in re.findall(r"lavfi\.signalstats\.SATAVG=([0-9.]+)", sig.stdout)]
    mean_luma = round(statistics.mean(yavgs), 1) if yavgs else 128.0
    mean_sat = round(statistics.mean(satavgs), 1) if satavgs else 40.0

    ln = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", ln.stderr, re.S)
    lufs = round(float(json.loads(m.group(0))["input_i"]), 2) if m else None

    aspect_mode = "9:16_shorts" if h > w else "16:9_landscape"
    if h > w and 35.0 <= mean_luma <= 115.0:
        style_guess = "ricks_painted_3d"
    elif mean_luma <= 75.0:
        style_guess = "3d_dark_studio"
    elif mean_luma >= 165.0:
        style_guess = "warm_paper_explainer"
    else:
        style_guess = "mixed_cinematic"

    stem = src.stem
    grid_path = out_dir / f"luoi_12_{stem}.jpg"
    tile_w, tile_h = (270, 480) if h > w else (400, 224)
    step_s = max(0.35, dur / 12.2)
    vf = f"fps=1/{step_s:.4f},scale={tile_w}:{tile_h},tile=4x3"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(grid_path)],
        check=True,
    )
    try:
        from PIL import Image, ImageDraw
        im = Image.open(grid_path)
        dr = ImageDraw.Draw(im)
        for idx in range(12):
            cx, cy = (idx % 4) * tile_w + 8, (idx // 4) * tile_h + 8
            dr.rectangle([cx, cy, cx + 88, cy + 26], fill=(12, 16, 28))
            dr.text((cx + 8, cy + 6), f"#{idx + 1:02d} {idx * step_s:4.1f}s", fill=(255, 200, 61))
        im.save(grid_path, quality=88)
    except Exception:
        pass

    return {
        "reference_file": src.name,
        "resolution": f"{w}x{h}",
        "aspect_mode": aspect_mode,
        "duration_s": round(dur, 2),
        "shots_detected": len(shot_durs),
        "beats_per_min": beats_per_min,
        "median_shot_s": median_shot_s,
        "mean_luma_0_255": mean_luma,
        "mean_saturation": mean_sat,
        "loudness_lufs": lufs,
        "style_family_guess": style_guess,
        "contact_sheet": str(grid_path.relative_to(HERE)),
    }


def main() -> int:
    out_dir = HERE / "nhap"
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = [Path(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else sorted((HERE / "nguyen-lieu").glob("*.mp4"))
    if not targets:
        print("Chưa có file *.mp4 trong nguyen-lieu/ để đo DNA phong cách.", file=sys.stderr)
        return 1
    summary = []
    for src in targets:
        if not src.exists():
            print(f"Không tìm thấy file: {src}", file=sys.stderr)
            return 1
        dna = measure_style_dna(src, out_dir)
        dst = out_dir / f"dna_{src.stem}.json"
        dst.write_text(json.dumps(dna, ensure_ascii=False, indent=2), encoding="utf-8")
        summary.append(dna)
        print(f"✓ {src.name}: {dna['beats_per_min']} nhịp/phút · luma={dna['mean_luma_0_255']} ({dna['style_family_guess']}) -> {dna['contact_sheet']}")
    (out_dir / "dna_tong_hop.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
