"""Tập 6 · Kiểm nhanh ban_dung.json (<0,5s) & gác cửa cho cả Antigravity lẫn Claude Code.

    python3 kiem_ban_dung.py              # kiểm trực tiếp ban_dung.json
    python3 kiem_ban_dung.py --hook-agy   # PreToolUse hook cho Google Antigravity (.agents/hooks.json)
    python3 kiem_ban_dung.py --hook-stop  # Stop hook cho Google Antigravity (.agents/hooks.json)
    python3 kiem_ban_dung.py --hook       # PostToolUse hook cho Claude Code (.claude/settings.json)
"""

from __future__ import annotations

import json
import os
import re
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
sys.path.insert(0, str(REPO / "engine"))
if (REPO.parents[1] / "templates").exists():
    sys.path.insert(0, str(REPO.parents[1] / "templates"))

from screenrec_marks import check_mark_layout  # noqa: E402

PLAN = HERE / "ban_dung.json"
BOC_THO = HERE / "nhap" / "ban_boc_tho.json"
ALLOWED_TYPES = {"screenrec", "kinetic", "big_number", "kpi", "checklist", "flow", "chapter"}
GRAPHIC_TYPES = {"kinetic", "big_number", "kpi", "checklist", "flow", "chapter"}


def _check_thiet_rule(text: str, where: str, errs: list[str]) -> None:
    low = text.lower()
    if re.search(r"\bthật\b", low) and not re.search(r"\b(sự|chân|thành)\s+thật\b", low):
        errs.append(f'{where}: dùng chữ "thật" trên thẻ đồ họa -> đổi sang "thiệt" theo chuẩn kênh.')


def check(data: dict) -> list[str]:
    errs: list[str] = []
    if not isinstance(data, dict):
        return ['ban_dung.json phải là JSON object chứa "title", "source", "shots".']
    src_rel = data.get("source") or "nguyen-lieu/quay_tho.mp4"
    src = HERE / src_rel
    if not src.exists():
        errs.append(f'Không thấy file video gốc "{src_rel}".')
    shots = data.get("shots")
    if not isinstance(shots, list) or len(shots) < 3:
        return ['Cần ít nhất 3 đoạn "shots" đã cắt sạch từ video gốc trong ban_dung.json.']

    boc = json.loads(BOC_THO.read_text(encoding="utf-8")) if BOC_THO.exists() else None
    raw_dur = float(boc["raw_duration_s"]) if boc else 600.0
    bad_takes = [s for s in (boc or {}).get("segments", []) if s.get("goi_y_bo")]
    long_silences = [s for s in (boc or {}).get("silences", []) if float(s.get("dur", 0)) >= 0.95]

    seen_ids: set[str] = set()
    prev_end = 0.0
    n_screenrec, n_graphic = 0, 0

    for i, shot in enumerate(shots, 1):
        sid = shot.get("id") or f"doan_{i}"
        if sid in seen_ids:
            errs.append(f'{sid}: trùng "id" với đoạn trước.')
        seen_ids.add(sid)
        clip = shot.get("clip")
        if not (isinstance(clip, list) and len(clip) == 2 and all(isinstance(x, (int, float)) for x in clip)):
            errs.append(f'{sid}: thiếu "clip": [giây_đầu, giây_cuối] trích từ video gốc.')
            continue
        t0, t1 = float(clip[0]), float(clip[1])
        if not (0.0 <= t0 < t1 <= raw_dur + 0.2):
            errs.append(f"{sid}: mốc clip [{t0}, {t1}] nằm ngoài độ dài video gốc ({raw_dur}s).")
        if t1 - t0 < 1.2:
            errs.append(f"{sid}: đoạn clip [{t0}, {t1}] quá ngắn ({t1 - t0:.2f}s < 1.2s).")
        if t0 < prev_end - 0.05:
            errs.append(f"{sid}: mốc bắt đầu {t0}s lùi chồng lên đoạn trước (kết thúc ở {prev_end}s).")
        prev_end = max(prev_end, t1)

        if not shot.get("cho_phep_nhap"):
            for bt in bad_takes:
                ov = min(t1, float(bt["to"])) - max(t0, float(bt["from"]))
                if ov >= 0.45:
                    errs.append(f"{sid}: clip [{t0}, {t1}] vẫn dính đoạn nói vấp #{bt['idx']} ({bt['from']}s–{bt['to']}s: \"{bt['text'][:45]}...\") -> hãy cắt bỏ đoạn nháp này.")
        for sil in long_silences:
            if t0 + 0.15 <= float(sil["from"]) and float(sil["to"]) <= t1 - 0.15:
                errs.append(f"{sid}: clip [{t0}, {t1}] nuốt nguyên khoảng lặng chết {sil['dur']}s ({sil['from']}s–{sil['to']}s) -> tách thành 2 đoạn quanh khoảng lặng.")

        text = (shot.get("text") or "").strip()
        if not text:
            errs.append(f'{sid}: thiếu "text" (lời nói của đoạn clip dùng để căn nhịp B-roll và xuất phụ đề .srt).')
        beats = shot.get("beats") or []
        if not beats:
            errs.append(f'{sid}: thiếu "beats" -> cần ít nhất 1 nhịp screenrec hoặc thẻ B-roll.')
        for j, b in enumerate(beats, 1):
            where = f"{sid} nhịp {j}"
            kind = b.get("type")
            if kind not in ALLOWED_TYPES:
                errs.append(f'{where}: kiểu "{kind}" không hợp lệ -> chỉ dùng {sorted(ALLOWED_TYPES)}.')
                continue
            n_screenrec += int(kind == "screenrec")
            n_graphic += int(kind in GRAPHIC_TYPES)
            at = b.get("at")
            if j == 1 and at:
                errs.append(f'{where}: nhịp đầu tiên của đoạn không đặt trường "at".')
            elif j > 1 and not at:
                errs.append(f'{where}: nhịp thứ {j} phải có "at" chép nguyên văn 2–4 chữ trong "text".')
            elif isinstance(at, str) and text and at not in text:
                errs.append(f'{where}: cụm "at": "{at}" không khớp nguyên văn trong "text" của {sid}.')
            for fld in ("title", "sub", "caption", "label"):
                if b.get(fld):
                    _check_thiet_rule(str(b[fld]), where, errs)
            for line in b.get("lines") or []:
                _check_thiet_rule(str(line), where, errs)
            if kind == "screenrec" and b.get("marks"):
                errs.extend(check_mark_layout(where, b["marks"], 1560.0, 820.0) or [])

    if n_screenrec == 0:
        errs.append("Bản dựng chưa có cảnh quay màn hình gốc (screenrec) nào -> giữ ít nhất 2–3 cảnh video thật.")
    if n_graphic < 2:
        errs.append("Bản dựng có quá ít thẻ B-roll đồ họa (< 2 nhịp) -> chèn thêm kpi, big_number, checklist hoặc kinetic ở từ khóa đắt.")
    return errs


def load_text(raw: str, name: str = "ban_dung.json") -> tuple[dict | None, list[str]]:
    try:
        return json.loads(raw), []
    except json.JSONDecodeError as e:
        return None, [f"{name} lỗi cú pháp JSON ở dòng {e.lineno}, cột {e.colno}: {e.msg}."]


def _hook_agy() -> int:
    ev = json.load(sys.stdin)
    tc = ev.get("toolCall") or {}
    name, args = tc.get("name", ""), tc.get("args") or {}
    target = Path(args.get("Path") or args.get("TargetFile") or "")
    if target.name != PLAN.name:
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
        print(json.dumps({"decision": "deny", "reason": "Máy kiểm bản dựng (kiem_ban_dung.py) chặn lỗi:\n- " + "\n- ".join(errs)}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def _hook_stop() -> int:
    ev = json.load(sys.stdin)
    if ev.get("continuationActive") or ev.get("terminationReason") != "NO_TOOL_CALL" or not PLAN.exists():
        print(json.dumps({"decision": "allow"}))
        return 0
    data, errs = load_text(PLAN.read_text(encoding="utf-8"))
    errs = errs or check(data)
    if errs:
        print(json.dumps({"decision": "continue", "reason": "ban_dung.json còn lỗi chưa sửa:\n- " + "\n- ".join(errs)}, ensure_ascii=False))
        return 0
    print(json.dumps({"decision": "allow"}))
    return 0


def main() -> int:
    if "--hook-agy" in sys.argv:
        return _hook_agy()
    if "--hook-stop" in sys.argv:
        return _hook_stop()
    if "--hook" in sys.argv:
        ev = json.load(sys.stdin)
        edited = (ev.get("tool_input") or {}).get("file_path", "")
        if Path(edited).name != PLAN.name:
            return 0
        data, errs = load_text(Path(edited).read_text(encoding="utf-8"))
        errs = errs or check(data)
        if errs:
            print("kiem_ban_dung.py báo lỗi:\n- " + "\n- ".join(errs), file=sys.stderr)
            return 2
        return 0
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else PLAN
    data, errs = load_text(path.read_text(encoding="utf-8"), path.name)
    errs = errs or check(data)
    if errs:
        print(f"{len(errs)} lỗi trong {path.name}:\n- " + "\n- ".join(errs))
        return 1
    total_s = sum(float(s["clip"][1]) - float(s["clip"][0]) for s in data["shots"])
    print(f"{path.name} đạt chuẩn: {len(data['shots'])} đoạn sạch ({total_s:.1f}s), 0 câu vấp, 0 khoảng lặng chết.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
