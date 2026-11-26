"""YouTube Shorts safe area: where text stays visible under the player's own UI.

The Shorts player covers the top bar (search / menu), the right action column (like, comment, share, remix)
and the bottom block (title, channel, sound). Margins as fractions of the frame, taken from the native
portrait contract of the directing-stickman-videos skill (scripts/b-style-portrait.mjs, docs/09 mục 9):
left 6 %, top 8 %, right 12 %, bottom 18 %. On 1080x1920 that leaves x 65–950, y 154–1574.

motion_composer lays every 9:16 stage, bubble and corner label inside this box; qa_shorts_safe_area checks
the rendered pixels of each Shorts against it.
"""

from __future__ import annotations

LEFT, TOP, RIGHT, BOTTOM = 0.06, 0.08, 0.12, 0.18


def safe_box(width: int, height: int, inset: int = 0) -> tuple[int, int, int, int]:
    """(x0, y0, x1, y1) of the safe area, shrunk by `inset` px on every side."""
    return (round(width * LEFT) + inset, round(height * TOP) + inset,
            round(width * (1 - RIGHT)) - inset, round(height * (1 - BOTTOM)) - inset)
