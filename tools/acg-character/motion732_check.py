"""Replay 732 on 428 skin, isolate both hands and document 30/120 Hz parity."""

import json
import numpy as np
import motion608_check as checks
import motion608_view as preview
from motion732_body import OUT, STATIONS, clone, rig, PREFIX
from motion429_rig import require
from scipy.spatial.transform import Rotation

load = clone(checks.load, OUT=OUT / "body")
inspect = clone(checks.inspect, load=load)
view = clone(preview.view, load=load, OUT=OUT / "body")


def validate(kind):
    mode, letter = kind.split("_")
    n, spawn, lock = rig.TYPES[mode]
    side = "Left" if letter == "l" else "Right"
    data, w, skin, f, labels, q, worlds = load(mode, letter)
    require(len(q) == 53, "core")
    require(data["spawn_frame"] == spawn and data["end_lock"] == lock, "events")
    require(
        all(
            np.allclose(a[0], a[-1], atol=1e-5) or np.allclose(a[0], -a[-1], atol=1e-5)
            for a in q.values()
        ),
        "loop",
    )
    d = worlds[side][16 * spawn]
    tip = d[:3, 3] + d[:3, :3] @ rig.prop.MUZZLE
    dt = float(data["flight_time"])
    impact = tip + data["velocity"] * dt
    if mode == "arc":
        impact[1] -= 4.905 * dt**2
    require(
        np.linalg.norm(impact - data["target"]) < 0.0001 and d[2, 2] > 0.5, "impact"
    )
    expected = np.stack(
        [
            rig.rot(a) @ d[:3, 2]
            for a in ([-16, -8, 0, 8, 16] if mode == "cone" else [0])
        ]
    )
    require(np.allclose(expected, data["rays"], atol=1e-5), "cone order")
    cal = rig.calibration(*rig.read(rig.SOURCE)[1:])
    finger = {}
    for s in rig.h.SIDES:
        for digit in rig.h.DIGITS:
            bones = [s + digit + t for t in rig.h.LINKS]
            residual = [
                (
                    Rotation.from_quat(q[b]).inv()
                    * Rotation.from_quat(cal[-1][s][2][b])
                ).magnitude()
                for b in bones
            ]
            errors = np.rad2deg(np.stack(residual))
            require(errors[:, spawn * 4].max() < 1e-3, "grip")
            if not (s == side and digit == "Index"):
                require(errors.max() < 1e-3, "unexpected change")
            finger[s + digit] = np.round(errors.max(1), 5).tolist()
    report = inspect(mode, letter)
    report.update(
        fingers_max_delta_deg=finger,
        impact_error_mm=float(np.linalg.norm(impact - data["target"]) * 1000),
        spawn=spawn,
        lock=lock,
        tip=tip.tolist(),
        aim=d[:3, 2].tolist(),
        clip=PREFIX + kind,
    )
    return report


if __name__ == "__main__":
    reports = {}
    for kind in STATIONS:
        reports[kind] = validate(kind)
        (OUT / "validation.json").write_text(
            json.dumps(reports, indent=2), encoding="utf8"
        )
        view(*kind.split("_"))
