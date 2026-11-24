"""Sound effects synthesised in numpy (no files, no licences): whoosh, pop, tick, alert, click, keys.

Shared by tap-01 (episode builder) and tap-02 (film builder).
"""

from __future__ import annotations

import numpy as np

SR = 48000


def sfx_bank() -> dict[str, np.ndarray]:
    rng = np.random.default_rng(7)

    def t(sec: float) -> np.ndarray:
        return np.linspace(0, sec, int(sec * SR), dtype=np.float32)

    tw = t(0.28)
    whoosh = np.convolve(rng.normal(0, 1, len(tw)), np.ones(45) / 45, mode="same") * np.clip(np.sin(np.pi * tw / 0.28), 0, None) ** 1.5 * 0.6  # clip: sin dips to -1e-16 at the end → NaN
    tp = t(0.09)
    pop = np.sin(2 * np.pi * np.cumsum(360 + 8700 * tp) / SR) * np.exp(-36 * tp) * 0.42
    tt = t(0.12)
    tick = (np.sin(2 * np.pi * 1320 * tt) + 0.4 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-28 * tt) * 0.3
    ta = t(0.24)
    gate = ((ta < 0.09) | ((ta > 0.12) & (ta < 0.21))).astype(np.float32)
    alert = (np.sin(2 * np.pi * 660 * ta) + 0.35 * np.sin(2 * np.pi * 990 * ta)) * gate * np.exp(-5 * ta) * 0.25
    tc = t(0.045)
    click = (rng.normal(0, 0.4, len(tc)) + np.sin(2 * np.pi * 1800 * tc)) * np.exp(-95 * tc) * 0.22
    keys = np.zeros(int(0.75 * SR), dtype=np.float32)
    for k, off in enumerate((0.0, 0.08, 0.15, 0.24, 0.31, 0.40, 0.47, 0.57, 0.66)):
        i0 = int(off * SR)
        keys[i0 : i0 + len(click)] += click[: len(keys) - i0] * (0.4 + 0.15 * (k % 2))
    return {k: v.astype(np.float32) for k, v in
            {"whoosh": whoosh, "pop": pop, "tick": tick, "alert": alert, "click": click, "keys": keys}.items()}
