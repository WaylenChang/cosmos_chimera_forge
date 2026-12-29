"""Compare Amemori 149 against the mounted 148 skirt with matched poses."""

import argparse
import base64
import hashlib
import json
from urllib.request import urlopen
import numpy as np
from resume_amemori import ROOT, GLB

parser = argparse.ArgumentParser()
parser.add_argument("capture", nargs="?", default="drape")
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
dst = ROOT / "rain82hem149"


def capture(room, folder, live=False):
    path = room / folder
    manifest = json.loads((path / "served.json").read_bytes())
    if manifest != {
        "studio.js": hashlib.sha256((room / "studio.js").read_bytes()).hexdigest(),
        "amemori_sumiha-astra_fit.glb": GLB,
    }:
        raise ValueError("Stale capture")
    if live:
        for name, digest in manifest.items():
            with urlopen("http://127.0.0.1:18950/" + name, timeout=10) as stream:
                if hashlib.sha256(stream.read()).hexdigest() != digest:
                    raise ValueError(name)
    data = json.loads((path / "result.json").read_bytes())
    for key, images in data["pictures"].items():
        angles = (
            ["hip", "side", "back", "front"] if room == dst else ["hip", "side", "back"]
        )
        for angle, img in zip(angles, images, strict=True):
            if room == dst:
                (path / f"{key}-{angle}.jpg").write_bytes(
                    base64.b64decode(img.split(",")[1])
                )
    return data


base = capture(ROOT / "rain82hem148", "audit")
trial = capture(dst, args.capture, args.live)
rows = trial["results"]
if len(rows) != 203:
    raise ValueError("Incomplete sequence")
for a, b in zip(base["results"], rows, strict=True):
    for key in ("name", "j", "pinned"):
        if a[key] != b[key]:
            raise ValueError(key)
    if [x[0] for x in a["panels"]] != [x[0] for x in b["panels"]]:
        raise ValueError("Panel change")
    if a["pinned"] != 2190 or not np.isfinite(b["waist"]):
        raise ValueError("Unexpected waistband")
    if b["hits"]:
        print(b["name"], b["j"], b["hits"][:3])


def points(data):
    p = (
        np.array(
            [[panel[1] for panel in row["panels"]] for row in data["results"]]
        ).reshape(203, 42, 19, 3)
        * 1000
    )
    if not np.isfinite(p).all():
        raise ValueError("Non-finite position")
    return p


for label, data in [("148", base), ("149", trial)]:
    p = points(data)
    arc = np.linalg.norm(np.diff(p, axis=2), axis=-1).sum(axis=2)
    drop = p[:, :, 0, 1] - p[:, :, -1, 1]
    idle = p[[r["name"] == "chr_idle" for r in rows]]
    print(label, "idle median width/depth mm at waist, middle, hem")
    print(np.median(np.ptp(idle, axis=1), axis=0)[::9, ::2].round(1))
    print(
        "Median arc and drop mm",
        np.round([np.median(arc), np.median(drop)], 1),
        "minimum drop",
        round(drop.min(), 1),
    )
    print(
        "Other hits", sorted({x[0] for r in data["results"] for x in r["attachments"]})
    )
print(
    "Waist mm",
    max(r["waist"] for r in rows) * 1000,
    "skirt hits",
    sum(len(r["hits"]) for r in rows),
)
if any(r["hits"] or r["waist"] > 1e-6 or not r["pinned"] for r in rows):
    raise ValueError("Check skirt contacts and waist")
