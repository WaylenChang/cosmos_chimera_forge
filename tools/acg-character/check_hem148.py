"""Check final skirt triangles and centerline samples from the mounted room."""

import argparse
import base64
import hashlib
import json
import numpy as np
from resume_amemori import ROOT, GLB

room = ROOT / "rain82hem148"
parser = argparse.ArgumentParser()
parser.add_argument("capture", nargs="?", default="audit")
args = parser.parse_args()
folder = room / args.capture
served = json.loads((folder / "served.json").read_bytes())
if (
    served["studio.js"] != hashlib.sha256((room / "studio.js").read_bytes()).hexdigest()
    or served["amemori_sumiha-astra_fit.glb"] != GLB
):
    raise ValueError("Capture differs from mounted player")
data = json.loads((folder / "result.json").read_bytes())
rows = data["results"]
for key, images in data["pictures"].items():
    for angle, img in zip(("hip", "side", "back"), images, strict=True):
        (folder / f"{key}-{angle}.jpg").write_bytes(base64.b64decode(img.split(",")[1]))
for name in data["summary"]:
    group = [r for r in rows if r["name"] == name]
    if not group or [r["j"] for r in group] != list(range(len(group))):
        raise ValueError(name)
    p = np.array([[x[1] for x in r["panels"]] for r in group]).reshape(
        len(group), -1, 19, 3
    )
    arc = np.linalg.norm(np.diff(p, axis=2), axis=-1).sum(axis=2)
    drop = p[:, :, 0, 1] - p[:, :, -1, 1]
    if not np.isfinite(p).all():
        raise ValueError(name)
    print(
        name,
        len(group),
        "poses, arc and drop min/median/max mm",
        np.round(np.percentile(arc, [0, 50, 100]) * 1000, 1),
        np.round(np.percentile(drop, [0, 50, 100]) * 1000, 1),
    )
    for r in group:
        if r["hits"]:
            print("Skirt", r["j"], r["hits"][:3])
print("Other contacts", sorted({x[0] for r in rows for x in r["attachments"]}))
print(
    len(rows),
    "poses",
    min(r["pinned"] for r in rows),
    "anchors, peak local displacement mm",
    max(r["waist"] for r in rows) * 1000,
)
if any(r["hits"] or r["waist"] > 1e-6 or not r["pinned"] for r in rows):
    raise ValueError("Check skirt contacts and waist")
