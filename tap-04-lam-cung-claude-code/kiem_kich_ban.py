"""Kiểm nhanh video.json trước khi đọc giọng hay dựng hình (không cần mạng, chạy dưới 1 giây).

    python kiem_kich_ban.py              # kiểm video.json, in từng lỗi kèm cách sửa
    python kiem_kich_ban.py --hook       # chế độ hook của Claude Code (xem .claude/settings.json)

Ở chế độ --hook, Claude Code gửi JSON mô tả lần sửa file qua stdin. Chỉ khi file vừa sửa là video.json
mới kiểm; có lỗi thì in ra stderr và thoát mã 2 để Claude đọc được lỗi và tự sửa tiếp.
"""

from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "engine"))

SCRIPT = HERE / "video.json"
FONT = REPO / "assets" / "fonts" / "BeVietnamPro-Black.ttf"
SECONDS_RANGE = (50, 70)    # ước lượng trước khi đọc giọng; độ dài thiệt in ra sau khi đọc
# Chữ/giây theo giọng trong voice.yaml (`tts.provider`), tính cả chỗ nghỉ. Đo trên video mẫu 200 chữ:
# Edge vi-VN-NamMinhNeural "+6%" = 53,1 giây (26/11/2026); Gemini Aoede dặn giọng Sài Gòn = 67 giây (27/11/2026).
SYLLABLES_PER_S = {"edge": 3.8, "gemini": 3.0}
MAX_WORDS_PER_SHOT = 32     # câu dài hơn: giọng đọc dễ hụt hơi, hình đứng lâu
KINETIC_PX = {"xl": 96, "l": 76, "m": 60}  # cỡ chữ .kin-line trong engine/motion_styles.py
FIT = 0.94                  # chừa lề: mọi khung hình đều zoom chậm vào giữa


def _plain(s: str) -> str:
    return re.sub(r"\[\[|\]\]|\{\{|\}\}", "", s)


@lru_cache(maxsize=None)
def _font(px: int):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT), px)


def _stage_width(beat_type: str, host: dict) -> int:
    from motion_composer import DEFAULT_HOST_POS, _layout
    pos = host.get("pos") or DEFAULT_HOST_POS.get(beat_type, "corner")
    x0, _, x1, _ = _layout(1920, 1080)[pos]["stage"]
    return x1 - x0


def speaking_rate() -> float:
    """Chữ/giây của giọng đang chọn trong voice.yaml (mặc định Edge)."""
    cfg = HERE / "voice.yaml"
    m = re.search(r"^\s*provider:\s*(\w+)", cfg.read_text(encoding="utf-8"), re.M) if cfg.exists() else None
    return SYLLABLES_PER_S.get(m.group(1).lower() if m else "edge", SYLLABLES_PER_S["edge"])


def check(data: dict) -> list[str]:
    """Danh sách lỗi (rỗng = đạt). Mỗi lỗi nói rõ chỗ sai và cách sửa."""
    from motion_composer import SCENES

    errs: list[str] = []
    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        return ['Thiếu "shots": cần một danh sách câu thoại, mỗi câu có "id", "text", "beats".']
    seen, syllables = set(), 0
    for i, shot in enumerate(shots, 1):
        sid = shot.get("id") or f"câu {i}"
        text = (shot.get("text") or "").strip()
        if sid in seen:
            errs.append(f'{sid}: trùng "id" với câu khác → đặt id khác.')
        seen.add(sid)
        if not text:
            errs.append(f'{sid}: "text" trống → viết câu thoại cho câu này.')
            continue
        n_words = len(text.split())
        syllables += n_words
        if n_words > MAX_WORDS_PER_SHOT:
            errs.append(f"{sid}: câu dài {n_words} chữ (tối đa {MAX_WORDS_PER_SHOT}) → tách làm 2 câu.")
        beats = shot.get("beats") or []
        if not beats:
            errs.append(f'{sid}: chưa có "beats" (hình) → thêm ít nhất 1 nhịp hình.')
        for j, b in enumerate(beats, 1):
            where = f"{sid} nhịp {j}"
            kind = b.get("type")
            if kind not in SCENES:
                errs.append(f'{where}: "type": "{kind}" không có → chọn một trong: kinetic, big_number, checklist, flow, kpi, chapter.')
                continue
            at = b.get("at")
            if j == 1 and at:
                errs.append(f'{where}: nhịp đầu tiên của câu không cần "at" → xoá "at".')
            elif j > 1 and not at:
                errs.append(f'{where}: thiếu "at" → chép một cụm từ có trong "text" để hình đổi đúng lúc giọng đọc tới đó.')
            elif at and at not in text:
                errs.append(f'{where}: "at": "{at}" không có trong câu thoại → chép đúng nguyên văn một cụm từ trong "text".')
            if kind == "kinetic":
                px = KINETIC_PX.get(b.get("size", "l"), 76)
                room = _stage_width(kind, b.get("host") or {}) * FIT
                for line in b.get("lines") or []:
                    width = _font(px).getlength(_plain(line))
                    if width > room:
                        errs.append(f'{where}: dòng chữ "{_plain(line)}" rộng {width:.0f}px, khung chỉ {room:.0f}px '
                                    f'→ ngắt thành 2 dòng hoặc đổi "size" nhỏ hơn.')
    rate = speaking_rate()
    est = syllables / rate
    lo, hi = SECONDS_RANGE
    if not lo <= est <= hi:
        errs.append(f"Cả video ước chừng {est:.0f} giây ({syllables} chữ), cần {lo}–{hi} giây → "
                    f"{'thêm' if est < lo else 'bớt'} khoảng {abs(est - (lo + hi) / 2) * rate:.0f} chữ.")
    return errs


def load(path: Path) -> tuple[dict | None, list[str]]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except json.JSONDecodeError as e:
        return None, [f"{path.name} sai cú pháp JSON ở dòng {e.lineno}, cột {e.colno}: {e.msg} (hay gặp: thiếu dấu phẩy hoặc dư dấu phẩy cuối)."]


def main() -> int:
    if "--hook" in sys.argv:
        event = json.load(sys.stdin)
        edited = (event.get("tool_input") or {}).get("file_path", "")
        if Path(edited).name != SCRIPT.name:
            return 0  # Claude sửa file khác: không có gì để kiểm
        data, errs = load(Path(edited))
        errs = errs or check(data)
        if errs:
            print("kiem_kich_ban.py báo lỗi trong video.json, sửa hết rồi mới dựng:\n- " + "\n- ".join(errs), file=sys.stderr)
            return 2
        return 0
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SCRIPT
    data, errs = load(path)
    errs = errs or check(data)
    if errs:
        print(f"{len(errs)} lỗi trong {path.name}:\n- " + "\n- ".join(errs))
        return 1
    print(f"{path.name} đạt: {len(data['shots'])} câu thoại, mọi mốc at và dòng chữ đều vừa khung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
