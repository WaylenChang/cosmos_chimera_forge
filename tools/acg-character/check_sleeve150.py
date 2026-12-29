"""Compare the sleeves after clip entry including the first five steps."""

from resume_amemori import ROOT
import json
import hashlib
import numpy as np

room = ROOT / "rain82fall150"


def get(folder, src):
    d = room / folder
    manifest = json.loads((d / "served.json").read_bytes())
    if (
        manifest["studio.js"]
        != hashlib.sha256((src / "studio.js").read_bytes()).hexdigest()
    ):
        raise ValueError(folder)
    return json.loads((d / "result.json").read_bytes())["results"]


a = get("arm149", ROOT / "rain82hem149")
b = get("armD", room)
if len(a) != 89 or len(b) != 89:
    raise ValueError("Short capture")
for r, t in zip(a, b, strict=True):
    if r["name"] != t["name"] or r["j"] != t["j"] or r["bones"] != t["bones"]:
        raise ValueError("Pose changed")
for name in dict.fromkeys(r["name"] for r in a):
    old = set()
    for i, rows in enumerate([a, b]):
        g = [r for r in rows if r["name"] == name]
        hits = {
            (r["j"], x["n"], x["side"]) for r in g for x in r["values"] if x["hits"]
        }
        count = sum(len(x["hits"]) for r in g for x in r["values"])
        lip = np.array([x["lip"] for r in g for x in r["values"]]) * 1000
        print(
            name,
            149 + i,
            "median lip mm",
            round(np.median(lip), 3),
            "hits",
            count,
            "poses",
            sorted({k[0] for k in hits}),
        )
        if i:
            print("New mesh poses", sorted(hits - old))
        old = hits
