"""Verify the mining opening on the final bound surfaces and during a hold."""

import argparse
import hashlib
import json
from urllib.request import urlopen
import numpy as np
from resume_amemori import ROOT, GLB

parser = argparse.ArgumentParser()
parser.add_argument("trial", nargs="?", default="arc")
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
old = ROOT / "rain82drape152"
room = ROOT / "rain82drape153"


def get(d, name, source=None):
    folder = d / name
    served = json.loads((folder / "served.json").read_bytes())
    if served != {
        "studio.js": hashlib.sha256(
            ((source or d) / "studio.js").read_bytes()
        ).hexdigest(),
        "amemori_sumiha-astra_fit.glb": GLB,
    }:
        raise ValueError(name)
    if args.live and d == room and name.startswith("arms"):
        for f, h in served.items():
            with urlopen("http://127.0.0.1:18954/" + f, timeout=10) as response:
                if hashlib.sha256(response.read()).hexdigest() != h:
                    raise ValueError(f)
    return json.loads((folder / "result.json").read_bytes())["results"]


def norm(p):
    return np.linalg.norm(p, axis=-1)


for d, name in [(old, "soft"), (room, args.trial)]:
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

for d, name in [(old, "soft"), (room, args.trial)]:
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
base = get(old, "armsSoft")
trial = get(room, "arms" + args.trial.capitalize())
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
hold = get(room, args.trial)[18:]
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
    cycle = get(
        folder, "cycleSoft" if folder == old else "cycle" + args.trial.capitalize()
    )
    assert [v["j"] for v in cycle] == list(range(81))
    stroke = lengths([v["points"] for v in cycle[:35]])
    print(
        folder.name,
        "stroke length error range mm",
        (stroke - original).min(0).round(2),
        (stroke - original).max(0).round(2),
    )
    if folder == room:
        assert np.abs(stroke - original).max() < 5
        assert np.allclose(stroke[18], length[0], rtol=0, atol=0.001)
