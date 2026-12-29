"""Re-solve five impact designs on the 428 bind using separated hand anchors."""

import csv
import json
import sys
from hashlib import sha256
from unittest.mock import patch
import numpy as np
from scipy.interpolate import PchipInterpolator
import motion712_melee as solver
import motion610_body as body
import motion742_prop as prop
from motion429_hands import BASE, SRC, MODEL, read
from motion429_rig import require
from motion742_arm import arms

OUT = BASE / "motion742/F"
ORIGINAL = body.study


def study(k):
    x = ORIGINAL(k)
    f = np.arange(len(x)) / 4
    # Reserve space for the guiding hand. Keep the impact plane in front of the body.
    x[:, 2] -= 0.026
    x[:, 0] -= 0.012
    if k == body.FRONT:
        w = body.ramp(f, 8, 13) * (1 - body.ramp(f, 18, 23))
        x[:, 1] += 0.063 * w
        x[:, 7] += 4 * w
        x[:, 4] += 6 * w
    if k == body.GROUND:
        w = np.exp(-0.5 * ((f - 15.5) / 3.0) ** 2)
        x[:, 8] -= 0.077 * w
        x[:, 9] += 0.050 * w
        x[:, 7] += 8 * w
        x[:, 1] -= 0.045 * w
    if k == body.DASH:
        with (BASE / "motion648/observations.csv").open(encoding="utf-8-sig") as file:
            rows = {int(z["frame"]): z for z in csv.DictReader(file) if z["clip"] == k}
        links = []
        for frame, key in [(214, 3), (224, 5), (233, 6), (247, 8), (258, 10.5)]:
            v = rows[frame]
            pt = np.array(
                [
                    [float(v[j + "_" + i]) for i in "xy"]
                    for j in ["shoulder", "elbow", "wrist"]
                ]
            )
            reach = pt[2] - pt[0]
            fore = pt[2] - pt[1]
            links.append(
                dict(
                    frame=frame,
                    key=key,
                    xy=pt.tolist(),
                    slope=float(np.degrees(np.arctan2(reach[1], reach[0]))),
                    forearm=float(np.degrees(np.arctan2(fore[1], fore[0]))),
                )
            )
        (OUT / "dash.json").write_text(json.dumps(links, indent=1))
        gain = PchipInterpolator(
            [0] + [float(z["key"]) for z in links] + [12, 27],
            [0] + [(45 - z["slope"]) / 30 for z in links] + [0, 0],
        )(f)
        x[:, 2] += 0.026 * gain
        x[:, 1] += 0.024 * gain
        x[:, 12] += 3 * gain
    return x


def main():
    mode = sys.argv[1]
    clips = tuple(
        k
        for k in (body.BURST, body.DASH, body.FRONT, body.SWEEP, body.GROUND)
        if len(sys.argv) < 3 or k in sys.argv[2:]
    )
    raw, d, a = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    (OUT / "body").mkdir(exist_ok=True, parents=True)
    with patch.multiple(
        body, arms=arms, OUT=OUT / "body", CLIPS=clips, study=study, prop=prop
    ):
        if mode == "solve":
            body.solve(d, a, solver.elbow_cost)
            solver.measure(d, a)
        if mode == "events":
            import motion610_events as events

            with patch.multiple(events, OUT=OUT / "body", prop=prop, CLIPS=clips):
                events.inspect(BASE / "motion610/landmarks.json")
        if mode in ("audit", "views"):
            import motion610_verify as verify

            with patch.multiple(verify, OUT=OUT / "body", prop=prop):
                for k in clips:
                    getattr(verify, mode)(k, *verify.setup(k))


if __name__ == "__main__":
    main()
