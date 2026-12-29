"""Verify the mining opening on the final bound surfaces and during a hold."""

from functools import cache
import argparse
import hashlib
import json
import struct
from urllib.request import urlopen
import numpy as np
from resume_amemori import ROOT

from resume_drape155 import (
    captures,
    check_receipt,
    tip_offset,
    turns_from_row_three,
    ARCHIVE,
)

if not __debug__:
    raise RuntimeError("Run verification with assertions enabled")
parser = argparse.ArgumentParser()
parser.add_argument("trial", nargs="?", default="settle")
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
_, stroke_name, arms_name = captures(args.trial)
old = ROOT / "rain82drape154"
room = ROOT / "rain82drape155"


def compare_replay(recorded, fresh, name):
    if recorded["results"] != fresh["results"]:
        print(
            f"{name}: numerical replay differs from the archive. Inspect the metrics."
        )
    else:
        print(f"{name}: identical numerical samples")
    changes = [
        (step, i)
        for step, frames in recorded["pictures"].items()
        for i, (a, b) in enumerate(zip(frames, fresh["pictures"][step], strict=True))
        if a != b
    ]
    print(name, "changed encoded views (step, camera)", len(changes), changes[:10])


@cache
def get(d, name):
    folder = d / name
    check_receipt(folder, hashlib.sha256((d / "studio.js").read_bytes()).hexdigest())
    served = json.loads((folder / "served.json").read_bytes())
    if args.live and d == room and name == arms_name:
        for f, h in served.items():
            with urlopen("http://127.0.0.1:18956/" + f, timeout=10) as response:
                if hashlib.sha256(response.read()).hexdigest() != h:
                    raise ValueError(f)
    data = json.loads((folder / "result.json").read_bytes())
    if name not in ("armsSettle", arms_name):
        cycle = name in ("cycleSlip", stroke_name)
        expected = {0, 8, 15, 18, 20, 24, 28, 34, 45, 60}
        if cycle:
            expected.add(80)
        views = data["pictures"]
        if set(views) != set(map(str, expected)) or any(
            len(v) != (3 if cycle else 15) for v in views.values()
        ):
            raise ValueError(f"Incomplete visual coverage: {folder}")
    if d == room and args.trial != "settle":
        reference = ARCHIVE[captures(args.trial).index(name)]
        compare_replay(
            json.loads((room / reference / "result.json").read_bytes()), data, name
        )
    return data["results"]


def norm(p):
    return np.linalg.norm(p, axis=-1)


for d, name in [(old, "settle"), (room, args.trial)]:
    p = 1000 * np.array([r["points"] for r in get(d, name)])
    if p.shape != (61, 4, 41, 3) or not np.isfinite(p).all():
        raise ValueError(name)
    span = norm(p[:, ::2] - p[:, 1::2])
    print(
        name,
        "hold widths rows 7,10,16,20,30,35",
        span[-1][:, [7, 10, 16, 20, 30, 35]].round(1),
    )
    print(
        "peak lower expansion after impact",
        np.max(span[18:, :, 13:] - span[18:, :, 10:11], axis=(0, 2)).round(1),
    )
    print(
        "crown/tip seam",
        span[:, :, [0, -1]].max(),
        "hold drop",
        np.round(p[-1, :, 0, 1] - p[-1, :, -1, 1], 1),
    )
    if span[:, :, [0, -1]].max() > 0.01:
        raise ValueError("Open seam")

for d, name in [(old, "settle"), (room, args.trial)]:
    rows = get(d, name)
    if [r["j"] for r in rows] != list(range(61)):
        raise ValueError("Hold clock mismatch")
    sampled = [r for r in rows if r["grid"] is not None]
    if [r["j"] for r in sampled] != [0, 15, 18, 20, 24, 34, 45, 60]:
        raise ValueError("Surface samples at wrong times")
    raw = 1000 * np.array([r["grid"] for r in sampled]).reshape(8, 4, 41, 57, 3)
    if not np.isfinite(raw).all():
        raise ValueError("Non-finite surface")
    if not np.allclose(
        raw[:, :, :, -1],
        1000 * np.array([r["points"] for r in sampled]),
        atol=1e-5,
        rtol=0,
    ):
        raise ValueError("Lip and surface samples differ")
    # Two triangles per material cell. This estimates panel area, not visible coverage.
    a, b, c, e = (
        raw[:, :, :-1, :-1],
        raw[:, :, :-1, 1:],
        raw[:, :, 1:, :-1],
        raw[:, :, 1:, 1:],
    )
    area = (norm(np.cross(b - a, c - a)) + norm(np.cross(b - e, c - e))).sum(
        axis=(2, 3)
    ) * 0.5
    arc = norm(np.diff(raw[:, :, :, -1], axis=2)).sum(axis=2)
    tip = np.array([r["points"] for r in rows])[18:, :, -1] * 1000
    if d == old:
        base_area, base_arc = area, arc
    else:
        print(
            "Hold area change by panel (%)",
            np.round(100 * (area[-1] / base_area[-1] - 1), 2),
        )
        print("Hold arc change by panel (mm)", np.round(arc[-1] - base_arc[-1], 2))
        print(
            "Largest sampled shortening (mm)", round(float((base_arc - arc).max()), 2)
        )
    print(
        name,
        "peak tip distance from final hold (mm)",
        round(float(norm(tip - tip[-1]).max()), 2),
    )
    # Include the exit tangent on the last supported ring.
    turns = turns_from_row_three(raw)
    print(
        d.name, "join turns at row 7, settled R/L walls", turns[-1, :, 4, -1].round(2)
    )
    print(d.name, "peak turn, rows 4-39", turns[:, :, 1:].max((1, 2, 3)).round(1))
    print("rim at hold rows 4-39", turns[-1, :, 1:, -1].max(1).round(1))
    if d == room:
        assert turns[2:, :, 1:, -1].max() < 30
        assert turns[2:, :, 1:].max() < 60
    q = raw[:, :, 7:, 28:]
    dy = np.diff(q[..., 1], axis=2)
    up = np.maximum(0, dy).sum(axis=2).max(axis=(1, 2))
    e = np.diff(q, axis=2)
    unit = e / np.maximum(1e-9, norm(e)[..., None])
    angle = np.degrees(
        np.arccos(np.clip((unit[:, :, 1:] * unit[:, :, :-1]).sum(-1), -1, 1))
    )
    print(
        name,
        "accumulated rise mm",
        up.round(2),
        "bends above 75 degrees",
        (angle > 75).sum(axis=(1, 2, 3)),
    )
    print(
        "lip rise over hold",
        np.maximum(
            0, np.diff(np.array([r["points"] for r in rows])[18:, :, 7:, 1], axis=2)
        )
        .sum(axis=2)
        .max()
        * 1000,
    )
    if d == room and up[2:].max() > 0.1:
        raise ValueError("Raised fold at impact or hold")
base = get(old, "armsSettle")
trial = get(room, arms_name)
if len(base) != 89:
    raise ValueError("Short capture")
for a, b in zip(base, trial, strict=True):
    if any(a[k] != b[k] for k in ("name", "j", "bones")):
        raise ValueError("Animation drift")
    if a["name"] != "chr_mine_pick" and a["values"] != b["values"]:
        raise ValueError("Gait changed")
for rows in [base, trial]:
    mine = [r for r in rows if r["name"] == "chr_mine_pick"]
    x = (
        np.array([[v["points"] for v in r["values"]] for r in mine]).reshape(
            35, 4, 9, 15, 3
        )
        * 1000
    )
    hits = [
        (r["j"], v["side"], len(v["hits"]))
        for r in mine
        for v in r["values"]
        if v["hits"]
    ]
    up = x[:, :, 8, :, 1] - x[:, :, 6, :, 1]
    if not np.isfinite(x).all():
        raise ValueError("Non-finite sleeve")
    if rows is base:
        baseline_up = up
    else:
        print(
            "New upturns (step, face, sampled column)",
            np.argwhere((up > 0) & (baseline_up <= 0)).tolist(),
        )
    seam = norm(x[:, ::2, ::8] - x[:, 1::2, ::8]).max()
    print(
        "arm hits",
        hits[:12],
        "free up",
        int((up[:, :, 6:] > 0).sum()),
        "near up",
        int((up[:, :, :6] > 0).sum()),
        "seam",
        seam,
        "lip",
        1000 * np.median([v["lip"] for r in mine for v in r["values"]]),
    )
    if rows is trial and (hits or (up[:, :, 6:] > 0).any() or seam > 0.01):
        raise ValueError("Inspect mining")
all_steps = get(room, args.trial)
assert all(len(v["hits"]) == 4 and abs(v["dt"] - 1 / 30) < 1e-6 for v in all_steps)
assert not any(any(v["hits"]) for v in all_steps)
hold = all_steps[18:]
gap = 1000 * np.asarray([v["gap"] for v in hold])
assert gap.shape == (43, 4, 7)
print("Held lip gap range, mm", gap.min(), gap.max())
assert np.isfinite(gap).all()

assert all(v["bones"] == hold[0]["bones"] and v["bones"] for v in hold)
assert not any(any(v["hits"]) for v in hold)
ref = json.loads((room / args.trial / "result.json").read_bytes())["bind"]


def lengths(x):
    return norm(np.diff(np.asarray(x) * 1000, axis=-2)).sum(-1)


original = lengths(ref)
length = lengths([v["points"] for v in hold])
print(
    "Rest, settled, max hold error mm",
    original.round(2),
    length[-1].round(2),
    np.abs(length - original).max(0).round(2),
)
print("Residual tip travel last step mm", norm(tip[-1] - tip[-2]).round(3))
print("Arm hold samples", len(hold), "time", hold[-1]["dt"] * (len(hold) - 1))


def gaps(rows):
    return 1000 * np.array(
        [v["lip"] for r in rows if r["name"] == "chr_mine_pick" for v in r["values"]]
    )


print("Max absolute thickness change mm", np.abs(gaps(base) - gaps(trial)).max())
assert np.abs(gaps(base) - gaps(trial)).max() < 0.01
assert np.max(np.abs(length[-1] - original)) < 3
assert np.max(np.abs(length - original)) < 5
for folder in (old, room):
    cycle = get(folder, "cycleSlip" if folder == old else stroke_name)
    assert [v["j"] for v in cycle] == list(range(81))
    stroke = lengths([v["points"] for v in cycle[:35]])
    print(
        folder.name,
        "stroke length error range mm",
        (stroke - original).min(0).round(2),
        (stroke - original).max(0).round(2),
    )
    if folder == room:
        assert all(len(v["hits"]) == 4 for v in cycle[:35])
        assert not any(any(v["hits"]) for v in cycle[:35])
        assert np.abs(stroke - original).max() < 5
        assert np.allclose(stroke[18], length[0], rtol=0, atol=0.001)

# Compare the entire exposed half, including both walls away from the binding.

b = (room / "amemori_sumiha.glb").read_bytes()
n = struct.unpack_from("<I", b, 12)[0]
g = json.loads(b[20 : 20 + n])


def read_positions(i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    return np.ndarray(
        (a["count"], 3),
        "<f4",
        b,
        28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0),
        strides=(v.get("byteStride", 12), 4),
    )


ms = [
    g["meshes"][o["mesh"]]
    for o in g["nodes"]
    if "Draped silk" in o.get("name", "") and "mesh" in o
]
assert len(ms) == 4
x = (
    np.array(
        [
            read_positions(m["primitives"][0]["attributes"]["POSITION"])[:2337]
            for m in ms
        ]
    ).reshape(4, 41, 57, 3)
    * 1000
)


def length(x):
    return np.linalg.norm(np.diff(x, axis=1), axis=-1).sum(1)


assert np.allclose(length(x)[:, -1], original, atol=0.01)
for source, stem in ((old, "settle"), (room, args.trial)):
    errors = np.array(
        [
            length(np.asarray(v["grid"]).reshape(4, 41, 57, 3) * 1000) - length(x)
            for v in get(source, stem)
            if v["grid"] is not None
        ]
    )[:, :, 28:]
    print(
        stem,
        "outer half length error mm, peak by sample",
        np.abs(errors).max((1, 2)).round(2),
        "settled mean absolute",
        np.abs(errors[-1]).mean(),
    )
    if source == room:
        assert np.abs(errors[-1]).max() < 9 and np.abs(errors).max() < 11


control = get(old, "settle")
assert all(a["bones"] == b["bones"] for a, b in zip(control, all_steps, strict=True))
assert np.max(np.abs(gap - 1000 * np.array([v["gap"] for v in control[18:]]))) < 0.001
for rows, label in [(control, "154"), (all_steps, "155")]:
    grid = 1000 * np.array(rows[-1]["grid"]).reshape(4, 41, 57, 3)
    for h in (90, 120, 150):
        shift = tip_offset(grid, h)
        print(label, h, "mm horizontal X,Z from vertical R/L", shift.round(2))
        if rows is all_steps and h == 120:
            assert np.max(norm(shift)) < 3
    positions = 1000 * np.array([v["points"] for v in rows[18:]])[:, ::2, -1]
    print(
        label,
        "last 5 steps peak movement mm",
        norm(np.diff(positions[-6:], axis=0)).max(),
    )
