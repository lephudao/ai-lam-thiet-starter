"""Side-by-side comparison ("compare") and full-frame playback ("film") beats for motion_v2.

compare: two panes (video clip or still) with a label pill on top, optional source credit and
stat rows under each pane — the "reference vs ours" shots of an episode, e.g.
    {"type": "compare", "a": {"src": "../../out/X/src.mp4", "from": 20, "to": 24, "label": "DISCIPLINE · 6,4 TRIỆU",
                              "credit": "Day One Films", "stats": [["Cắt/phút", "17,7"]]},
                        "b": {"src": "renders/film_v3_16x9.mp4", "from": 20, "to": 24, "label": "THIỆT · BẢN 3",
                              "tone": "good", "stats": [["Cắt/phút", "19,7"]]}}
film: one video filling the whole frame (host pos "full"), optional corner tag ("BẢN 1").
Media are prepared by motion_scenes_footage.prepare_screen_recordings (trim + H.264 short GOP, cached).
"""

from __future__ import annotations

from motion_kit import NAVY, YELLOW, esc, rich
from motion_scenes_footage import LEAD_IN_S, MAX_RATE, MIN_RATE

COMPARE_CSS = f"""
    .cmp {{ display: flex; gap: 44px; justify-content: center; align-items: center; height: 100%; }}
    .cmp-pane {{ display: flex; flex-direction: column; gap: 16px; }}
    .cmp-label {{ align-self: flex-start; font-size: 34px; font-weight: 900; padding: 8px 20px; border-radius: 12px;
      background: #2B3270; color: #fff; }}
    .cmp-label.good {{ background: {YELLOW}; color: {NAVY}; }}
    .cmp-label.bad {{ background: #C8243F; color: #fff; }}
    .cmp-view {{ position: relative; overflow: hidden; border-radius: 16px; border: 4px solid #2B3270; background: #05060D; }}
    .cmp-view video, .cmp-view img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }}
    .cmp-credit {{ position: absolute; left: 14px; bottom: 12px; font-size: 28px; font-weight: 700; color: #fff;
      background: rgba(5,6,13,.72); padding: 4px 12px; border-radius: 8px; }}
    .cmp-stat {{ display: flex; justify-content: space-between; font-size: 34px; font-weight: 800; color: #A6B0D4;
      border-bottom: 2px solid #2B3270; padding: 6px 4px; opacity: 0; }}
    .cmp-stat b {{ color: #fff; font-weight: 900; }}
    .cmp-stat.hot b {{ color: {YELLOW}; }}
    .cmp-stat.bad b {{ color: #FF5C77; }}
    .film-full {{ position: absolute; inset: 0; background: #000; }}
    .film-full video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }}
    /* device: "laptop" — the finished film plays inside a laptop screen so the viewer reads it as the product.
       Plain CSS (no filter: blur, which forces HyperFrames into slow screenshot capture). */
    .film-device {{ position: absolute; inset: 0; background: {NAVY}; }}
    .lap {{ position: absolute; left: 50%; top: 104px; width: 1320px; transform: translateX(-50%); }}
    .lap-screen {{ position: relative; height: 767px; background: #05060D; border: 3px solid #3A4060; border-radius: 30px;
      box-shadow: 0 30px 60px rgba(0,0,0,.45); }}
    .lap-screen video {{ position: absolute; left: 28px; top: 28px; width: 1258px; height: 708px; object-fit: cover;
      border-radius: 8px; background: #000; }}
    .lap-cam {{ position: absolute; left: 50%; top: 10px; width: 9px; height: 9px; margin-left: -4px; border-radius: 50%;
      background: #2B3270; }}
    .lap-base {{ position: relative; width: 1520px; height: 32px; margin-left: -100px; border-radius: 0 0 30px 30px;
      background: linear-gradient(#D7DBEA, #8C93B0); }}
    .lap-base i {{ position: absolute; left: 50%; top: 0; width: 230px; height: 13px; margin-left: -115px;
      border-radius: 0 0 14px 14px; background: #6B728E; }}
    .film-tag {{ position: absolute; left: 36px; bottom: 36px; font-size: 40px; font-weight: 900; color: {NAVY};
      background: {YELLOW}; padding: 8px 22px; border-radius: 12px; }}
    @media (max-aspect-ratio: 1/1) {{
      .film-full {{ inset: 340px 135px 520px 70px; border-radius: 18px; overflow: hidden; border: 4px solid #2B3270; }}
      .film-tag {{ left: 16px; bottom: 16px; font-size: 26px; padding: 5px 14px; }}
    }}
"""


def _video(vid: str, spec: dict, ctx: dict) -> str:
    """Timed <video> whose [from, to] span is fitted into the beat (same rule as screenrec)."""
    t0, dur = ctx["t0"], ctx["dur"]
    v_start = max(0.0, t0 - LEAD_IN_S)
    v_dur = dur + (t0 - v_start)
    rate = (float(spec["to"]) - float(spec["from"])) / v_dur
    if not MIN_RATE <= rate <= MAX_RATE:
        raise ValueError(f"{vid}: span {float(spec['to']) - float(spec['from']):.1f}s does not fit a {v_dur:.1f}s beat "
                         f"(x{rate:.2f}); adjust from/to")
    return (f'<video id="{vid}" class="clip" src="{esc(spec.get("_clip", ""))}" muted playsinline data-start="{v_start:.3f}" '
            f'data-duration="{v_dur:.3f}" data-playback-rate="{rate:.4f}" data-track-index="1"></video>')


def compare(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    sw, sh = ctx["stage"]
    pw = int((sw - 44) / 2)
    n_stats = max(len(b.get("a", {}).get("stats", [])), len(b.get("b", {}).get("stats", [])))
    ph = int(min(pw * 9 / 16, sh - 90 - n_stats * 58))
    panes, js = "", ""
    for k, side in enumerate(("a", "b")):
        p = b.get(side, {})
        media = _video(f"{bid}-{side}v", p, ctx) if p.get("_clip") else (
            f'<img src="{esc(p["_img"])}" alt="">' if p.get("_img") else "")
        credit = f'<div class="cmp-credit">Nguồn: {esc(p["credit"])}</div>' if p.get("credit") else ""
        stats = "".join(
            f'<div id="{bid}-{side}s{i}" class="cmp-stat {row[2] if len(row) > 2 else ""}"><span>{esc(row[0])}</span><b>{rich(row[1])}</b></div>'
            for i, row in enumerate(p.get("stats", [])))
        panes += (f'<div id="{bid}-{side}" class="cmp-pane" style="width:{pw}px">'
                  f'<div class="cmp-label {p.get("tone", "")}">{rich(p.get("label", ""))}</div>'
                  f'<div class="cmp-view" style="height:{ph}px">{media}{credit}</div>{stats}</div>')
        ta = ctx["t0"] + 0.12 * k
        js += (f'tl.fromTo("#{bid}-{side}", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out", '
               f'immediateRender: false }}, {ta:.3f});')
        for i in range(len(p.get("stats", []))):
            ts = ctx["t0"] + ctx["dur"] * float(b.get("stats_at", 0.3)) + 0.35 * i + 0.15 * k
            js += f'tl.to("#{bid}-{side}s{i}", {{ opacity: 1, duration: 0.25 }}, {ts:.3f});'
            ctx["events"].append((ts, "pop"))
    return f'<div class="cmp">{panes}</div>', js


def film(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    tag = f'<div class="film-tag">{esc(b["tag"])}</div>' if b.get("tag") else ""
    if b.get("device") == "laptop":  # Ep.04: the 60 s video Claude Code made, shown as the finished product on a laptop
        return (f'<div class="film-device"><div class="lap"><div class="lap-screen"><span class="lap-cam"></span>'
                f'{_video(f"{bid}-v", b, ctx)}</div><div class="lap-base"><i></i></div></div>{tag}</div>'), ""
    return f'<div class="film-full">{_video(f"{bid}-v", b, ctx)}{tag}</div>', ""


COMPARE_SCENES = {"compare": compare, "film": film}
