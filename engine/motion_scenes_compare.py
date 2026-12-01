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

from motion_kit import BORDER, NAVY, YELLOW, esc, rich
from motion_scenes_footage import LEAD_IN_S, MAX_RATE, MIN_RATE
from motion_styles import _dots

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
    /* device: "laptop" / "ipad" — the finished film plays inside a device frame on Thiệt's dot-grid studio canvas
       so the viewer reads it as the product. Plain CSS only (keeps GPU fast capture). */
    .film-device {{
      position: absolute; inset: 0;
      background-color: {NAVY};
      background-image: radial-gradient(ellipse 68% 56% at 50% 47%, rgba(45,91,255,.22) 0%, rgba(28,32,64,.55) 48%, rgba(17,20,39,0) 78%), {_dots(BORDER)};
      background-size: 100% 100%, 40px 40px;
    }}
    .lap {{ position: absolute; left: 50%; top: 102px; width: 1336px; transform: translateX(-50%); }}
    .lap-screen {{
      position: relative; width: 1336px; height: 780px;
      background: linear-gradient(180deg, #16192B 0%, #090B14 100%);
      border: 4px solid #5A6594; border-bottom-color: #2A304D;
      border-radius: 28px 28px 6px 6px;
      box-shadow: 0 32px 70px rgba(0,0,0,.65), inset 0 1px 0 rgba(255,255,255,.18);
    }}
    .lap-screen video {{
      position: absolute; left: 24px; top: 28px; width: 1280px; height: 720px;
      object-fit: contain; border-radius: 6px; background: #000;
      border: 1px solid rgba(255,255,255,.08);
    }}
    .lap-cam {{
      position: absolute; left: 50%; top: 9px; width: 10px; height: 10px; margin-left: -5px;
      border-radius: 50%; background: #232946; border: 2px solid #3E4772;
    }}
    .lap-cam::after {{
      content: ""; position: absolute; left: 16px; top: 1px; width: 6px; height: 6px;
      border-radius: 50%; background: #3AD97A;
    }}
    .lap-prog {{
      position: absolute; left: 24px; top: 755px; width: 1280px; height: 4px;
      border-radius: 2px; background: rgba(255,255,255,.14); overflow: hidden;
    }}
    .lap-prog i {{ display: block; height: 100%; width: 0%; background: {YELLOW}; border-radius: 2px; }}
    .lap-base {{
      position: relative; width: 1516px; height: 28px; margin-left: -90px;
      border-radius: 3px 3px 26px 26px;
      background: linear-gradient(180deg, #EEF1FA 0%, #B8C1DC 52%, #7882A4 100%);
      box-shadow: 0 22px 38px rgba(0,0,0,.55);
    }}
    .lap-base i {{
      position: absolute; left: 50%; top: 0; width: 220px; height: 11px; margin-left: -110px;
      border-radius: 0 0 12px 12px; background: #646D8C;
    }}
    .ipad {{
      position: absolute; left: 50%; top: 108px; width: 1344px; height: 792px; transform: translateX(-50%);
      background: linear-gradient(180deg, #1A1E33 0%, #0B0E1A 100%);
      border: 5px solid #6B76A8; border-radius: 38px;
      box-shadow: 0 32px 70px rgba(0,0,0,.65), inset 0 1px 0 rgba(255,255,255,.2);
    }}
    .ipad video {{
      position: absolute; left: 27px; top: 31px; width: 1280px; height: 720px;
      object-fit: contain; border-radius: 12px; background: #000;
    }}
    .ipad-bar {{
      position: absolute; left: 50%; bottom: 10px; width: 180px; height: 5px; margin-left: -90px;
      border-radius: 3px; background: rgba(255,255,255,.32);
    }}
    /* device: "iphone" — 9:16 vertical Short shown playing inside a realistic iPhone 16 Pro frame on 16:9 canvas */
    .iphone {{
      position: absolute; left: 50%; top: 56px; width: 540px; height: 948px; transform: translateX(-50%);
      background: linear-gradient(165deg, #2A3048 0%, #121524 48%, #090B14 100%);
      border: 6px solid #9BA5C4; border-radius: 68px;
      box-shadow: 0 0 0 3px #3E4663, 0 36px 84px rgba(0,0,0,.78), 0 0 72px rgba(45,91,255,.28), inset 0 2px 2px rgba(255,255,255,.32);
      z-index: 2;
    }}
    .iphone::before {{
      content: ""; position: absolute; left: -11px; top: 158px; width: 5px; height: 36px;
      border-radius: 4px 0 0 4px; background: #8590B0;
      box-shadow: 0 58px 0 0 #8590B0, 0 132px 0 0 #8590B0;
    }}
    .iphone::after {{
      content: ""; position: absolute; right: -11px; top: 232px; width: 5px; height: 92px;
      border-radius: 0 4px 4px 0; background: #8590B0;
    }}
    .iphone-screen {{
      position: absolute; left: 12px; top: 12px; width: 504px; height: 912px;
      border-radius: 54px; overflow: hidden; background: #05060D;
      border: 2px solid rgba(255,255,255,.10);
    }}
    .iphone-screen video {{
      position: absolute; left: 0; top: 8px; width: 100%; height: calc(100% - 16px);
      object-fit: cover; background: #000; display: block;
    }}
    .iphone-island {{
      position: absolute; left: 50%; top: 14px; width: 138px; height: 34px; margin-left: -69px;
      border-radius: 999px; background: #04050A; border: 1.5px solid rgba(255,255,255,.14); z-index: 4;
      box-shadow: 0 4px 12px rgba(0,0,0,.65);
    }}
    .iphone-island::after {{
      content: ""; position: absolute; right: 13px; top: 9px; width: 13px; height: 13px;
      border-radius: 50%; background: radial-gradient(circle at 35% 35%, #3B6CB7 0%, #111A30 65%, #05070E 100%);
    }}
    .iphone-status {{
      position: absolute; right: 34px; top: 23px; display: flex; align-items: center; gap: 7px; z-index: 4;
    }}
    .iphone-sig {{ display: flex; align-items: flex-end; gap: 3px; height: 13px; }}
    .iphone-sig i {{ display: block; width: 3px; background: #FFFFFF; border-radius: 1.5px; }}
    .iphone-bat {{
      width: 24px; height: 12px; border: 2px solid rgba(255,255,255,.85); border-radius: 4px; padding: 1.5px;
      position: relative;
    }}
    .iphone-bat::before {{ content: ""; display: block; width: 82%; height: 100%; background: #3DDC97; border-radius: 1.5px; }}
    .iphone-bat::after {{
      content: ""; position: absolute; right: -4px; top: 2px; width: 2px; height: 4px;
      background: rgba(255,255,255,.85); border-radius: 0 1px 1px 0;
    }}
    .iphone-prog {{
      position: absolute; left: 32px; right: 32px; bottom: 20px; height: 5px;
      border-radius: 3px; background: rgba(255,255,255,.20); overflow: hidden; z-index: 4;
    }}
    .iphone-prog i {{ display: block; height: 100%; width: 0%; background: {YELLOW}; border-radius: 3px; }}
    .iphone-home {{
      position: absolute; left: 50%; bottom: 8px; width: 164px; height: 5px; margin-left: -82px;
      border-radius: 999px; background: rgba(255,255,255,.78); z-index: 4;
    }}
    .iphone-wing {{
      position: absolute; top: 50%; width: 540px; transform: translateY(-50%);
      display: flex; flex-direction: column; gap: 18px; z-index: 2;
    }}
    .iphone-wing.left {{ left: 76px; }}
    .iphone-wing.right {{ right: 76px; }}
    .iphone-pill {{
      align-self: flex-start; background: {YELLOW}; color: {NAVY}; font-size: 28px; font-weight: 900;
      padding: 8px 20px; border-radius: 999px; box-shadow: 0 10px 24px rgba(0,0,0,.42);
    }}
    .iphone-title {{ font-size: 52px; font-weight: 900; line-height: 1.12; color: #FFFFFF; }}
    .iphone-sub {{ font-size: 30px; font-weight: 800; line-height: 1.35; color: #C8D0EA; }}
    .iphone-card {{
      background: rgba(28,32,64,.92); border: 3px solid {BORDER}; border-radius: 22px; padding: 22px 26px;
      display: flex; flex-direction: column; gap: 14px; box-shadow: 0 20px 44px rgba(0,0,0,.45);
    }}
    .iphone-spec {{
      display: flex; align-items: center; gap: 14px; font-size: 30px; font-weight: 800; color: #FFFFFF;
    }}
    .iphone-spec b {{ color: {YELLOW}; font-weight: 900; }}
    .film-tag {{ position: absolute; left: 36px; bottom: 36px; font-size: 40px; font-weight: 900; color: {NAVY};
      background: {YELLOW}; padding: 8px 22px; border-radius: 12px; }}
    .film-device .film-tag {{ left: 56px; bottom: 34px; font-size: 34px; box-shadow: 0 10px 24px rgba(0,0,0,.45); }}
    @media (max-aspect-ratio: 1/1) {{
      .film-full {{ inset: 340px 135px 520px 70px; border-radius: 18px; overflow: hidden; border: 4px solid #2B3270; }}
      .lap {{ top: 380px; transform: translateX(-50%) scale(0.58); transform-origin: 50% 0; }}
      .ipad {{ top: 380px; transform: translateX(-50%) scale(0.58); transform-origin: 50% 0; }}
      .iphone {{ top: 248px; transform: translateX(-50%) scale(0.72); transform-origin: 50% 0; }}
      .iphone-wing {{ display: none; }}
      .film-tag, .film-device .film-tag {{ left: 70px; bottom: 540px; font-size: 26px; padding: 5px 14px; }}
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
    t0, dur = ctx["t0"], ctx["dur"]
    if b.get("device") == "laptop":  # Ep.04: the 60 s video Claude Code made, shown as the finished product on a laptop
        prog_js = f'tl.fromTo("#{bid}-pf", {{ width: "0%" }}, {{ width: "100%", duration: {dur:.3f}, ease: "none", immediateRender: false }}, {t0:.3f});'
        return (f'<div class="film-device"><div class="lap"><div class="lap-screen"><span class="lap-cam"></span>'
                f'{_video(f"{bid}-v", b, ctx)}<div class="lap-prog"><i id="{bid}-pf"></i></div></div>'
                f'<div class="lap-base"><i></i></div></div>{tag}</div>'), prog_js
    if b.get("device") == "ipad":
        return (f'<div class="film-device"><div class="ipad">{_video(f"{bid}-v", b, ctx)}'
                f'<span class="ipad-bar"></span></div>{tag}</div>'), ""
    if b.get("device") == "iphone":
        prog_js = (f'tl.fromTo("#{bid}-pf", {{ width: "0%" }}, {{ width: "100%", duration: {dur:.3f}, '
                   f'ease: "none", immediateRender: false }}, {t0:.3f});')
        pill = esc(b.get("badge", "ĐANG PHÁT TRÊN IPHONE"))
        head = rich(b.get("side_title", "SHORTS [[9:16]] THÀNH PHẨM"))
        sub = rich(b.get("side_sub", "Dựng bằng Google Antigravity + Gemini 4"))
        specs = b.get("specs", [
            "Khung <b>iPhone · 1080×1920</b>",
            "Giọng <b>Gemini Aoede Sài Gòn</b>",
            "Vùng an toàn Shorts <b>PASS 100%</b>",
        ])
        spec_rows = "".join(f'<div class="iphone-spec">✓ <span>{s}</span></div>' for s in specs)
        sig = '<span class="iphone-sig"><i style="height:5px"></i><i style="height:7px"></i><i style="height:10px"></i><i style="height:13px"></i></span>'
        ph_ico = ('<svg width="22" height="26" viewBox="0 0 22 26" style="vertical-align:-4px;margin-right:8px">'
                  '<rect x="2" y="1" width="18" height="24" rx="4" fill="none" stroke="#111427" stroke-width="2.8"/>'
                  '<line x1="8" y1="5" x2="14" y2="5" stroke="#111427" stroke-width="2.2" stroke-linecap="round"/>'
                  '<circle cx="11" cy="21" r="1.4" fill="#111427"/></svg>')
        left_wing = (f'<div class="iphone-wing left"><div class="iphone-pill">{ph_ico}{pill}</div>'
                     f'<div class="iphone-title">{head}</div><div class="iphone-sub">{sub}</div></div>')
        right_wing = f'<div class="iphone-wing right"><div class="iphone-card">{spec_rows}</div></div>'
        return (f'<div class="film-device">{left_wing}'
                f'<div class="iphone"><div class="iphone-screen">'
                f'<span class="iphone-island"></span>'
                f'<span class="iphone-status">{sig}<span class="iphone-bat"></span></span>'
                f'{_video(f"{bid}-v", b, ctx)}'
                f'<div class="iphone-prog"><i id="{bid}-pf"></i></div>'
                f'<span class="iphone-home"></span>'
                f'</div></div>{right_wing}{tag}</div>'), prog_js
    return f'<div class="film-full">{_video(f"{bid}-v", b, ctx)}{tag}</div>', ""


COMPARE_SCENES = {"compare": compare, "film": film}
