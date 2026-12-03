"""Tập 7 · Máy gác cửa tự động cho `boi_canh_rieng.js` & `kich_ban_3d.json` (chuẩn 1-of-1 Painted 3D World).

    python3 kiem_du_an.py              # kiểm đồng bộ cả boi_canh_rieng.js & kich_ban_3d.json
    python3 kiem_du_an.py --hook-agy   # PreToolUse hook cho Google Antigravity (.agents/hooks.json)
    python3 kiem_du_an.py --hook-stop  # Stop hook cho Google Antigravity (.agents/hooks.json)
    python3 kiem_du_an.py --hook       # PostToolUse hook cho Claude Code (.claude/settings.json)
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE / "kich_ban_3d.json"
WORLDS_JS = HERE / "boi_canh_rieng.js"

MOODS = {"shocked", "worried", "tired", "focused", "happy", "smug"}
POSES = {"stand", "walk", "point_right", "hold_prop", "head_clutch", "write_desk", "stretch_win"}
PROPS = {"none", "phone", "cup", "paper", "coin"}


def _dist3(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((float(x) - float(y)) ** 2 for x, y in zip(a, b)))


def extract_worlds_from_js(js_src: str) -> tuple[set[str], list[str]]:
    errs: list[str] = []
    if "buildCustomWorlds" not in js_src:
        errs.append("boi_canh_rieng.js: phải có `export function buildCustomWorlds(THREE, kit)`.")
    # Loại bỏ dòng chú thích // trước khi kiểm tra URL ngoài (quy tắc 1-of-1 offline)
    no_comments = re.sub(r"//.*", "", js_src)
    if re.search(r"https?://", no_comments):
        errs.append("boi_canh_rieng.js: không được tải model/ảnh/HDRI qua mạng (quy tắc 1-of-1: tạo 100% bằng code offline).")

    found: set[str] = set()
    for m in re.finditer(r'["\']?([a-zA-Z_][a-zA-Z0-9_]*)["\']?\s*:\s*\{[^}]{0,320}\bgroup\b', no_comments, re.S):
        found.add(m.group(1))
    for m in re.finditer(r'worlds(?:\.([a-zA-Z_][a-zA-Z0-9_]*)|\[["\']([a-zA-Z_][a-zA-Z0-9_]*)["\']\])\s*=', no_comments):
        found.add(m.group(1) or m.group(2))
    ret_blocks = list(re.finditer(r"\breturn\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", no_comments, re.S))
    if ret_blocks:
        tail = ret_blocks[-1].group(1)
        for m in re.finditer(r'(?:^|[,{\s])["\']?([a-zA-Z_][a-zA-Z0-9_]*)["\']?\s*(?::|,|\}|$)', tail):
            k = m.group(1)
            if k not in {"group", "bg", "fog", "amb", "point", "dust", "animate", "true", "false"}:
                found.add(k)
    if not found and not errs:
        errs.append("boi_canh_rieng.js: chưa trả về bối cảnh 3D nào trong `buildCustomWorlds` (mỗi bối cảnh cần thuộc tính `group`).")
    return found, errs


def check_3d(data: dict, valid_worlds: set[str]) -> list[str]:
    errs: list[str] = []
    if not isinstance(data, dict) or data.get("mode") != "ricks_3d_9x16":
        return ['kich_ban_3d.json: trường "mode" phải là "ricks_3d_9x16".']
    shots = data.get("shots") or []
    if not (5 <= len(shots) <= 12):
        return [f"kich_ban_3d.json: cần 5–12 cảnh (hiện có {len(shots)})."]

    all_words: list[str] = []
    prev_world = None
    prev_cam_to: list[float] | None = None

    for s in shots:
        sid = s.get("id", "?")
        txt = (s.get("text") or "").strip()
        if not txt:
            errs.append(f"{sid}: thiếu lời thoại 'text'.")
            continue
        words = txt.split()
        all_words.extend(words)
        if len(words) > 34:
            errs.append(f"{sid}: câu thoại dài {len(words)} chữ (> 34 chữ) -> gọt gọn để giữ nhịp Shorts.")
        low = txt.lower()
        if re.search(r"\bthật\b", low) and not re.search(r"\b(sự|chân|thành)\s+thật\b", low):
            errs.append(f'{sid}: dùng chữ "thật" -> đổi sang "thiệt" theo chuẩn kênh.')

        w = s.get("world")
        if valid_worlds and w not in valid_worlds:
            errs.append(
                f"{sid}: world='{w}' chưa có trong boi_canh_rieng.js (hiện có {sorted(valid_worlds)}) "
                f"-> hãy dựng bối cảnh 3D '{w}' trong boi_canh_rieng.js trước rồi gán vào kich_ban_3d.json."
            )

        actors = s.get("actors")
        if actors is not None:
            if not isinstance(actors, list) or not (1 <= len(actors) <= 4):
                errs.append(f"{sid}: 'actors' phải là danh sách 1–4 nhân vật.")
            else:
                for a_idx, ac in enumerate(actors):
                    if ac.get("mood", "worried") not in MOODS:
                        errs.append(f"{sid}.actors[{a_idx}]: mood không hợp lệ -> chọn {sorted(MOODS)}.")
                    if ac.get("pose", "stand") not in POSES:
                        errs.append(f"{sid}.actors[{a_idx}]: pose không hợp lệ -> chọn {sorted(POSES)}.")
                    if ac.get("prop", "none") not in PROPS:
                        errs.append(f"{sid}.actors[{a_idx}]: prop không hợp lệ -> chọn {sorted(PROPS)}.")
        else:
            if s.get("mood", "worried") not in MOODS:
                errs.append(f"{sid}: mood='{s.get('mood')}' không hợp lệ -> chọn {sorted(MOODS)}.")
            if s.get("pose", "stand") not in POSES:
                errs.append(f"{sid}: pose='{s.get('pose')}' không hợp lệ -> chọn {sorted(POSES)}.")
            if s.get("prop", "none") not in PROPS:
                errs.append(f"{sid}: prop='{s.get('prop')}' không hợp lệ -> chọn {sorted(PROPS)}.")

        hl = (s.get("highlight") or "").strip()
        if hl and hl.lower() not in low:
            errs.append(f'{sid}: từ khóa highlight="{hl}" không có trong lời thoại "text".')

        cam = s.get("camera") or {}
        c_from, c_to, c_look = cam.get("from"), cam.get("to"), cam.get("look")
        if not (isinstance(c_from, list) and isinstance(c_to, list) and isinstance(c_look, list)
                and len(c_from) == len(c_to) == len(c_look) == 3):
            errs.append(f"{sid}: camera cần đủ 'from', 'to', 'look' dạng [x, y, z].")
            continue
        move_d = _dist3(c_from, c_to)
        if move_d < 0.75:
            errs.append(f"{sid}: đường đi camera quá ngắn ({move_d:.2f} < 0.75) -> tăng chuyển động dolly/crane/pull-back.")
        if prev_world == w and prev_cam_to is not None and _dist3(c_from, prev_cam_to) < 0.85:
            errs.append(f"{sid}: giữ cùng bối cảnh '{w}' với cảnh trước nhưng vị trí camera nhảy quá ít -> đổi góc máy >= 0.85 để rõ vết cắt.")
        prev_world = w
        prev_cam_to = c_to

    if all_words:
        ban_cnt = sum(1 for w in all_words if re.sub(r"[^\w]", "", w.lower()) == "bạn")
        ratio = round(ban_cnt * 100.0 / len(all_words), 2)
        if ratio < 3.0:
            errs.append(f'Mật độ chữ "bạn" mới đạt {ratio}/100 từ (< 3.0) -> thêm từ "bạn" hướng thẳng người xem.')
    return errs


def _load_json(raw: str) -> tuple[dict | None, list[str]]:
    try:
        return json.loads(raw), []
    except json.JSONDecodeError as e:
        return None, [f"kich_ban_3d.json lỗi cú pháp JSON ở dòng {e.lineno}, cột {e.colno}: {e.msg}."]


def _proposed_text(name: str, args: dict, target: Path) -> str | None:
    if name in ("write_file", "write_to_file"):
        return args.get("Content") if "Content" in args else args.get("CodeContent", "")
    if name in ("edit_file", "replace_file_content") and target.exists():
        cur = target.read_text(encoding="utf-8")
        old = args.get("Target") if "Target" in args else args.get("TargetContent", "")
        new = args.get("Replacement") if "Replacement" in args else args.get("ReplacementContent", "")
        if old and old in cur:
            return cur.replace(old, new)
    return None


def _hook_agy() -> int:
    ev = json.load(sys.stdin)
    tc = ev.get("toolCall") or {}
    name, args = tc.get("name", ""), tc.get("args") or {}
    target = Path(args.get("Path") or args.get("TargetFile") or "")
    if target.name not in (PLAN.name, WORLDS_JS.name):
        print(json.dumps({"decision": "allow"}))
        return 0
    proposed = _proposed_text(name, args, target)
    if proposed is None:
        print(json.dumps({"decision": "allow"}))
        return 0
    if target.name == WORLDS_JS.name:
        _, errs = extract_worlds_from_js(proposed)
    else:
        js_txt = WORLDS_JS.read_text(encoding="utf-8") if WORLDS_JS.exists() else ""
        worlds, js_errs = extract_worlds_from_js(js_txt) if js_txt else (set(), [])
        data, j_errs = _load_json(proposed)
        errs = js_errs + (j_errs or check_3d(data, worlds))
    if errs:
        print(json.dumps({"decision": "deny", "reason": "kiem_du_an.py chặn lỗi:\n- " + "\n- ".join(errs)}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def _all_checks() -> tuple[set[str], list[str]]:
    if not WORLDS_JS.exists():
        return set(), ["Thiếu tệp boi_canh_rieng.js (nơi dựng bối cảnh 3D cho câu chuyện)."]
    if not PLAN.exists():
        return set(), ["Thiếu tệp kich_ban_3d.json."]
    worlds, js_errs = extract_worlds_from_js(WORLDS_JS.read_text(encoding="utf-8"))
    data, j_errs = _load_json(PLAN.read_text(encoding="utf-8"))
    return worlds, js_errs + (j_errs or check_3d(data, worlds))


def _hook_stop() -> int:
    ev = json.load(sys.stdin)
    if ev.get("continuationActive") or ev.get("terminationReason") != "NO_TOOL_CALL":
        print(json.dumps({"decision": "allow"}))
        return 0
    _, errs = _all_checks()
    if errs:
        print(json.dumps({"decision": "continue", "reason": "Dự án 3D còn lỗi chưa sửa:\n- " + "\n- ".join(errs)}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def _hook_claude() -> int:
    ev = json.load(sys.stdin)
    inp = ev.get("tool_input") or {}
    target = Path(inp.get("file_path") or "")
    if target.name == WORLDS_JS.name and target.exists():
        _, errs = extract_worlds_from_js(target.read_text(encoding="utf-8"))
    elif target.name == PLAN.name and target.exists():
        _, errs = _all_checks()
    else:
        return 0
    if errs:
        print(json.dumps({"decision": "block", "reason": "\n- ".join(errs)}, ensure_ascii=False))
    return 0


def main() -> int:
    if "--hook-agy" in sys.argv:
        return _hook_agy()
    if "--hook-stop" in sys.argv:
        return _hook_stop()
    if "--hook" in sys.argv:
        return _hook_claude()
    worlds, errs = _all_checks()
    if errs:
        print(f"✕ Dự án 3D còn {len(errs)} lỗi:")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"✓ ĐẠT 100% chuẩn 1-of-1 ({len(worlds)} bối cảnh 3D trong boi_canh_rieng.js + ngôn ngữ camera & kịch bản kich_ban_3d.json).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
