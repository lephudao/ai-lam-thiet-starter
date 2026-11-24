"""Real screen-recording beat scene ("screenrec") for the motion_v2 engine.

Proof beats: a trimmed piece of an actual screen capture (Claude Code session, terminal, browser)
played inside the channel's window chrome, so viewers see the real tool, not only redrawn mock-ups.
The raw capture is never shipped as-is:

1. prepare_screen_recordings() cuts [from, to] out of the source file, blurs `redact` boxes
   (API keys, e-mails, private paths) and crops to `crop` BEFORE anything reaches the render folder,
   then re-encodes to H.264 with short GOPs so HyperFrames can seek frame-accurately.
2. screenrec() fits that span into the beat with data-playback-rate (a "⏩ x4" badge shows when the
   capture is sped up), then adds guided zooms and yellow marks so tiny UI text is readable at 1080p.

Beat fields (coordinates are fractions 0..1 of the recorded frame, `at` is a fraction of the beat):
    {"type": "screenrec", "src": "rec/claude-run.mov", "from": 12.0, "to": 30.0,
     "title": "Claude Code · Terminal", "crop": [0, 0.08, 1, 0.92], "redact": [[0.6, 0.02, 0.4, 0.05]],
     "zooms": [{"at": 0.35, "x": 0.25, "y": 0.7, "scale": 1.9, "hold": 1.5}],
     "marks": [{"at": 0.4, "x": 0.1, "y": 0.62, "w": 0.5, "h": 0.1, "text": "lệnh render"}]}
`redact` is in source-frame coordinates (applied before `crop`); zooms/marks are in cropped-frame coordinates.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from motion_kit import NAVY, YELLOW, esc, window_bar

REC_DIR = "assets/rec"
LEAD_IN_S = 0.3  # zoom/slide transitions reveal the next scene up to ~0.22 s early: start the clip before t0
MIN_RATE, MAX_RATE = 0.6, 10.0  # below 0.6 the capture looks frozen; 10 is the HyperFrames ceiling
BAR_H = 64

FOOTAGE_CSS = f"""
    .rec-win {{ background: #05060D; }}
    .rec-view {{ position: relative; overflow: hidden; }}
    .rec-zoom {{ position: absolute; inset: 0; transform-origin: 50% 50%; }}
    .rec-video {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; object-fit: cover; }}
    .rec-badge {{ position: absolute; left: 18px; top: 16px; z-index: 3; background: rgba(5,6,13,.78); color: #fff;
      font-size: 28px; font-weight: 900; padding: 6px 14px; border-radius: 10px; }}
    .rec-badge b {{ color: #FF4D6A; }}
    .rec-speed {{ position: absolute; right: 18px; top: 16px; z-index: 3; background: {YELLOW}; color: {NAVY};
      font-size: 30px; font-weight: 900; padding: 6px 16px; border-radius: 10px; }}
    .rec-mark {{ position: absolute; z-index: 2; border: 6px solid {YELLOW}; border-radius: 14px; opacity: 0;
      box-shadow: 0 0 0 4000px rgba(5,6,13,.38), 0 0 22px {YELLOW}; }}
    .rec-mark.line > span {{ top: 50%; transform: translateY(-50%); left: var(--lx, 30%); }}
    .rec-mark.line {{ border: 0; border-left: 10px solid {YELLOW}; border-radius: 0; background: rgba(255,200,61,.24);
      box-shadow: none; left: 0 !important; width: 100% !important; }}
    .rec-mark > span {{ position: absolute; left: -6px; top: calc(100% + 10px); white-space: nowrap; background: {YELLOW};
      color: {NAVY}; font-size: 30px; font-weight: 900; padding: 6px 16px; border-radius: 10px; }}
"""


# ---------------------------------------------------------------- preprocessing (ffmpeg, cached)
def _probe_size(path: Path) -> tuple[int, int]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    s = json.loads(out.stdout)["streams"][0]
    return int(s["width"]), int(s["height"])


def _box(frac: list[float], w: int, h: int) -> tuple[int, int, int, int]:
    """Fractional [x, y, w, h] -> even pixel box clamped inside the frame (yuv420 needs even sizes)."""
    x, y = int(frac[0] * w) // 2 * 2, int(frac[1] * h) // 2 * 2
    bw, bh = max(2, int(frac[2] * w) // 2 * 2), max(2, int(frac[3] * h) // 2 * 2)
    return x, y, min(bw, w - x), min(bh, h - y)


def _filter_graph(beat: dict, w: int, h: int) -> tuple[str, float]:
    """ffmpeg filter_complex: blur every redact box, then crop, then cap width at 1920. Returns (graph, aspect)."""
    chain, last = [], "0:v"
    for i, frac in enumerate(beat.get("redact", [])):
        x, y, bw, bh = _box(frac, w, h)
        r = max(1, min(24, bw // 4 - 1, bh // 4 - 1))  # boxblur: chroma radius must stay <= quarter of the box side
        chain.append(f"[{last}]split[m{i}][c{i}];[c{i}]crop={bw}:{bh}:{x}:{y},boxblur={r}:3[b{i}];[m{i}][b{i}]overlay={x}:{y}[r{i}]")
        last = f"r{i}"
    cw, ch = w, h
    if beat.get("crop"):
        x, y, cw, ch = _box(beat["crop"], w, h)
        chain.append(f"[{last}]crop={cw}:{ch}:{x}:{y}[cr]")
        last = "cr"
    chain.append(f"[{last}]scale='min(1920,iw)':-2,format=yuv420p[out]")
    return ";".join(chain), cw / ch


def prepare_screen_recordings(shots: list[dict], comp_dir: Path, media_root: Path) -> int:
    """Cut/redact/crop the media of every screenrec / film / compare beat into comp_dir/assets/rec, in place.

    Beats get `_clip` (path served by HyperFrames) and `_aspect`. Results are cached in
    media_root/_rec_cache keyed by source file identity + trim/crop/redact, so re-builds are instant.
    """
    (comp_dir / REC_DIR).mkdir(parents=True, exist_ok=True)
    n = 0
    for shot in shots:
        for beat in shot.get("beats", []):
            specs = {"screenrec": [beat], "film": [beat], "compare": [beat.get("a", {}), beat.get("b", {})]}.get(beat.get("type"), [])
            for spec in specs:
                if spec.get("src"):
                    _prepare_one(spec, shot["id"], comp_dir, media_root)
                    n += 1
    return n


IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def _prepare_one(beat: dict, shot_id: str, comp_dir: Path, media_root: Path) -> None:
    """One source file → comp_dir/assets/rec; sets `_clip` (+ `_aspect`) on the spec, or `_img` for stills."""
    cache = media_root / "_rec_cache"
    src = (media_root / beat["src"]).resolve()
    if src.suffix.lower() in IMAGE_EXT:
        dst = comp_dir / REC_DIR / f"img-{hashlib.sha1(str(src).encode()).hexdigest()[:10]}{src.suffix.lower()}"
        shutil.copy(src, dst)
        beat["_img"] = f"{REC_DIR}/{dst.name}"
        return
    if not src.exists():
        raise FileNotFoundError(f"{shot_id}: media not found: {src}")
    t_from, t_to = float(beat["from"]), float(beat["to"])
    if t_to <= t_from:
        raise ValueError(f"{shot_id}: media needs to > from ({t_from} → {t_to})")
    st = src.stat()
    spec = [str(src), st.st_size, int(st.st_mtime), t_from, t_to, beat.get("crop"), beat.get("redact")]
    key = hashlib.sha1(json.dumps(spec).encode()).hexdigest()[:16]
    clip = cache / f"{key}.mp4"
    w, h = _probe_size(src)
    graph, aspect = _filter_graph(beat, w, h)
    if not clip.exists():
        cache.mkdir(parents=True, exist_ok=True)
        print(f"  media: {shot_id} {src.name} [{t_from:.1f}s → {t_to:.1f}s]")
        tmp = clip.with_suffix(".part.mp4")  # never leave a half-written clip under the cache key
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t_from:.3f}", "-t", f"{t_to - t_from:.3f}", "-i", str(src),
             "-filter_complex", graph, "-map", "[out]", "-an", "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", "-g", "15", "-movflags", "+faststart", str(tmp)],
            check=True,
        )
        tmp.replace(clip)
    shutil.copy(clip, comp_dir / REC_DIR / clip.name)
    beat["_clip"], beat["_aspect"] = f"{REC_DIR}/{clip.name}", aspect


# ---------------------------------------------------------------- scene builder
def screenrec(bid: str, b: dict, ctx: dict) -> tuple[str, str]:
    """Window chrome around the real capture; playback rate fits the recorded span into the beat."""
    t0, dur = ctx["t0"], ctx["dur"]
    v_start = max(0.0, t0 - LEAD_IN_S)
    v_dur = dur + (t0 - v_start)
    span = float(b["to"]) - float(b["from"])
    rate = span / v_dur
    if not MIN_RATE <= rate <= MAX_RATE:
        raise ValueError(f"{b['shot']['id']}: screenrec span {span:.1f}s does not fit a {v_dur:.1f}s beat "
                         f"(speed x{rate:.2f}, allowed x{MIN_RATE}–x{MAX_RATE}): adjust from/to or the anchor phrase")
    aspect = b.get("_aspect", 16 / 9)
    sw, sh = ctx["stage"]
    win_w = int(min(sw, (sh - BAR_H) * aspect))  # sized to the stage, never scaled down: chrome text stays >= 28px
    view_h = round(win_w / aspect)
    speed = f'<div class="rec-speed">⏩ x{rate:.1f}</div>' if rate >= 1.5 else ""
    marks = ""
    for i, m in enumerate(b.get("marks", [])):
        plain = re.sub(r"\[\[|\]\]|\{\{|\}\}", "", m.get("text", ""))  # yellow pill: highlight markers would vanish
        label = f"<span>{esc(plain)}</span>" if plain else ""
        cls = "rec-mark line" if m.get("style") == "line" else "rec-mark"
        lx = f'--lx:{float(m.get("lx", 0.3)) * 100:.0f}%;' if m.get("style") == "line" else ""  # label spot inside the bar
        marks += (f'<div id="{bid}-m{i}" class="{cls}" style="{lx}left:{m["x"] * 100:.2f}%;top:{m["y"] * 100:.2f}%;'
                  f'width:{m["w"] * 100:.2f}%;height:{m["h"] * 100:.2f}%">{label}</div>')
    body = f"""
    <div class="win rec-win" style="width:{win_w}px">
      {window_bar(b.get('title', 'Quay màn hình'))}
      <div class="rec-view" style="height:{view_h}px">
        <div id="{bid}-z" class="rec-zoom" data-layout-allow-overflow>
          <video id="{bid}-v" class="clip rec-video" src="{esc(b.get('_clip', ''))}" muted playsinline
            data-start="{v_start:.3f}" data-duration="{v_dur:.3f}" data-playback-rate="{rate:.4f}" data-track-index="1"></video>
          {marks}
        </div>
        <div class="rec-badge"><b>●</b> {esc(b.get('badge', 'MÀN HÌNH THIỆT'))}</div>{speed}
      </div>
    </div>"""

    js = ""
    for z in b.get("zooms", []):
        ta = t0 + dur * float(z.get("at", 0.3))
        js += (f'tl.set("#{bid}-z", {{ transformOrigin: "{z["x"] * 100:.1f}% {z["y"] * 100:.1f}%" }}, {ta:.3f});'
               f'tl.to("#{bid}-z", {{ scale: {float(z.get("scale", 1.8)):.2f}, duration: 0.5, ease: "power2.inOut" }}, {ta:.3f});')
        if z.get("hold") is not None:  # no hold = stay zoomed until the beat ends
            js += f'tl.to("#{bid}-z", {{ scale: 1, duration: 0.45, ease: "power2.inOut" }}, {ta + 0.5 + float(z["hold"]):.3f});'
        ctx["events"].append((ta, "whoosh"))
    for i, m in enumerate(b.get("marks", [])):
        ta = t0 + dur * float(m.get("at", 0.4))
        js += (f'tl.fromTo("#{bid}-m{i}", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.3, '
               f'ease: "back.out(2)", immediateRender: false }}, {ta:.3f});')
        ctx["events"].append((ta, "pop"))
    return body, js


FOOTAGE_SCENES = {"screenrec": screenrec}
