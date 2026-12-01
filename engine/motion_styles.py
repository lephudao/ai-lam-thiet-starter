"""CSS for the beat-based motion engine. Navy stays the master colour; section backgrounds
(ink, plum, cobalt, yellow, hazard) only rotate around it so each part of the video reads differently.
"""

from __future__ import annotations

from shorts_safe_area import safe_box
from motion_kit import BORDER, CARD, COBALT, GREEN, MUTED, NAVY, RED, WHITE, YELLOW

MONO = "Menlo, 'SF Mono', Consolas, monospace"


TALL_SAFE_INSET = 16  # px inside the Shorts safe area: the 3.5 % push-in grows a ~850 px stage by ~15 px a side
TALL_TOP_BAND = 66  # brand + step pills row (~48 px) and a gap above the 9:16 stage
# Burned-in Shorts captions: a band between the stage and the host's hair tuft (its path, control points included, reaches y 1135). The host does
# not move: lowered, its talking mouth (rig y 456-474) would sit under the Shorts title at y > 1574. Two lines of
# 44 px type fit in 130 px.
TALL_CAPTION_TOP, TALL_CAPTION_H = 1004, 130


def motion_css(width: int, height: int, has_phone: bool = False) -> str:
    return _base_css(width, height, has_phone=has_phone) + (_tall_css(width, height) if height > width else "")


def _tall_css(width: int, height: int) -> str:
    """9:16 overrides: smaller display type for the ~850 px stage, corner labels inside the Shorts safe area.

    The brand (left) and the step pills (right) share one row at the top of the safe area; at 24/22 px they
    measure ~210 + ~535 px, which fits the ~820 px between the insets (16:9 keeps 28 px in both corners).
    """
    sx0, sy0, sx1, _sy1 = safe_box(width, height, inset=TALL_SAFE_INSET)
    return f"""
    .kin-xl .kin-line {{ font-size: 96px; }} .kin-l .kin-line {{ font-size: 76px; }} .kin-m .kin-line {{ font-size: 60px; }}
    .kin-big {{ font-size: 200px; }} .chap-title {{ font-size: 84px; }} .bign-num {{ font-size: 150px; }}
    .bign {{ flex-direction: column; gap: 20px; text-align: center; }} .kpi-row, .demo3 {{ flex-direction: column; }}
    .kpi-card {{ min-width: 0; width: 100%; }} .kpi-val {{ white-space: normal; }}
    .brand {{ left: {sx0}px; right: auto; top: {sy0}px; font-size: 24px; }}
    #steps {{ left: auto; right: {width - sx1}px; top: {sy0}px; }} .step {{ font-size: 22px; padding: 6px 14px; }}
    #steps.many .step:not(.on) {{ display: none; }}
    .scap {{ position: absolute; left: {sx0}px; width: {sx1 - sx0}px; top: {TALL_CAPTION_TOP}px; height: {TALL_CAPTION_H}px;
      z-index: 28; display: none; align-items: flex-end; justify-content: center; text-align: center; }}
    .scap span {{ background: rgba(17,20,39,.86); color: #FFFFFF; font-size: 44px; font-weight: 800; line-height: 1.25;
      padding: 6px 18px; border-radius: 14px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
"""


def _dots(color: str) -> str:
    """Dot-grid tile as an SVG data URI. Same look as radial-gradient(color 2px, transparent 2px) on 40px, but
    HyperFrames does not count it as a "heavy overlay" (~40 radial-gradient scenes can capture black frames)."""
    c = color.replace("#", "%23")
    return (f"url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40'>"
            f"<circle cx='2' cy='2' r='2' fill='{c}'/></svg>\")")


def _base_css(width: int, height: int, has_phone: bool = False) -> str:
    lens_blur = " filter: blur(1.5px);" if has_phone else ""
    return f"""
    @font-face {{ font-family: 'BeVietnamPro'; src: url('assets/fonts/BeVietnamPro-Bold.ttf') format('truetype'); font-weight: 700; }}
    @font-face {{ font-family: 'BeVietnamPro'; src: url('assets/fonts/BeVietnamPro-ExtraBold.ttf') format('truetype'); font-weight: 800; }}
    @font-face {{ font-family: 'BeVietnamPro'; src: url('assets/fonts/BeVietnamPro-Black.ttf') format('truetype'); font-weight: 900; }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: {NAVY}; color: {WHITE};
      font-family: 'BeVietnamPro', -apple-system, sans-serif; font-weight: 800; }}
    #root {{ position: relative; width: {width}px; height: {height}px; overflow: hidden; }}
    #main-stage {{ position: absolute; inset: 0; overflow: hidden; }}

    /* ---------- scenes & section backgrounds ---------- */
    .scene {{ position: absolute; inset: 0; display: none; overflow: hidden; transform-origin: 50% 50%; }}
    .bg-navy {{ background: {NAVY}; background-image: {_dots(BORDER)}; background-size: 40px 40px; }}
    .bg-ink {{ background: #070912; }}
    .bg-plum {{ background: #2A1430; background-image: {_dots("#4A2550")}; background-size: 40px 40px; }}
    .bg-cobalt {{ background: {COBALT}; }}
    .bg-yellow {{ background: {YELLOW}; color: {NAVY}; }}
    .bg-hazard {{ background: {NAVY}; }}
    .bg-hazard::before, .bg-hazard::after {{ content: ""; position: absolute; left: 0; right: 0; height: 44px; z-index: 1;
      background: repeating-linear-gradient(45deg, {YELLOW} 0 34px, #0A0C18 34px 68px); }}
    .bg-hazard::before {{ top: 0; }} .bg-hazard::after {{ bottom: 0; }}
    .stage {{ position: absolute; display: flex; align-items: center; justify-content: center; }}
    .stage > * {{ flex-shrink: 0; }}

    /* ---------- persistent layers ---------- */
    .brand {{ position: absolute; right: 36px; top: 30px; z-index: 30; background: {NAVY}; border: 2px solid {BORDER};
      color: {MUTED}; font-weight: 900; font-size: 28px; padding: 6px 16px; border-radius: 999px; }}
    .brand span {{ color: {YELLOW}; }}
    #steps {{ position: absolute; left: 36px; top: 30px; z-index: 30; display: none; gap: 10px; }}
    .step {{ background: {NAVY}; border: 2px solid {BORDER}; color: {MUTED}; font-size: 28px; font-weight: 900;
      padding: 6px 16px; border-radius: 999px; }}
    .step.on {{ background: {YELLOW}; border-color: {YELLOW}; color: {NAVY}; }}
    #wipe {{ position: absolute; inset: 0; z-index: 40; display: none; background: {YELLOW}; }}
    #thiet {{ position: absolute; z-index: 25; }}
    #thiet-flip, #thiet-bob {{ width: 100%; height: 100%; }}
    .bubble {{ position: absolute; z-index: 26; background: {WHITE}; color: {NAVY}; font-size: 38px; font-weight: 900;
      padding: 18px 30px; border-radius: 28px; max-width: 620px; box-shadow: 0 14px 34px rgba(0,0,0,.4); opacity: 0; }}

    /* ---------- text helpers ---------- */
    .hl {{ color: {YELLOW}; background-image: linear-gradient(transparent 64%, rgba(255,200,61,.30) 64%);
      background-repeat: no-repeat; background-size: 100% 100%; }}
    .hl-bad {{ color: {RED}; background-image: linear-gradient(transparent 64%, rgba(255,92,119,.30) 64%);
      background-repeat: no-repeat; background-size: 100% 100%; }}
    .bg-yellow .hl {{ color: #1F44C7; background-image: linear-gradient(transparent 64%, rgba(17,20,39,.18) 64%); }}
    .bg-yellow .hl-bad {{ color: #B0102E; }}
    .w {{ display: inline-block; margin-right: 0.26em; }}
    .w:last-child {{ margin-right: 0; }}
    .ch {{ opacity: 0; }}
    .cursor {{ position: absolute; z-index: 20; transform-origin: 10px 8px; }}

    /* ---------- generic window chrome ---------- */
    .win {{ position: relative; background: {CARD}; border: 3px solid {BORDER}; border-radius: 24px; overflow: hidden;
      box-shadow: 0 26px 60px rgba(3,5,16,.6); transform-origin: 50% 50%; }}
    .win-bar {{ display: flex; align-items: center; gap: 10px; height: 64px; padding: 0 24px; background: #151935; }}
    .win-bar.light {{ background: #DDE2EF; }}
    .win-bar.light .win-title {{ color: {NAVY}; }}
    .dot {{ width: 16px; height: 16px; border-radius: 50%; display: inline-block; }}
    .dot.r {{ background: {RED}; }} .dot.y {{ background: {YELLOW}; }} .dot.g {{ background: {GREEN}; }}
    .win-title {{ margin-left: 12px; font-size: 28px; font-weight: 800; color: {MUTED}; }}

    /* ---------- chat (Claude light theme) ---------- */
    .chat-win {{ background: #FAF9F5; border-color: #D9D4C7; }}
    .chat-win .win-bar {{ background: #EFECE3; }} .chat-win .win-title {{ color: #3D3929; }}
    .chat-log {{ position: absolute; left: 40px; right: 40px; top: 84px; bottom: 170px; display: flex; flex-direction: column;
      justify-content: flex-end; gap: 18px; }}
    .bubble-user {{ align-self: flex-end; width: fit-content; max-width: 900px; overflow-wrap: anywhere; background: #E8E3D6; color: #1F1D17; font-size: 30px; font-weight: 700;
      padding: 18px 24px; border-radius: 22px; opacity: 0; line-height: 1.35; }}
    .bubble-ai {{ align-self: flex-start; width: fit-content; max-width: 960px; overflow-wrap: anywhere; background: {WHITE}; color: #1F1D17; border: 2px solid #E2DDD0;
      font-size: 30px; font-weight: 700; padding: 18px 24px; border-radius: 22px; opacity: 0; line-height: 1.35; }}
    .bubble-ai .hl {{ color: #1F44C7; background-image: none; }}
    .bubble-ai .hl-bad {{ color: #B0102E; background-image: none; }}
    .reply-bad {{ border-color: {RED}; }}
    .ai-badge {{ display: block; color: #B4532F; font-weight: 900; font-size: 28px; margin-bottom: 6px; }}
    .typing-dots {{ display: none; gap: 10px; align-self: flex-start; padding: 14px 20px; }}
    .typing-dots i {{ width: 16px; height: 16px; border-radius: 50%; background: #B4532F; display: block; }}
    .chat-input {{ position: absolute; left: 30px; right: 30px; bottom: 28px; height: 118px; background: {WHITE};
      border: 3px solid #D9D4C7; border-radius: 26px; }}
    .chat-text {{ padding: 20px 110px 20px 28px; font-size: 30px; font-weight: 700; color: #1F1D17; line-height: 1.3; }}
    .ph {{ position: absolute; left: 28px; top: 36px; font-size: 30px; font-weight: 700; color: #6E6A5E; }}
    .send-btn {{ position: absolute; right: 18px; top: 24px; width: 66px; height: 66px; border-radius: 50%; background: #B4532F;
      color: {WHITE}; font-size: 36px; font-weight: 900; display: flex; align-items: center; justify-content: center; }}
    .stamp-bad {{ position: absolute; right: 40px; top: 96px; z-index: 5; border: 7px solid {RED}; color: #C0183A; background: rgba(255,255,255,.92);
      font-size: 54px; font-weight: 900; padding: 6px 22px; border-radius: 14px; opacity: 0; }}

    /* ---------- terminal ---------- */
    .term-win {{ background: #090B16; }}
    .t-body {{ padding: 28px 40px; display: flex; flex-direction: column; gap: 20px; font-family: {MONO}; font-size: 34px; font-weight: 700; }}
    .t-row {{ opacity: 0; white-space: pre-wrap; line-height: 1.25; }}
    .t-ps {{ color: {GREEN}; margin-right: 18px; }}
    .t-cmd {{ color: {WHITE}; }} .t-out {{ color: {MUTED}; }} .t-ok {{ color: {GREEN}; }}
    .t-err {{ color: #FF7A90; }} .t-warn {{ color: {YELLOW}; }} .t-prog {{ color: {YELLOW}; }}
    .t-row .hl {{ background-image: none; }}

    /* ---------- code editor + live preview ---------- */
    .code-wrap {{ display: flex; gap: 28px; align-items: center; transform-origin: 50% 50%; }}
    .code-win {{ flex: 1; background: #0D1022; height: 100%; }}
    .c-body {{ padding: 24px 28px; display: flex; flex-direction: column; gap: 10px; font-family: {MONO}; font-size: 32px; font-weight: 700; }}
    .c-row {{ display: flex; gap: 22px; padding: 6px 10px; border-radius: 10px; }}
    .c-no {{ color: #7880A8; width: 40px; text-align: right; flex-shrink: 0; }}
    .c-txt {{ color: #E6EAFF; white-space: pre; }}
    .tok-old {{ display: inline-block; overflow: hidden; white-space: pre; vertical-align: bottom; color: {YELLOW}; }}
    .tok-new {{ color: {GREEN}; }}
    .saved-chip {{ position: absolute; right: 26px; bottom: 22px; background: #102B26; border: 2px solid {GREEN}; color: #7AF2BC;
      font-size: 28px; font-weight: 900; padding: 8px 18px; border-radius: 12px; }}
    .pv-pane {{ width: 400px; background: {CARD}; border: 3px solid {BORDER}; border-radius: 24px; padding: 24px;
      display: flex; flex-direction: column; gap: 18px; }}
    .pv-tag {{ color: #7AF2BC; font-size: 28px; font-weight: 900; }}
    .pv-box {{ height: 230px; background: #0D1022; border-radius: 16px; display: flex; align-items: center; justify-content: center; }}
    .pv-state {{ display: flex; align-items: center; justify-content: center; text-align: center; font-size: 40px; font-weight: 900; padding: 16px; }}
    .pv-new {{ color: {YELLOW}; }}
    .pv-zero {{ color: {YELLOW}; font-size: 30px; font-weight: 900; }}

    /* ---------- export dialog ---------- */
    .export-win {{ padding-bottom: 30px; }}
    .ex-row {{ display: flex; justify-content: space-between; padding: 26px 40px 10px; font-size: 36px; font-weight: 900; }}
    .ex-eta {{ color: {MUTED}; font-weight: 800; }}
    .ex-shell {{ margin: 10px 40px; height: 56px; background: #0D1022; border: 3px solid {BORDER}; border-radius: 16px; overflow: hidden; }}
    .ex-fill {{ height: 100%; width: 0; background: linear-gradient(90deg, {COBALT}, {YELLOW}); }}
    .ex-pct {{ padding: 8px 40px; font-size: 96px; font-weight: 900; color: {YELLOW}; line-height: 1.1; }}
    .done-chip {{ display: inline-block; margin-left: 40px; background: #102B26; border: 3px solid {GREEN}; color: #7AF2BC;
      font-size: 34px; font-weight: 900; padding: 10px 22px; border-radius: 14px; opacity: 0; }}
    .toast-bad {{ position: absolute; left: 40px; right: 40px; bottom: 28px; background: #2F1322; border: 3px solid {RED};
      color: #FFC2CD; font-size: 34px; font-weight: 900; padding: 18px 26px; border-radius: 16px; opacity: 0; }}

    /* ---------- NLE timeline ---------- */
    .tl-win {{ background: #0D1022; }}
    .tl-ruler {{ display: flex; justify-content: space-between; margin: 14px 30px 4px 200px; font-size: 28px; color: {MUTED}; font-family: {MONO}; }}
    .tl-tracks {{ position: relative; padding: 8px 30px 24px; }}
    .tl-tracks.with-marks {{ padding-bottom: 88px; }}
    .trk {{ display: flex; align-items: center; height: 90px; margin-bottom: 14px; }}
    .trk-lbl {{ width: 170px; flex-shrink: 0; font-size: 28px; font-weight: 900; color: {MUTED}; }}
    .trk-lane {{ position: relative; flex: 1; height: 80px; background: #151935; border-radius: 12px; }}
    .clip {{ position: absolute; top: 8px; bottom: 8px; border-radius: 10px; color: {WHITE}; font-size: 28px; font-weight: 900;
      display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; padding: 0 10px;
      text-shadow: 0 2px 0 rgba(0,0,0,.45); }}
    .clip.bad {{ outline: 5px solid {RED}; }}
    .clip.ghost {{ opacity: .5; }}
    .mute-gap {{ position: absolute; top: 0; bottom: 0; border-radius: 12px; color: {RED}; display: flex; align-items: center; justify-content: center;
      background: repeating-linear-gradient(45deg, rgba(255,92,119,.28) 0 14px, transparent 14px 28px); border: 3px dashed {RED}; }}
    .tl-over {{ position: absolute; left: 200px; right: 30px; top: 0; bottom: 0; pointer-events: none; }}
    .playhead {{ position: absolute; top: 0; bottom: 0; width: 5px; background: {YELLOW}; box-shadow: 0 0 14px {YELLOW}; }}
    .tl-mark {{ position: absolute; bottom: 14px; transform: translateX(-50%); white-space: nowrap; z-index: 3; }}
    .tl-mark span {{ background: {YELLOW}; color: {NAVY}; font-size: 28px; font-weight: 900; padding: 6px 16px; border-radius: 10px; }}
    .tl-mark.bad span {{ background: {RED}; color: {WHITE}; }}
    .tl-mark .hl, .tl-mark .hl-bad {{ color: inherit; background-image: none; }}

    /* ---------- video player ---------- */
    .player-win {{ background: #000; }}
    .pl-frame {{ position: relative; height: 470px; overflow: hidden; background: linear-gradient(180deg, #8EC5FF, #DCEBFF); }}
    .pl-ai {{ background: linear-gradient(160deg, #F7A8D8, #9B8CFF 55%, #6CE0FF); }}
    .pl-sun {{ position: absolute; right: 150px; top: 60px; width: 120px; height: 120px; border-radius: 50%; background: {YELLOW}; }}
    .pl-hill {{ position: absolute; left: -120px; bottom: -150px; width: 1000px; height: 320px; border-radius: 50%; background: #3FAE6A; }}
    .pl-person {{ position: absolute; left: 470px; bottom: 90px; width: 170px; height: 250px; border-radius: 85px 85px 24px 24px; background: {NAVY}; }}
    .pl-sub {{ position: absolute; bottom: 30px; left: 50%; transform: translateX(-50%); white-space: nowrap; font-size: 42px; font-weight: 900;
      color: {WHITE}; background: rgba(0,0,0,.72); padding: 8px 22px; border-radius: 12px; }}
    .pl-sub span {{ border-radius: 8px; padding: 0 4px; }}
    .pl-tag {{ position: absolute; left: 22px; top: 20px; background: rgba(0,0,0,.72); color: {WHITE}; font-size: 28px; font-weight: 900;
      padding: 6px 16px; border-radius: 10px; }}
    .pl-bar {{ display: flex; align-items: center; gap: 18px; padding: 18px 26px; background: #111; }}
    .pl-play {{ color: {WHITE}; font-size: 30px; }}
    .pl-seek {{ flex: 1; height: 10px; background: #444; border-radius: 6px; overflow: hidden; }}
    .pl-pos {{ height: 100%; width: 2%; background: #FF3B3B; }}
    .pl-time {{ font-size: 28px; color: #E6E6E6; font-family: {MONO}; }}

    /* ---------- phone with tiny screencast ---------- */
    .phone-wrap {{ display: flex; align-items: center; gap: 70px; transform-origin: 50% 50%; }}
    .phone {{ width: 330px; height: 640px; background: #05060D; border: 5px solid {BORDER}; border-radius: 48px; padding: 18px; flex-shrink: 0; }}
    .phone-screen {{ position: relative; width: 100%; height: 100%; background: #E9EDF5; border-radius: 30px; overflow: hidden; }}
    .tiny-ui {{ display: flex; height: 100%; }}
    .tiny-side {{ width: 46px; background: #C9D1E3; }}
    .tiny-lines {{ flex: 1; padding: 14px; display: flex; flex-direction: column; gap: 7px; }}
    .tiny-lines i {{ display: block; height: 5px; background: #8A93A8; border-radius: 2px; }}
    .lens {{ position: absolute; left: 20px; top: 120px; width: 150px; height: 150px; border-radius: 50%; border: 8px solid {YELLOW}; overflow: hidden;
      background: #E9EDF5; box-shadow: 0 10px 30px rgba(0,0,0,.45); }}
    .lens-in {{ width: 280px; transform: scale(1.7); transform-origin: 0 0;{lens_blur} }}
    .phone-note {{ display: flex; flex-direction: column; gap: 26px; max-width: 780px; }}
    .ph-l {{ font-size: 66px; font-weight: 900; line-height: 1.12; opacity: 0; }}
    .ph-s {{ font-size: 40px; font-weight: 800; color: {MUTED}; line-height: 1.3; opacity: 0; }}

    /* ---------- browser running this video ---------- */
    .browser-win {{ background: #F2F4FA; border-color: #C9D1E3; }}
    .url-bar {{ margin: 12px 24px 14px; background: {WHITE}; border-radius: 999px; padding: 10px 24px; font-size: 28px; color: #2A3150; font-weight: 800; }}
    .br-page {{ position: relative; height: 488px; margin: 0 24px 24px; border-radius: 14px; overflow: hidden; background: {NAVY}; }}
    .mini-scene {{ position: absolute; inset: 0; display: flex; align-items: center; gap: 30px; padding: 30px 40px; }}
    .mini-card {{ flex: 1; background: {CARD}; border: 3px solid {BORDER}; border-radius: 22px; padding: 30px; display: flex; flex-direction: column; gap: 18px; }}
    .mini-card b {{ font-size: 50px; font-weight: 900; line-height: 1.1; }}
    .mini-card i {{ display: block; height: 18px; background: {BORDER}; border-radius: 9px; }}
    .mini-host {{ width: 300px; height: 338px; flex-shrink: 0; }}
    .live-badge {{ position: absolute; top: 18px; right: 18px; background: #C0183A; color: {WHITE}; font-size: 28px; font-weight: 900; padding: 6px 14px; border-radius: 8px; }}
    .devtools {{ position: absolute; left: 0; right: 0; bottom: 0; height: 220px; background: #1B1C27; border-top: 4px solid #3A4160;
      padding: 14px 26px; font-family: {MONO}; font-size: 30px; }}
    .dev-tab {{ color: #8AB4FF; font-size: 28px; margin-bottom: 10px; font-family: 'BeVietnamPro'; }}
    .dev-row {{ color: #9CDCFE; margin-bottom: 8px; opacity: 0; }}

    /* ---------- file list ---------- */
    .files-win .f-body {{ padding: 22px 34px; display: flex; flex-direction: column; gap: 12px; }}
    .f-row {{ display: flex; gap: 20px; align-items: center; font-size: 32px; font-weight: 800; padding: 10px 18px; border-radius: 12px;
      background: #0D1022; opacity: 0; color: {YELLOW}; }}
    .f-name {{ color: {WHITE}; font-family: {MONO}; }}
    .f-note {{ margin-left: auto; color: {MUTED}; font-size: 28px; }}
    .dl-badge {{ position: absolute; right: 30px; bottom: 26px; background: {YELLOW}; color: {NAVY}; font-size: 32px; font-weight: 900;
      padding: 12px 22px; border-radius: 14px; opacity: 0; }}
    .dl-badge .hl {{ color: #1F44C7; background-image: none; }}

    /* ---------- snapshot frames ---------- */
    .snap-grid {{ display: grid; gap: 30px; position: relative; transform-origin: 50% 50%; }}
    .snap {{ background: {CARD}; border: 3px solid {BORDER}; border-radius: 18px; padding: 14px; opacity: 0; }}
    .snap-img {{ position: relative; background: {NAVY}; border-radius: 10px; overflow: hidden; }}
    .si-card {{ position: absolute; left: 8%; top: 18%; width: 58%; height: 50%; background: {CARD}; border: 2px solid {BORDER}; border-radius: 8px; }}
    .si-text {{ position: absolute; left: 12%; top: 30%; width: 48%; height: 11%; background: {YELLOW}; border-radius: 4px; }}
    .si-collide {{ width: 70%; }}
    .si-host {{ position: absolute; right: 6%; bottom: 0; width: 24%; height: 62%; background: {COBALT}; border-radius: 50% 50% 10% 10%; }}
    .snap-ring {{ position: absolute; opacity: 0; }}
    .ring-bad {{ left: 52%; top: 12%; width: 40%; height: 46%; border: 6px solid {RED}; border-radius: 50%; }}
    .ring-ok {{ right: 8px; top: 8px; width: 46px; height: 46px; border-radius: 50%; background: {GREEN}; }}
    .snap-cap {{ font-size: 30px; font-weight: 900; margin-top: 10px; color: {WHITE}; }}
    .snap-note {{ font-size: 28px; font-weight: 900; color: #FF8FA2; opacity: 0; }}
    .eye-lens {{ position: absolute; left: 0; top: 0; color: {YELLOW}; background: rgba(17,20,39,.85); border: 5px solid {YELLOW}; border-radius: 50%; padding: 20px; z-index: 4; }}

    /* ---------- kinetic headline ---------- */
    .kin {{ width: 100%; display: grid; grid-template-columns: 1fr auto; align-items: center; column-gap: 50px; max-width: 100%; }}
    .kin .kicker {{ grid-column: 1 / -1; justify-self: start; }}
    .align-center {{ text-align: center; }}
    .align-center .kicker {{ justify-self: center; }}
    .kicker {{ display: inline-block; background: #262010; border: 3px solid {YELLOW}; color: {YELLOW}; font-size: 32px; font-weight: 900;
      padding: 8px 20px; border-radius: 12px; margin-bottom: 26px; }}
    .bg-yellow .kicker {{ background: {NAVY}; border-color: {NAVY}; }}
    .kin-line {{ line-height: 1.14; font-weight: 900; }}
    .kin-xl .kin-line {{ font-size: 120px; }}
    .kin-l .kin-line {{ font-size: 88px; }}
    .kin-m .kin-line {{ font-size: 66px; }}
    .kin-big {{ font-size: 280px; font-weight: 900; color: {RED}; line-height: 1; opacity: 0; }}
    .bg-yellow .kin-big {{ color: #B0102E; }}

    /* ---------- chapter card ---------- */
    .chap {{ display: flex; flex-direction: column; align-items: flex-start; width: 100%; }}
    .chap-num {{ font-size: 64px; font-weight: 900; color: {YELLOW}; background: {NAVY}; padding: 8px 26px; border-radius: 16px; margin-bottom: 26px; }}
    .chap-title {{ font-size: 104px; font-weight: 900; line-height: 1.08; }}
    .chap-rule {{ height: 14px; width: 0; background: {YELLOW}; margin: 30px 0 22px; border-radius: 7px; }}
    .bg-yellow .chap-rule {{ background: {NAVY}; }}
    .bg-cobalt .chap-rule {{ background: {YELLOW}; }}
    .chap-sub {{ font-size: 42px; font-weight: 800; opacity: 0; }}

    /* ---------- big number ---------- */
    .bign {{ display: flex; align-items: center; gap: 60px; }}
    .bign-ico {{ color: {YELLOW}; opacity: 0; }}
    .bign-label {{ font-size: 42px; font-weight: 900; color: {MUTED}; opacity: 0; margin-bottom: 22px; }}
    .bign-num {{ font-size: 200px; font-weight: 900; line-height: 1.15; margin-top: 6px; color: {YELLOW}; }}
    .bign-sub {{ font-size: 40px; font-weight: 800; opacity: 0; max-width: 900px; }}
    .tone-bad .bign-num, .tone-bad .bign-ico {{ color: {RED}; }}
    .tone-good .bign-num, .tone-good .bign-ico {{ color: {GREEN}; }}
    .bg-yellow .bign-num, .bg-yellow .bign-ico, .bg-yellow .bign-label {{ color: {NAVY}; }}

    /* ---------- flow ---------- */
    .flow-col {{ display: flex; flex-direction: column; align-items: center; gap: 56px; }}
    .kin-m-title {{ font-size: 66px; font-weight: 900; text-align: center; line-height: 1.12; }}
    .flow-row {{ display: flex; align-items: stretch; }}
    .fl-node {{ min-width: 270px; width: auto; max-width: 440px; background: {CARD}; border: 3px solid {BORDER}; border-radius: 26px; padding: 26px 28px; color: {YELLOW};
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; opacity: 0; }}
    .fl-hot {{ border-color: {YELLOW}; background: #262010; }}
    .fl-lbl {{ font-size: 32px; font-weight: 900; color: {WHITE}; text-align: center; }}
    .fl-sub {{ font-size: 28px; font-weight: 800; color: {MUTED}; text-align: center; line-height: 1.25; }}
    .fl-arrow {{ align-self: center; flex-shrink: 0; width: 72px; height: 10px; background: {BORDER}; margin: 0 8px; border-radius: 5px; overflow: hidden; }}
    .fl-arrow-fill {{ height: 100%; width: 0; background: {YELLOW}; }}

    /* ---------- checklist / poll ---------- */
    .ck {{ min-width: 940px; }}
    .ck-title {{ font-size: 60px; font-weight: 900; margin-bottom: 28px; opacity: 0; }}
    .tone-good .ck-title {{ color: {GREEN}; }} .tone-bad .ck-title {{ color: #FF8FA2; }}
    .bg-yellow .ck-title {{ color: {NAVY}; }}
    .ck-list {{ display: flex; flex-direction: column; gap: 18px; }}
    .ck-row {{ display: flex; gap: 24px; align-items: center; font-size: 44px; font-weight: 900; padding: 16px 28px; border-radius: 20px;
      background: {CARD}; border: 3px solid {BORDER}; color: {WHITE}; opacity: 0; }}
    .ck-mark {{ width: 66px; height: 66px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 38px; flex-shrink: 0; }}
    .ck-ok .ck-mark {{ background: {GREEN}; color: {NAVY}; }}
    .ck-bad .ck-mark {{ background: {RED}; color: {NAVY}; }}
    .ck-num .ck-mark {{ background: {YELLOW}; color: {NAVY}; }}

    /* ---------- KPI scoreboard ---------- */
    .kpi-col {{ display: flex; flex-direction: column; align-items: center; gap: 44px; }}
    .kpi-row {{ display: flex; align-items: stretch; gap: 30px; }}
    .kpi-card {{ min-width: 450px; width: auto; background: {CARD}; border: 4px solid {YELLOW}; border-radius: 26px; padding: 30px 36px; text-align: center;
      display: flex; flex-direction: column; justify-content: center; opacity: 0; }}
    .kpi-lbl {{ font-size: 32px; font-weight: 900; color: {MUTED}; white-space: nowrap; }}
    .kpi-val {{ font-size: 96px; font-weight: 900; color: {YELLOW}; margin: 10px 0; line-height: 1.08; white-space: nowrap; }}
    .kpi-sub {{ font-size: 28px; font-weight: 800; color: {WHITE}; }}

    /* ---------- retention chart ---------- */
    .ret {{ display: flex; flex-direction: column; align-items: center; gap: 10px; }}
    .ret-title {{ font-size: 60px; font-weight: 900; }}
    .ret-drop {{ font-size: 70px; font-weight: 900; opacity: 0; }}

    /* ---------- micro-motion demo trio ---------- */
    .demo3 {{ display: flex; gap: 40px; }}
    .d3-card {{ width: 440px; background: {CARD}; border: 3px solid {BORDER}; border-radius: 26px; padding: 24px; opacity: 0; }}
    .d3-stage {{ position: relative; height: 270px; background: #0D1022; border-radius: 18px; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
    .d3-cur {{ position: absolute; left: 180px; top: 100px; }}
    .d3-num {{ font-size: 130px; font-weight: 900; color: {YELLOW}; }}
    .d3-btn {{ background: {COBALT}; color: {WHITE}; font-size: 46px; font-weight: 900; padding: 22px 48px; border-radius: 18px; }}
    .d3-lbl {{ font-size: 38px; font-weight: 900; margin-top: 18px; text-align: center; }}
    """
