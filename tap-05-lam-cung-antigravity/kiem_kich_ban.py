"""Kiểm nhanh video.json cho khung dọc Shorts 9:16 (dưới 0,5 giây, tự nhận môi trường .venv).

    python3 kiem_kich_ban.py              # kiểm trực tiếp video.json
    python3 kiem_kich_ban.py --hook-agy   # PreToolUse hook của Google Antigravity (.agents/hooks.json)
    python3 kiem_kich_ban.py --hook-stop  # Stop hook của Google Antigravity (.agents/hooks.json)
    python3 kiem_kich_ban.py --hook       # Tương thích PostToolUse hook của Claude Code
"""

from __future__ import annotations

import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def _ensure_venv() -> None:
    """Tự chuyển sang Python của .venv nếu người dùng chạy từ giao diện Knowledge Work không mở terminal."""
    for base in (REPO, *REPO.parents):
        cand = base / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if cand.exists() and Path(sys.executable).resolve() != cand.resolve():
            os.execv(str(cand), [str(cand), *sys.argv])


_ensure_venv()
sys.path.insert(0, str(REPO / "engine"))
if (REPO.parents[1] / "templates").exists():
    sys.path.insert(0, str(REPO.parents[1] / "templates"))

SCRIPT = HERE / "video.json"
FONT_CANDIDATES = [
    REPO / "assets" / "fonts" / "BeVietnamPro-Black.ttf",
    REPO.parents[2] / "hyperframes_pilot" / "assets" / "fonts" / "BeVietnamPro-Black.ttf",
]
SECONDS_RANGE = (48, 72)
SYLLABLES_PER_S = {"edge": 3.8, "gemini": 3.0}
MAX_WORDS_PER_SHOT = 30
ALLOWED_9X16_TYPES = {"kinetic", "big_number", "kpi", "chapter"}
KINETIC_PX = {"xl": 96, "l": 76, "m": 60}
STAGE_W_9X16 = 853
FIT = 0.92


def _plain(s: str) -> str:
    return re.sub(r"\[\[|\]\]|\{\{|\}\}", "", str(s))


@lru_cache(maxsize=None)
def _font(px: int):
    from PIL import ImageFont
    for fp in FONT_CANDIDATES:
        if fp.exists():
            return ImageFont.truetype(str(fp), px)
    return ImageFont.load_default()


def speaking_rate() -> float:
    cfg = HERE / "voice.yaml"
    m = re.search(r"^\s*provider:\s*(\w+)", cfg.read_text(encoding="utf-8"), re.M) if cfg.exists() else None
    return SYLLABLES_PER_S.get(m.group(1).lower() if m else "edge", SYLLABLES_PER_S["edge"])


def check(data: dict) -> list[str]:
    errs: list[str] = []
    if not isinstance(data, dict):
        return ["video.json phải là một object JSON chứa 'title', 'brand', 'shots'."]
    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        return ['Thiếu "shots": cần danh sách 7–10 câu thoại cho video Shorts.']
    seen, syllables, all_text = set(), 0, []
    for i, shot in enumerate(shots, 1):
        sid = shot.get("id") or f"câu {i}"
        text = (shot.get("text") or "").strip()
        if sid in seen:
            errs.append(f'{sid}: trùng "id" với câu trước → đổi id khác.')
        seen.add(sid)
        if not text:
            errs.append(f'{sid}: "text" đang trống → điền câu thoại.')
            continue
        all_text.append(text)
        n_words = len(text.split())
        syllables += n_words
        if n_words > MAX_WORDS_PER_SHOT:
            errs.append(f"{sid}: câu dài {n_words} chữ (tối đa {MAX_WORDS_PER_SHOT} chữ cho Shorts) → tách thành 2 câu ngắn.")
        if re.search(r"\bthật\b", text.lower()) and not re.search(r"\b(sự|chân|thành)\s+thật\b", text.lower()):
            errs.append(f'{sid}: dùng chữ "thật" → đổi sang "thiệt" theo chuẩn kênh (trừ sự thật / chân thật / thành thật).')
        beats = shot.get("beats") or []
        if not beats:
            errs.append(f'{sid}: thiếu "beats" → thêm 1–2 nhịp hình.')
        for j, b in enumerate(beats, 1):
            where = f"{sid} nhịp {j}"
            kind = b.get("type")
            if kind not in ALLOWED_9X16_TYPES:
                errs.append(f'{where}: "type": "{kind}" dễ tràn khung dọc Shorts 9:16 → chỉ chọn: kinetic, big_number, kpi, chapter.')
                continue
            at = b.get("at")
            if j == 1 and at:
                errs.append(f'{where}: nhịp đầu tiên của câu không cần "at" → bỏ trường "at".')
            elif j > 1 and not at:
                errs.append(f'{where}: nhịp thứ {j} thiếu "at" → chép nguyên văn 2–4 chữ trong "text".')
            elif at and at not in text:
                errs.append(f'{where}: cụm "at": "{at}" không khớp nguyên văn trong "text".')
            if kind == "kinetic":
                lines = b.get("lines") or []
                if not lines or len(lines) > 3:
                    errs.append(f"{where}: kinetic trên Shorts cần 1–3 dòng chữ (hiện có {len(lines)} dòng).")
                if b.get("align") != "center":
                    errs.append(f'{where}: kinetic trên Shorts 9:16 cần đặt "align": "center" để chữ cân giữa vùng an toàn.')
                px = KINETIC_PX.get(b.get("size", "l"), 76)
                room = STAGE_W_9X16 * FIT
                for line in lines:
                    w = _font(px).getlength(_plain(line))
                    if w > room:
                        errs.append(f'{where}: dòng "{_plain(line)}" rộng {w:.0f}px > vùng an toàn {room:.0f}px → ngắt dòng hoặc giảm "size" xuống "m".')
            elif kind == "kpi":
                items = b.get("items") or []
                if not 1 <= len(items) <= 2:
                    errs.append(f"{where}: kpi trên Shorts 9:16 tối đa 2 ô xếp dọc (hiện có {len(items)} ô) → tách bớt hoặc dùng big_number.")
            elif kind == "chapter":
                w = _font(84).getlength(_plain(b.get("title", "")))
                if w > STAGE_W_9X16 * FIT * 1.8:
                    errs.append(f'{where}: tiêu đề chapter quá dài trên khung dọc → rút gọn còn 3–5 chữ.')

    joined = " ".join(all_text).lower()
    total_w = max(1, len(re.findall(r"\w+", joined)))
    ban_ratio = 100.0 * len(re.findall(r"\bbạn\b", joined)) / total_w
    if ban_ratio < 3.0:
        errs.append(f'Tỉ lệ chữ "bạn" hiện là {ban_ratio:.1f}/100 chữ (cần >= 3.0) → thêm cách xưng "bạn" tự nhiên với người xem.')
    rate = speaking_rate()
    est = syllables / rate
    lo, hi = SECONDS_RANGE
    if not lo <= est <= hi:
        errs.append(f"Thời lượng ước tính {est:.0f} giây ({syllables} chữ), cần {lo}–{hi} giây → "
                    f"{'thêm' if est < lo else 'bớt'} khoảng {abs(est - (lo + hi) / 2) * rate:.0f} chữ.")
    return errs


def load_text(raw: str, name: str = "video.json") -> tuple[dict | None, list[str]]:
    try:
        return json.loads(raw), []
    except json.JSONDecodeError as e:
        return None, [f"{name} lỗi cú pháp JSON ở dòng {e.lineno}, cột {e.colno}: {e.msg}."]


def _hook_agy() -> int:
    event = json.load(sys.stdin)
    tc = event.get("toolCall") or {}
    name = tc.get("name", "")
    args = tc.get("args") or {}
    target = Path(args.get("Path") or args.get("TargetFile") or "")
    if target.name != SCRIPT.name:
        print(json.dumps({"decision": "allow"}))
        return 0
    if name in ("write_file", "write_to_file"):
        proposed = args.get("Content") if "Content" in args else args.get("CodeContent", "")
    elif name in ("edit_file", "replace_file_content") and target.exists():
        cur = target.read_text(encoding="utf-8")
        old = args.get("Target") if "Target" in args else args.get("TargetContent", "")
        new = args.get("Replacement") if "Replacement" in args else args.get("ReplacementContent", "")
        if not old or old not in cur:
            print(json.dumps({"decision": "allow"}))
            return 0
        proposed = cur.replace(old, new)
    else:
        print(json.dumps({"decision": "allow"}))
        return 0
    data, errs = load_text(proposed, target.name)
    errs = errs or check(data)
    if errs:
        msg = "Máy kiểm Shorts 9:16 (kiem_kich_ban.py) phát hiện lỗi trong video.json — hãy sửa ngay:\n- " + "\n- ".join(errs)
        print(json.dumps({"decision": "deny", "reason": msg}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def _hook_stop() -> int:
    event = json.load(sys.stdin)
    if event.get("continuationActive") or event.get("terminationReason") != "NO_TOOL_CALL" or not SCRIPT.exists():
        print(json.dumps({"decision": "allow"}))
        return 0
    data, errs = load_text(SCRIPT.read_text(encoding="utf-8"))
    errs = errs or check(data)
    if errs:
        msg = "video.json vẫn còn lỗi chưa đạt máy kiểm Shorts 9:16 — hãy sửa trước khi kết thúc:\n- " + "\n- ".join(errs)
        print(json.dumps({"decision": "continue", "reason": msg}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def main() -> int:
    if "--hook-agy" in sys.argv:
        return _hook_agy()
    if "--hook-stop" in sys.argv:
        return _hook_stop()
    if "--hook" in sys.argv:
        event = json.load(sys.stdin)
        edited = (event.get("tool_input") or {}).get("file_path", "")
        if Path(edited).name != SCRIPT.name:
            return 0
        data, errs = load_text(Path(edited).read_text(encoding="utf-8"))
        errs = errs or check(data)
        if errs:
            print("kiem_kich_ban.py báo lỗi:\n- " + "\n- ".join(errs), file=sys.stderr)
            return 2
        return 0
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SCRIPT
    data, errs = load_text(path.read_text(encoding="utf-8"), path.name)
    errs = errs or check(data)
    if errs:
        print(f"{len(errs)} lỗi trong {path.name}:\n- " + "\n- ".join(errs))
        return 1
    print(f"{path.name} đạt chuẩn Shorts 9:16: {len(data['shots'])} câu thoại, chữ và bố cục đều nằm gọn trong vùng an toàn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
