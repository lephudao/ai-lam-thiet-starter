"""Turn rea-video breakdowns of reference films into numeric style rules, and score our own film against them.

Why: Ep.02's thesis is "don't ask Claude whether it looks good, make it measure". Every rule in
style-a-rules.md comes from this script, never from taste.

    python do_phim.py rules --ids danh-sach-phim.txt     # gom số đo các phim đã đo → so-do-15-phim.json
    python do_phim.py gap --film out/phim-cua-ban        # so phim của bạn với trung vị phim trúng

danh-sach-phim.txt: mỗi dòng "<id youtube> <hit|flop|vertical> <kênh> <tên>"; số đo nằm ở out/<id>/breakdown.json
(tạo bằng ./do_15_phim.sh hoặc `rea-video decompose`).
"""

from __future__ import annotations

import argparse
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent  # tap-02-lam-hoat-hinh/: phim tải về nằm ở out/<id>/src.mp4

# metric name -> (label, unit). Kept small on purpose: each one must map to a knob in film.json.
METRICS = {
    "duration_s": ("Độ dài phim", "s"),
    "shots": ("Số cảnh", ""),
    "cuts_per_min": ("Cắt cảnh / phút", ""),
    "shot_median_s": ("Giây / cảnh (trung vị)", "s"),
    "shot_p90_s": ("Giây / cảnh (p90)", "s"),
    "luma": ("Độ sáng trung bình (0–255)", ""),
    "dark_ratio": ("Tỉ lệ điểm ảnh tối", ""),
    "saturation": ("Độ bão hoà", ""),
    "hue_n": ("Số sắc màu chính / cảnh", ""),
    "flat_ratio": ("Tỉ lệ vùng phẳng", ""),
    "moving_shots": ("Tỉ lệ cảnh có chuyển động", ""),
    "hard_cut_share": ("Tỉ lệ cắt thẳng", ""),
    "voice_ratio": ("Giọng nói phủ", ""),
    "music_ratio": ("Nhạc phủ", ""),
    "sfx_per_min": ("SFX / phút", ""),
    "text_cards": ("Số dòng chữ khác nhau", ""),
    "first_text_s": ("Giây xuất hiện chữ đầu tiên", "s"),
}


def _median(xs: list[float]) -> float | None:
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 3) if xs else None


def film_metrics(out_dir: Path) -> dict:
    """Per-film numbers from one breakdown.json (pixel stats are medians over shots, weighted equally)."""
    b = json.loads((out_dir / "breakdown.json").read_text())
    shots = b["shots"]
    dur = float(b["summary"]["duration"])
    lens = sorted(s["duration"] for s in shots)
    feat = lambda k: _median([s["features"].get(k) for s in shots])  # noqa: E731
    trans = b["summary"].get("transitions", {})
    n_trans = sum(v for k, v in trans.items() if k != "start") or 1
    audio = b.get("audio", {})
    cues = [c for c in b.get("packaging", {}).get("text_cues", []) if c.get("conf", 0) >= 0.8]
    texts = {c["text"].strip().lower() for c in cues if len(c["text"].strip()) >= 2}
    return {
        "duration_s": round(dur, 1),
        "shots": len(shots),
        "cuts_per_min": round((len(shots) - 1) / dur * 60, 2),
        "shot_median_s": round(st.median(lens), 2),
        "shot_p90_s": round(lens[int(0.9 * (len(lens) - 1))], 2),
        "luma": feat("luma"),
        "dark_ratio": feat("dark_ratio"),
        "saturation": feat("saturation"),
        "hue_n": feat("hue_n"),
        "flat_ratio": feat("flat_ratio"),
        "moving_shots": round(sum(1 for s in shots if (s["features"].get("moving_pair_ratio") or 0) > 0.5) / len(shots), 3),
        "hard_cut_share": round(trans.get("cut", 0) / n_trans, 3),
        "voice_ratio": (audio.get("voice") or {}).get("ratio"),
        "music_ratio": (audio.get("music") or {}).get("ratio"),
        "sfx_per_min": round(len((audio.get("sfx") or {}).get("events", [])) / dur * 60, 2),
        "text_cards": len(texts),
        "first_text_s": round(min((c["t0"] for c in cues), default=dur), 2),
    }


def build_rules(ids_file: Path) -> dict:
    films = []
    for line in ids_file.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        vid, kind, channel, name = (line.split() + ["", "", ""])[:4]
        d = ROOT / "out" / vid
        if not (d / "breakdown.json").exists():
            print(f"  thiếu breakdown: {vid} ({name}) — chạy rea-video decompose trước")
            continue
        films.append({"id": vid, "kind": kind, "channel": channel, "name": name, **film_metrics(d)})
    groups = {k: [f for f in films if f["kind"] == k] for k in ("hit", "flop", "vertical")}
    summary = {}
    for m in METRICS:
        row = {}
        for g, fs in groups.items():
            vals = [f[m] for f in fs if f.get(m) is not None]
            if vals:
                row[g] = {"median": _median(vals), "min": min(vals), "max": max(vals), "n": len(vals)}
        summary[m] = row
    return {"films": films, "rules": summary}


def print_rules(r: dict) -> None:
    print(f"\n{'Chỉ số':34} {'HIT (trung vị · min–max)':34} {'FLOP (trung vị)':16}")
    for m, (label, unit) in METRICS.items():
        row = r["rules"].get(m, {})
        h, f = row.get("hit"), row.get("flop")
        hs = f"{h['median']}{unit} · {h['min']}–{h['max']}" if h else "—"
        fs = f"{f['median']}{unit}" if f else "—"
        print(f"{label:34} {hs:34} {fs:16}")


def gap(rules: dict, film_dir: Path) -> list[dict]:
    """Our film vs hit medians, sorted by relative deviation (biggest problem first)."""
    ours = film_metrics(film_dir)
    rows = []
    for m, (label, unit) in METRICS.items():
        ref = rules["rules"].get(m, {}).get("hit")
        if not ref or ours.get(m) is None:
            continue
        base = abs(ref["median"]) or 1e-6
        dev = (ours[m] - ref["median"]) / base
        inside = ref["min"] <= ours[m] <= ref["max"]
        rows.append({"metric": m, "label": label, "ref": ref["median"], "ours": ours[m], "dev_pct": round(dev * 100, 1), "in_range": inside})
    rows.sort(key=lambda r: -abs(r["dev_pct"]))
    print(f"\n{'Chỉ số':34} {'Ref':>10} {'Mình':>10} {'Lệch':>8}  Trong khoảng hit?")
    for r in rows:
        print(f"{r['label']:34} {r['ref']:>10} {r['ours']:>10} {r['dev_pct']:>7}%  {'✓' if r['in_range'] else '✗'}")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("rules"); a.add_argument("--ids", type=Path, required=True); a.add_argument("--out", type=Path, default=Path(__file__).parent / "so-do-15-phim.json")
    g = sub.add_parser("gap"); g.add_argument("--rules", type=Path, default=Path(__file__).parent / "so-do-15-phim.json"); g.add_argument("--film", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "rules":
        res = build_rules(args.ids)
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2))
        print_rules(res)
        print(f"\n→ {args.out}  ({len(res['films'])} phim)")
    else:
        gap(json.loads(args.rules.read_text()), args.film)
