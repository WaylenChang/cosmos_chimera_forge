"""Reconstruct from 429, preserve the independently captured 431 cut verbatim."""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import motion430_stage as base
import motion431_stage as prior
import motion432_free as bare
import motion432_fist as fist
import motion432_extra as extra
import motion429_hands as hands
from motion429_rig import require
from human_deformation import read

STAGE = base.STAGE.with_name("motion432")
OUT = base.OUT.with_name("motion432")
MODEL = base.MODEL
ENTRY = base.ENTRY
PORT = 19244
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "432.json"
room = base.room


def updates(doc, arr):
    changes = bare.solve(doc, arr)
    f = fist.solve(doc, arr)
    other = extra.solve(doc, arr)
    groups = {
        r["clip"]: r["group"]
        for r in json.loads((base.OUT / "trial.json").read_bytes())
    }
    require(
        set(f) == {k for k, v in groups.items() if v == "fist"}
        and set(other) == {k for k, v in groups.items() if v == "expansion"},
        "route",
    )
    for k, v in f.items():
        changes[k].update(v)
    require(
        changes.keys().isdisjoint(other)
        and (changes.keys() | other.keys()) == groups.keys(),
        "incomplete",
    )
    changes.update(other)
    return changes, groups


def get_cut(path):
    _, doc, arr = read(path)
    c = doc["animations"][-1]
    require(c["name"] == prior.NAME, "missing cut")
    q = {}
    for x in c["channels"]:
        s = c["samplers"][x["sampler"]]
        t = arr(s["input"]).ravel()
        v = arr(s["output"])
        k = doc["nodes"][x["target"]["node"]]["name"]
        if x["target"]["path"] == "translation":
            require(k == "Hips", "wrong translation")
            hips = v
        else:
            q[k] = v
    require(len(q) == 53, "missing rotations")
    return t, hips, q


def check_joints(path, rows):
    _, d, a = read(path)
    _, src, b = read(base.prev.STAGE / MODEL)
    order, _, _ = hands.rig(d, a)
    want = {r["clip"] for r in rows}
    worst = 0
    for (k, t, c), (name, t0, old) in zip(
        hands.clips(d, a, order), hands.clips(src, b, order)
    ):
        if k not in want:
            continue
        require(k == name and np.array_equal(t, t0), "timing")
        want.remove(k)
        w = hands.pose(d["nodes"], order, c, len(t))
        before = hands.pose(src["nodes"], order, old, len(t))
        for side in hands.SIDES:
            for bone in ("UpperArm", "LowerArm", "Hand"):
                key = side + bone
                worst = max(
                    worst,
                    np.linalg.norm(
                        w[key][:, :3, 3] - before[key][:, :3, 3], axis=1
                    ).max(),
                )
    require(not want and worst < 1e-5, "landmark drift")
    print("Max landmark drift, mm", worst * 1000)


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    m = json.loads(prior.META.read_bytes())
    room.verify(prior.STAGE, False, m, prior.URL, ENTRY)
    raw, rows = base.integrate(updates)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp) / MODEL
        path.write_bytes(raw)
        base.validate(path, rows)
        data, d, _ = read(path)
        glb = base.prev.append_glb(
            d,
            data,
            {prior.NAME: get_cut(prior.STAGE / MODEL)},
            expected_count=195,
            study="431 original standing block cut",
        )

    def populate(folder):
        for k in m["inputs"]:
            dst = folder / k
            if k == MODEL:
                dst.write_bytes(glb)
            elif k == "studio.js":
                dst.write_bytes(
                    (prior.STAGE / k)
                    .read_bytes()
                    .replace("431 · 伐木試作".encode(), "432 · 手臂與握持".encode())
                )
            elif k == "verify.cjs":
                dst.write_bytes(
                    (prior.STAGE / k).read_bytes().replace(b":19243/", b":19244/")
                )
            else:
                shutil.copyfile(prior.STAGE / k, dst)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: base.release.digest(folder / k) for k in m["inputs"]},
            generated={},
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require((folder / MODEL).read_bytes() == glb, "existing 432 differs")
        check_joints(folder / MODEL, rows)
        c = get_cut(folder / MODEL)
        ref = get_cut(prior.STAGE / MODEL)
        require(
            all(np.array_equal(x, y) for x, y in zip(c[:2], ref[:2]))
            and all(np.array_equal(c[2][k], ref[2][k]) for k in ref[2]),
            "cut drift",
        )
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(json.dumps(rows, indent=2))
    print(URL + ENTRY, base.release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    else:
        build()
