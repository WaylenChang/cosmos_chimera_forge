"""Verify the mining opening on the final bound surfaces and during a hold."""

import argparse
import hashlib
import json
from urllib.request import urlopen
import numpy as np
from resume_amemori import ROOT, GLB

parser = argparse.ArgumentParser()
parser.add_argument("trial", nargs="?", default="3")
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
old = ROOT / "rain82fall150"
room = ROOT / "rain82join151"


def get(d, name):
    folder = d / name
    served = json.loads((folder / "served.json").read_bytes())
    if served != {
        "studio.js": hashlib.sha256((d / "studio.js").read_bytes()).hexdigest(),
        "amemori_sumiha-astra_fit.glb": GLB,
    }:
        raise ValueError(name)
    if args.live and d == room and name.startswith("arms"):
        for f, h in served.items():
            with urlopen("http://127.0.0.1:18952/" + f, timeout=10) as response:
                if hashlib.sha256(response.read()).hexdigest() != h:
                    raise ValueError(f)
    return json.loads((folder / "result.json").read_bytes())["results"]


def norm(p):
    return np.linalg.norm(p, axis=-1)


for d, name in [(old, "mineHold"), (room, "return" + args.trial)]:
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

base = get(old, "armD")
trial = get(room, "arms" + args.trial)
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
