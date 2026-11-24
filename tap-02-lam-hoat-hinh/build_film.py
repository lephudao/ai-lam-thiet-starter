"""Tập 2 · Dựng phim hoạt hình không lời từ film.json (phim mẫu "30 NGÀY KHÔNG LƯỚT", 88 giây).

    python build_film.py --xem       # kiểm tra + chụp ảnh từng cảnh vào out/anh-cảnh/ (nhanh, chưa xuất video)
    python build_film.py             # xuất out/phim.mp4 (16:9)
    python build_film.py --doc       # xuất bản dọc 9:16 out/phim-doc.mp4 (đăng Shorts)

Nhạc: đặt file vào nhac/nhac-phim.mp3 (không có thì phim chỉ có tiếng động).
Nhân vật: engine/film_head.py (đổi màu áo, vẽ lại đầu). Tư thế: engine/film_rig.py → POSES.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
REPO = EP.parent
sys.path.insert(0, str(REPO / "engine"))

from film_audio import mix_film_audio  # noqa: E402
from film_composer import build_film_html  # noqa: E402

HYPERFRAMES = ["npx", "--yes", "hyperframes@0.9.71"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xem", action="store_true", help="chỉ kiểm tra + chụp ảnh từng cảnh, chưa xuất video")
    ap.add_argument("--doc", action="store_true", help="khung dọc 1080x1920 (Shorts)")
    args = ap.parse_args()

    film = json.loads((EP / "film.json").read_text(encoding="utf-8"))
    w, h = (1080, 1920) if args.doc else (1920, 1080)
    build, out = EP / ("build-doc" if args.doc else "build"), EP / "out"
    (build / "assets").mkdir(parents=True, exist_ok=True)
    out.mkdir(exist_ok=True)
    shutil.copytree(REPO / "assets" / "fonts", build / "assets" / "fonts", dirs_exist_ok=True)
    html, events = build_film_html(film, w, h)
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}, "media": {"autoProxy": False}}))
    total = round(sum(float(s["dur"]) for s in film["scenes"]), 3)
    print(f"Phim {total} giây · {len(film['scenes'])} cảnh · {len(events)} tiếng động")

    subprocess.run(HYPERFRAMES + ["check", str(build)], check=True)
    if args.xem:
        t, mids = 0.0, []
        for s in film["scenes"]:
            mids.append(f"{t + float(s['dur']) * 0.6:.2f}")
            t += float(s["dur"])
        snaps = out / ("anh-canh-doc" if args.doc else "anh-canh")
        subprocess.run(HYPERFRAMES + ["snapshot", str(build), "--at", ",".join(mids), "-o", str(snaps)], check=True)
        print(f"Ảnh từng cảnh: {snaps}  (mở contact-sheet-*.jpg để xem nhanh)")
        return

    audio = build / "am-thanh.wav"
    music = EP / film.get("music", "nhac/nhac-phim.mp3")
    if not music.exists():
        print(f"(chưa có nhạc ở {music.relative_to(EP)}: phim chỉ có tiếng động)")
    mix_film_audio(music, events, total, audio)
    silent = build / "hinh.mp4"
    subprocess.run(HYPERFRAMES + ["render", str(build), "-o", str(silent), "--fps", "30", "--quiet"], check=True)
    final = out / ("phim-doc.mp4" if args.doc else "phim.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "256k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(final)], check=True)
    print(f"Xong: {final}")


if __name__ == "__main__":
    main()
