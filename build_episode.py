"""Lối tắt cho Tập 1 (giữ cho đúng lệnh trong mô tả video cũ): chạy tap-01-video-bang-code/build_episode.py."""

import runpy
import sys
from pathlib import Path

target = Path(__file__).resolve().parent / "tap-01-video-bang-code" / "build_episode.py"
print("Tập 1 đã chuyển vào thư mục tap-01-video-bang-code/ — đang chạy ở đó…")
sys.argv[0] = str(target)
runpy.run_path(str(target), run_name="__main__")
