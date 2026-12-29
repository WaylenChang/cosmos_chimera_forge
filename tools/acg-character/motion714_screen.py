"""Joint-space and grip checks for newly solved, video-based two-hand actions."""

import json
from importlib import import_module
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion712_melee import SRC, BASE, read, unit, fk
from motion429_hands import SIDES
from motion610_verify import broad
from motion434_screen import skin_mesh
from motion445_skin import deform_blocks
from motion675_skin import hits
import motion675_skin as skin
import motion495_sync as sync
import sys

OUT = BASE / "motion714"
GROUP = {610: "C", 562: "D", 576: "D", 583: "D", 588: "A", 631: "A", 495: "B"}


def items():
    for n, key in GROUP.items():
        base = (
            BASE / ("motion712/" + key if n == 610 else f"motion713/{key}/{n}") / "body"
        )
        model = import_module(f"motion{n}_body")
        for k in model.CLIPS:
            paths = list(base.glob(k + "_*.npz")) if n != 495 else [base / (k + ".npz")]
            file = max(paths, key=lambda p: p.stat().st_size)
            if n == 495 and k == model.BLOCK:
                file = BASE / "motion717" / "body" / file.name
            yield n, k, file, model


def geometry(n, k, design):
    return design.prop.geometry(k) if n in (610, 631) else design.prop.geometry()


def metrics(n, k, design, q, m, d):
    prop = design.prop
    count = len(q["time"])
    pts = geometry(n, k, design)[0]
    report = {
        "clip": k,
        "keys": count,
        "lowest_mm": float(
            1000 * ((q["rotation"][:, 1] @ pts.T).min(1) + q["origin"][:, 1]).min()
        ),
    }
    steps = {
        b: float(
            np.degrees(
                (R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv()).magnitude()
            ).max()
        )
        for b, v in q.items()
        if v.shape == (count, 4)
    }
    report["step_max"] = max(steps.values())
    for side, s in zip(SIDES, (1, -1)):
        a, e, w = [m[side + b][:, :3, 3] for b in ("UpperArm", "LowerArm", "Hand")]
        f = unit(w - e)
        radial = unit(a - e - f * np.sum(f * (a - e), 1)[:, None])
        thumb = d[side + "LowerArm"][:, :3, 2]
        proj = unit(thumb - f * (thumb * f).sum(1)[:, None])
        angle = np.degrees(
            np.arctan2((np.cross(radial, proj) * f).sum(1) * s, (radial * proj).sum(1))
        )
        hand = d[side + "Hand"][:, :3, :3]
        bend = np.degrees(np.arccos((f * hand[:, :, 0] * s).sum(1).clip(-1, 1)))
        support = n == 495 and k == design.BLOCK
        y = prop.SUPPORT if support and s == 1 else prop.LEFT if s == 1 else prop.RIGHT
        grip = q["origin"] + q["rotation"][:, :, 1] * y
        pos, palm = prop.palm(s, support) if n == 495 else prop.palm(s)
        actual = w + hand @ (palm.T @ (np.array([0.0, y, 0.0]) - pos))
        drift = np.linalg.norm(grip - actual, axis=1) * 1e3
        report[side] = dict(
            roll_peak=float(abs(angle).max()),
            wrist_peak=float(bend.max()),
            grip_mm=float(drift.max()),
        )
    return report


def main(check):
    OUT.mkdir(exist_ok=True)
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    if check:
        skin.PACK = skin.PACK / "roll"
        skin.setup()
        names, x, j, w, chunks, pairs = skin.surface
        faces = skin_mesh(doc, arr)[4]
        labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    results = {}
    for n, k, path, design in items():
        if len(sys.argv) > 2 and k not in sys.argv[2:]:
            continue
        q = dict(np.load(path))
        m, d = fk(doc, arr, q)
        r = metrics(n, k, design, q, m, d)
        if n == 495 and not check and k != design.BLOCK:
            sync.OUT = path.parent
            r["track"] = sync.process(doc, arr, k)
        print(
            n,
            k,
            *(
                round(float(v), 3)
                for v in (
                    r["lowest_mm"],
                    r["step_max"],
                    *[v for s in SIDES for v in r[s].values()],
                )
            ),
            flush=True,
        )
        results[k] = r
        if check:
            from hashlib import sha256

            record = dict(
                sha256=sha256(path.read_bytes()).hexdigest(), body={}, equipment={}
            )
            dst = OUT / (k + ".json")
            if (
                dst.exists()
                and json.loads(dst.read_bytes())["sha256"] == record["sha256"]
            ):
                continue
            if dst.exists():
                old = OUT / "archive"
                old.mkdir(exist_ok=True)
                key = json.loads(dst.read_bytes())["sha256"]
                (old / (k + "_" + key + ".json")).write_bytes(dst.read_bytes())
            geo = geometry(n, k, design)
            mats = np.stack([d[name][:, :3, :] for name in names], 1)
            for i, mat in enumerate(mats):
                v = deform_blocks(mat, j, w, x)
                a = hits(v, chunks, pairs)
                b = broad((v - q["origin"][i]) @ q["rotation"][i], faces, labels, geo)
                if a:
                    record["body"][i] = a
                if b:
                    record["equipment"][i] = b
            record["tested"] = len(mats)
            dst.write_text(json.dumps(record, indent=2, default=int))
            print("hits", len(record["body"]), len(record["equipment"]), flush=True)
    if not check:
        (OUT / "angles.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main("--check" in sys.argv)
