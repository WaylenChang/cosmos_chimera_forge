"""428 bind solve with shortened working shaft, matched grip and planted feet."""

import json
import sys
from hashlib import sha256
from unittest.mock import patch
import numpy as np
from motion429_hands import BASE, SRC, MODEL, read
import motion746_mass as mass
from motion746_firm import leverage
import motion712_melee as solver
import motion742_body as prior
import motion610_body as b
from motion610_body import FRONT, SWEEP, DASH, GROUND, BURST, EVENT, ramp
import motion757_arm as arm
import motion757_prop as prop

OUT = BASE / "motion757"


def phase(k, f, s):
    i = EVENT[k]
    n = max(b.KEY[k])
    if k == DASH:
        return ramp(f, 0.5, 6.5) if s < 0 else ramp(f, 6.75, 14.25)
    if k in b.RUSH:
        return ramp(f, 0.25, 7.5) if s < 0 else ramp(f, 7.75, 14.75)
    return (
        ramp(f, 0, i / 2 - 0.25) - ramp(f, (n + i + 1) / 2, n)
        if s < 0
        else ramp(f, i / 2, i - 1) - ramp(f, i + 1, (n + i) / 2)
    )


DIST = {FRONT: 0.287, SWEEP: 0.275, BURST: 0.436, DASH: 0.59, GROUND: 0.865}


def step(k, f):
    nom = 0.5 * DIST[k] * (phase(k, f, 1) + phase(k, f, -1))
    if k == GROUND:
        nom -= 0.223 * ramp(f, 9, 14.5) * (1 - ramp(f, 19.5, 26.5))
    return nom


def planted(k, f, s, B, x, side):
    p = phase(k, f, s)
    sole = x[(x[:, 1] < 0.06) & (s * x[:, 0] > 0)] - B[side + "Foot"][:3, 3]
    y = -sole[:, 1].min() + 0.071 * np.sin(p * np.pi)
    boot = b.rot("y", 18 * s - 4 + 0 * f)
    if k == GROUND and s > 0:
        pitch = 38 * ramp(f, 7.75, 10.25) * (1 - ramp(f, 11.1, 13.8))
        rx = b.rot("x", pitch)
        boot = boot @ rx
        hi = -(rx @ sole.T)[:, 1].min(1) + 0.032 * np.sin(p * np.pi)
        y = np.maximum(hi, y)
    return np.stack([0.143 * s + 0 * f, y, 0.056 * s + DIST[k] * p], 1), boot


def study(k):
    q = prior.study(k)
    f = np.arange(len(q)) / 4
    i = EVENT[k]
    w = ramp(f, i - 7, i - 0.75) * (1 - ramp(f, i + 2.5, i + 9))
    r = phase(k, f, -1)
    left = phase(k, f, 1)
    q[:, 8] -= 0.049 * (r - left) ** 2
    q[:, 10] += 0.043 * (np.sin(left * np.pi) ** 2 - np.sin(r * np.pi) ** 2)
    if k != GROUND:
        q[:, 7] += 4 * w
        q[:, 6] += 7 * w
        q[:, 0] -= 0.024 * w
        q[:, 1] += (0.084 if k == BURST else 0.025) * w
        q[:, 4] += (14 if k == BURST else 6) * w
        q[:, 2] += 0.036 * w
        q[:, 9] += 0.03 * w
    if k == GROUND:
        w = ramp(f, 7, 15) * (1 - ramp(f, 16, 25))
        q[:, 8] -= 0.282 * w + 0.025 * (r - left) ** 2
        q[:, 1] -= 0.249 * w
        q[:, 9] -= 0.084 * w
        q[:, 7] += 32 * w
        q[:, 4] -= 4 * w
        q[:, 6] += 26 * w
        q[:, 10] -= 0.10 * w
        q[:, 3] -= 41 * w
        q[:, 0] -= 0.024 * w
        q[:, 5] += 6 * w
        q[:, 2] -= 0.061 * w
        q[:, 11] += 15 * w
    return q


def run():
    dest = OUT / "body"
    dest.mkdir(parents=True, exist_ok=True)
    clips = (GROUND, FRONT, SWEEP, BURST, DASH)
    with (
        patch.multiple(
            b,
            OUT=dest,
            CLIPS=clips,
            study=study,
            support=planted,
            travel=step,
            prop=prop,
            arms=arm.arms,
        ),
        patch.object(prior, "OUT", OUT),
    ):
        if "check" in sys.argv:
            import motion742_check as check

            with patch.multiple(check, OUT=OUT, prop=prop):
                check.run(tuple(k for k in clips if k in sys.argv) or None)
            return
        raw, d, a = read(SRC / "amemori_sumiha.glb")
        assert sha256(raw).hexdigest() == MODEL
        with patch.object(mass, "geometry", prop.geometry):
            report = {
                name: mass.estimate(k)
                for name, k in [("hammer", FRONT), ("axe", GROUND)]
            }
        (OUT / "mass.json").write_text(json.dumps(report, indent=1))
        refs = json.loads((BASE / "motion742/body/events.json").read_bytes())
        for k in clips:
            arm.GOAL[k] = np.array(refs[k]["contact"]["face_point_m"]) - [
                0,
                0,
                step(k, EVENT[k]),
            ]
            if k in sys.argv or len(sys.argv) == 1:
                with patch.object(b, "CLIPS", (k,)):
                    b.solve(d, a, leverage)
            path = dest / f"{k}_{4 * max(b.KEY[k]) + 1}.npz"
            if not path.exists():
                continue
            q = np.load(path)
            M = q["rotation"]
            o = q["origin"]
            i = EVENT[k] * 4
            v = prop.geometry(k)[0]
            y = (M[:, 1] @ v.T).min(1) + o[:, 1]
            loc = prop.mark(k) if k != GROUND else v[(v @ M[i, 1]).argmin()]
            p = o + M @ loc
            u = 60 * (p[i + 1] - p[i - 1])
            print(
                k,
                p[i].round(3),
                u.round(2),
                round(u @ M[i, :, 2], 2),
                np.argmin(y),
                y.min(),
                flush=True,
            )
        if all((dest / f"{k}_{4 * max(b.KEY[k]) + 1}.npz").exists() for k in clips):
            solver.measure(d, a)


if __name__ == "__main__":
    run()
