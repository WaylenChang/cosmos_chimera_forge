"""Physical stance support and clearances in 428 coordinates."""

import json
import numpy as np
from motion757_body import OUT, b
from motion429_hands import SRC, read
from motion732_skin import fk


def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def angle(a, b):
    return np.degrees(np.arccos((unit(a) * unit(b)).sum(-1).clip(-1, 1)))


def main():
    _, d, a = read(SRC / "amemori_sumiha.glb")
    result = {}
    for k in b.CLIPS:
        q = dict(np.load(OUT / "body" / f"{k}_{4 * max(b.KEY[k]) + 1}.npz"))
        m, r = fk(d, a, q)
        report = {}
        for side in ["Left", "Right"]:
            hip, knee, ankle, toe = [
                m[side + label][:, :3, 3]
                for label in ["UpperLeg", "LowerLeg", "Foot", "Toes"]
            ]
            flex = angle(hip - knee, knee - ankle)
            tilt = angle(knee - ankle, r[side + "Foot"][:, :3, 1])
            report[side] = dict(
                knee_peak=flex.max(),
                ankle_tibia_to_sole_normal_peak=tilt.max(),
                ankle_peak_f120=int(tilt.argmax()),
                floor_above=ankle[:, 1].min(),
                ankle_tibia_curve=tilt.round(2).tolist(),
            )
            print(
                k, side, round(flex.max(), 1), round(tilt.max(), 1), int(tilt.argmax())
            )
        result[k] = report
    (OUT / "stance.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
