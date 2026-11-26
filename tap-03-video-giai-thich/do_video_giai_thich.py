"""Turn rea-video breakdowns of narrated explainer videos into numeric rules, and score our explainer against them.

Usage:
    .venv/bin/python measure_explainer_rules.py rules --ids danh-sach-video.txt
    .venv/bin/python measure_explainer_rules.py gap   --film ../../.. /out/ep03-explainer-v1
"""

from __future__ import annotations

import argparse
import json
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent

METRICS = {
    "duration_s": ("Độ dài video", "s"),
    "shots": ("Số cảnh", ""),
    "cuts_per_min": ("Cắt cảnh / phút", ""),
    "shot_median_s": ("Giây / cảnh (trung vị)", "s"),
    "shot_p90_s": ("Giây / cảnh (p90)", "s"),
    "chart_share": ("Tỉ lệ cảnh đồ thị / số lớn", ""),
    "numbers_per_min": ("Con số trên hình / phút", ""),
    "first_number_s": ("Giây hiện con số đầu tiên", "s"),
    "luma": ("Độ sáng trung bình (0–255)", ""),
    "dark_ratio": ("Tỉ lệ điểm ảnh tối", ""),
    "saturation": ("Độ bão hoà", ""),
    "hue_n": ("Số sắc màu chính / cảnh", ""),
    "flat_ratio": ("Tỉ lệ vùng phẳng", ""),
    "moving_shots": ("Tỉ lệ cảnh có chuyển động", ""),
    "voice_ratio": ("Giọng đọc phủ", ""),
    "music_ratio": ("Nhạc nền phủ", ""),
    "sfx_per_min": ("SFX / phút", ""),
}

CORE_GAP_METRICS = (
    "cuts_per_min",
    "shot_median_s",
    "chart_share",
    "luma",
    "dark_ratio",
    "voice_ratio",
    "moving_shots",
    "sfx_per_min",
)


def _median(xs: list[float]) -> float | None:
    vals = [float(x) for x in xs if x is not None]
    return round(st.median(vals), 3) if vals else None


def explainer_metrics(out_dir: Path) -> dict:
    b = json.loads((out_dir / "breakdown.json").read_text(encoding="utf-8"))
    shots = b["shots"]
    dur = float(b["summary"]["duration"])
    lens = sorted(float(s["duration"]) for s in shots)
    feat = lambda k: _median([s.get("features", {}).get(k) for s in shots])  # noqa: E731
    audio = b.get("audio", {})
    cues = [c for c in b.get("packaging", {}).get("text_cues", []) if c.get("conf", 0) >= 0.75]
    num_cues = [c for c in cues if re.search(r"\d", c.get("text", ""))]
    num_texts = {re.sub(r"\s+", " ", c["text"].strip().lower()) for c in num_cues}

    # A shot counts as a "chart / big-data card" shot when it has high flat graphic ratio AND numeric/text overlay
    chart_dur = 0.0
    for s in shots:
        s0, s1 = float(s["start"]), float(s["end"])
        fl = float(s.get("features", {}).get("flat_ratio") or 0.0)
        gr = float(s.get("features", {}).get("graphic_score") or 0.0)
        has_num = any(not (c["t1"] < s0 or c["t0"] > s1) for c in num_cues)
        if (has_num and fl >= 0.35) or gr >= 0.78:
            chart_dur += float(s["duration"])

    return {
        "duration_s": round(dur, 1),
        "shots": len(shots),
        "cuts_per_min": round((len(shots) - 1) / dur * 60, 2),
        "shot_median_s": round(st.median(lens), 2),
        "shot_p90_s": round(lens[int(0.9 * (len(lens) - 1))], 2),
        "chart_share": round(chart_dur / max(dur, 1e-6), 3),
        "numbers_per_min": round(len(num_texts) / dur * 60, 2),
        "first_number_s": round(min((float(c["t0"]) for c in num_cues), default=dur), 2),
        "luma": feat("luma"),
        "dark_ratio": feat("dark_ratio"),
        "saturation": feat("saturation"),
        "hue_n": feat("hue_n"),
        "flat_ratio": feat("flat_ratio"),
        "moving_shots": round(
            sum(1 for s in shots if (s.get("features", {}).get("moving_pair_ratio") or 0) > 0.4) / max(1, len(shots)),
            3,
        ),
        "voice_ratio": round(float((audio.get("voice") or {}).get("ratio") or 0.0), 3),
        "music_ratio": round(float((audio.get("music") or {}).get("ratio") or 0.0), 3),
        "sfx_per_min": round(len((audio.get("sfx") or {}).get("events", [])) / dur * 60, 2),
    }


def build_rules(ids_file: Path) -> dict:
    videos = []
    for line in ids_file.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        vid, kind, channel, name = (line.split() + ["", "", ""])[:4]
        d = ROOT / "out" / vid
        if not (d / "breakdown.json").exists():
            print(f"  ! thiếu breakdown: {vid} ({name})")
            continue
        videos.append({"id": vid, "kind": kind, "channel": channel, "name": name, **explainer_metrics(d)})
    groups = {k: [v for v in videos if v["kind"] == k] for k in ("hit", "flop", "vertical", "ref")}
    summary = {}
    for m in METRICS:
        row = {}
        for g, vs in groups.items():
            vals = sorted(float(v[m]) for v in vs if v.get(m) is not None)
            if vals:
                p10 = vals[max(0, int(0.1 * (len(vals) - 1)))]
                p90 = vals[min(len(vals) - 1, int(0.9 * (len(vals) - 1)))]
                row[g] = {
                    "median": _median(vals),
                    "p10": round(p10, 3),
                    "p90": round(p90, 3),
                    "min": round(vals[0], 3),
                    "max": round(vals[-1], 3),
                    "n": len(vals),
                }
        summary[m] = row
    return {"videos": videos, "rules": summary}


def print_rules(r: dict) -> None:
    print(f"\n{'Chỉ số':32} {'TRÚNG (trung vị · p10–p90)':30} {'FLOP (trung vị)':16} {'KAZ DEMO':10}")
    print("-" * 92)
    for m, (label, unit) in METRICS.items():
        row = r["rules"].get(m, {})
        h, f, k = row.get("hit"), row.get("flop"), row.get("ref")
        hs = f"{h['median']}{unit} ({h['p10']}–{h['p90']})" if h else "—"
        fs = f"{f['median']}{unit}" if f else "—"
        ks = f"{k['median']}{unit}" if k else "—"
        print(f"{label:32} {hs:30} {fs:16} {ks:10}")


def gap(rules: dict, film_dir: Path) -> list[dict]:
    ours = explainer_metrics(film_dir)
    rows = []
    for m in CORE_GAP_METRICS:
        label, unit = METRICS[m]
        ref = rules["rules"].get(m, {}).get("hit")
        if not ref or ours.get(m) is None:
            continue
        base = abs(ref["median"]) or 1e-6
        dev = (ours[m] - ref["median"]) / base
        inside = ref["min"] <= ours[m] <= ref["max"]
        ok = abs(dev) <= 0.15 or inside
        rows.append({
            "metric": m,
            "label": label,
            "ref": ref["median"],
            "range": f"{ref['min']}–{ref['max']}",
            "ours": ours[m],
            "dev_pct": round(dev * 100, 1),
            "in_range": inside,
            "pass_15": abs(dev) <= 0.15,
            "ok": ok,
        })
    rows.sort(key=lambda r: -abs(r["dev_pct"]))
    print(f"\n{'Chỉ số cốt lõi':30} {'Ref Hit':>9} {'Mình':>9} {'Lệch':>8}  {'Khoảng trúng':>14}  Đạt?")
    print("-" * 82)
    for r in rows:
        flag = "✓ (<=15%)" if r["pass_15"] else ("~ (trong khoảng)" if r["in_range"] else "✗ LỆCH")
        print(f"{r['label']:30} {r['ref']:>9} {r['ours']:>9} {r['dev_pct']:>+7.1f}%  {r['range']:>14}  {flag}")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("rules")
    a.add_argument("--ids", type=Path, default=Path(__file__).parent / "danh-sach-video.txt")
    a.add_argument("--out", type=Path, default=Path(__file__).parent / "so-do-14-video.json")
    g = sub.add_parser("gap")
    g.add_argument("--rules", type=Path, default=Path(__file__).parent / "so-do-14-video.json")
    g.add_argument("--film", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "rules":
        res = build_rules(args.ids)
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print_rules(res)
        print(f"\n→ Đã lưu {args.out.name} ({len(res['videos'])} mẫu)")
    else:
        gap(json.loads(args.rules.read_text(encoding="utf-8")), args.film)
