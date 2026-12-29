"""Inspect skirt motion and sleeve seam samples in the mounted 150 room."""

import argparse
import hashlib
import json
import numpy as np
from urllib.request import urlopen
from resume_amemori import ROOT, GLB

parser = argparse.ArgumentParser()
parser.add_argument("capture", nargs="?", default="checkD")
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
room = ROOT / "rain82fall150"
old = ROOT / "rain82hem149"


def read(folder):
    manifest = json.loads((folder / "served.json").read_bytes())
    if manifest != {
        "studio.js": hashlib.sha256(
            (folder.parent / "studio.js").read_bytes()
        ).hexdigest(),
        "amemori_sumiha-astra_fit.glb": GLB,
    }:
        raise ValueError("Stale capture")
    if args.live and folder.parent == room:
        for f, h in manifest.items():
            with urlopen("http://127.0.0.1:18951/" + f, timeout=12) as response:
                if hashlib.sha256(response.read()).hexdigest() != h:
                    raise ValueError(f)
    return json.loads((folder / "result.json").read_bytes())["results"]


base = read(old / "drape")
trial = read(room / args.capture)
if len(trial) != 203:
    raise ValueError("Short capture")
for a, b in zip(base, trial, strict=True):
    if (a["name"], a["j"]) != (b["name"], b["j"]) or [x[0] for x in a["panels"]] != [
        x[0] for x in b["panels"]
    ]:
        raise ValueError("Unmatched pose")
    if b["hits"]:
        print("Hit", b["name"], b["j"], b["hits"][:4])
    if b["pinned"] != 2190 or not 0 <= b["waist"] < 1e-6:
        raise ValueError("Waist moved")


def norm(p):
    return np.linalg.norm(p, axis=-1)


for name in dict.fromkeys(x["name"] for x in trial):
    for i, rows in enumerate([base, trial]):
        group = [r for r in rows if r["name"] == name]
        p = (
            np.array([[x[1] for x in r["panels"]] for r in group]).reshape(
                -1, 42, 19, 3
            )
            * 1000
        )
        if not np.isfinite(p).all():
            raise ValueError(name)
        q = p[:, :, -1] - p[:, :, 0]
        step = norm(np.diff(q, axis=0))
        acc = norm(np.diff(q, n=2, axis=0))
        print(
            name,
            149 + i,
            "p95/peak step, p95/peak second diff, min drop",
            np.round(
                [
                    *np.percentile(step, [95, 100]),
                    *np.percentile(acc, [95, 100]),
                    -q[:, :, 1].max(),
                ],
                2,
            ),
        )
    s = np.array([r["sleeve"] for r in group]).reshape(-1, 4, 9, 6, 4) * 1000
    if not np.isfinite(s).all():
        raise ValueError(name)
    seam = norm(s[:, ::2, ::8, :, :3] - s[:, 1::2, ::8, :, :3]).max()
    if seam > 0.01:
        raise ValueError("Open sleeve seam")
    print(
        "sleeve seam mm",
        round(seam, 4),
        "lip mm",
        round(np.median(s[:, :, 1:8, -1, 3]), 3),
        "free up",
        int((s[:, :, 8, 2:, 1] > s[:, :, 6, 2:, 1]).sum()),
    )
print("Other contacts", sorted({x[0] for r in trial for x in r["attachments"]}))
if any(r["hits"] for r in trial):
    raise ValueError("Skirt contacts")
