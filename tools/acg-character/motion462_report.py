"""Check per-key 462 hand and object transfer contracts after skin contacts."""

import json
import numpy as np
from scipy.spatial.transform import Rotation
from motion429_hands import BASE, SRC, MODEL, read
from motion434_screen import fk
from motion431_legs import check, rotate
from motion462_prop import hands, GRIP, TABLE
from motion462_body import OUT
from motion462_floor import geometry

CASES = {
    "chr_pickup_table": (
        "cup",
        13,
        25,
        "table_single",
        [44, 48, 52, 56, 60],
        [13, 16, 19, 22, 24],
    ),
    "chr_putdown": (
        "cup",
        0,
        27,
        "return_pitcher",
        [123, 130, 134, 137, 141, 145, 150],
        [5, 14, 19, 23, 27, 34, 39],
    ),
    "chr_interact_pickup": (
        "hat",
        10,
        23,
        "floor_hinge",
        [35, 42, 49, 54, 61, 64, 67, 71, 78, 86, 112],
        [0, 3, 6, 8, 10, 11, 12, 15, 18, 21, 23],
    ),
    "chr_pickup_kneeling": (
        "sample",
        29,
        58,
        "low_reach",
        [589, 595, 599, 601, 603, 605, 607, 609, 615],
        [0, 12, 21, 26, 29, 32, 39, 46, 58],
    ),
}


def main():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    h = hands(doc, arr)["Right"]
    events = json.loads((BASE / "motion456/landmarks.json").read_bytes())
    check(events["actor_sha256"] == MODEL, "Character mismatch")
    report = {}
    for k, (mesh, a, b, phase, src, dst) in CASES.items():
        q = dict(np.load(OUT / (k + ".npz")))
        m, G = fk(doc, arr, q)
        v = q["origin"]
        r = q["rotation"]
        is_cup = mesh == "cup"
        contact = slice(a, b + 1)
        check(np.allclose(q["time"], np.arange(len(v)) / 30), "Timing drift")
        if is_cup:
            p = GRIP + h["wrist"]
            axis = h["palm"]
            bottom = v[:, 1] - TABLE
        else:
            p = rotate("x", 90) @ h["wrist"]
            axis = rotate("x", 90) @ h["palm"]
            bottom = (geometry()[mesh][0] @ r.transpose(0, 2, 1) + v[:, None, :])[
                :, :, 1
            ].min(1)
        drift = np.linalg.norm(m["RightHand"][:, :3, 3] - v - r @ p, axis=1)[contact]
        error = Rotation.from_matrix(
            G["RightHand"][:, :3, :3] @ (r @ axis).transpose(0, 2, 1)
        ).magnitude()[contact]
        still = slice(0, a + 1) if a else slice(23, None)
        check(
            np.max(np.abs(v[still] - v[still][0])) < 1e-6
            and np.max(np.abs(r[still] - r[still][0])) < 1e-6,
            "Object moves off hand",
        )
        check(drift.max() < 1e-5 and error.max() < 1e-5, "Lost hand mount")
        for name, closed in h["closed"].items():
            check(
                (np.abs(q[name][contact] @ closed) > 0.99999).all(),
                "Grip drift " + name,
            )
        phase_info = next(row for row in events["events"][k] if row["phase"] == phase)
        check(
            set(src) <= {o["frame"] for o in phase_info["observations"]},
            "Source change",
        )
        report[k] = dict(
            mesh=mesh,
            held_inclusive=[a, b],
            props_in_actor_frame=True,
            keys=len(v),
            source_phase=phase,
            source_to_key=dict(zip(src, dst)),
            url=phase_info["url"],
            minimum_bottom_m=float(bottom.min()),
            max_hand_position_error_m=float(drift.max()),
            max_hand_axis_error_deg=float(np.rad2deg(error.max())),
            positive_elevation_keys=np.flatnonzero(bottom > 1e-5).tolist(),
        )
    print(
        {
            k: (
                v["minimum_bottom_m"],
                v["max_hand_position_error_m"],
                v["positive_elevation_keys"][:1],
            )
            for k, v in report.items()
        }
    )
    (OUT / "contracts.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
