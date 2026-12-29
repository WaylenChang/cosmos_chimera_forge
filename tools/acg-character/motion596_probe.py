"""Measure the carrier socket and ground support from the exported tracks."""

import json
import numpy as np
from motion596_check import load, OUT, ITEMS, h


def verify():
    results = {}
    for name, (n, k) in ITEMS.items():
        data, w, skin, f, labels, q, xyz, r = load(name, 1, 4)
        hand = w["RightHand"]
        inv = np.linalg.inv(hand[0])
        mount = inv.copy()
        mount[:3, 3] = (inv @ np.r_[xyz[0], 1])[:3]
        mount[:3, :3] = inv[:3, :3] @ r[0]
        wrist = hand @ mount
        grip = (
            np.linalg.norm(wrist[: k * 16 + 1, :3, 3] - xyz[: k * 16 + 1], axis=1)
            * 1000
        )
        keep = grip[::4]
        feet = {
            s: float(
                1000
                * np.linalg.norm(
                    w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
                ).max()
            )
            for s in h.SIDES
        }
        assert max(feet.values()) < 0.1 and keep.max() < 0.1
        results[name] = dict(
            mount=mount.tolist(),
            foot_drift_mm=feet,
            key_grip_mm=float(keep.max()),
            interpolation_mm=float(grip.max()),
        )
    (OUT.parent / "mount.json").write_text(
        json.dumps(results, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    verify()
