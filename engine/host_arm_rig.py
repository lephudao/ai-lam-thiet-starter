"""Starter stand-in for the studio's jointed-arm rig (templates/host_arm_rig.py).

The jointed IK arms belong to the channel host and are not shipped. The kit's robot host swaps whole arm
drawings per pose (`host_arms: "static"`, the default), so these names only exist to satisfy the import.
"""

from __future__ import annotations

POSES: dict[str, dict] = {}


def pose_js(scope: str, old: str | None, new: str, t: float, hold_s: float = 0.0) -> str:
    raise NotImplementedError('Bộ starter chỉ có tay tĩnh: bỏ "host_arms": "jointed" khỏi kịch bản.')
