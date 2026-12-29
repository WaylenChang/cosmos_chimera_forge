"""Recheck all ten digits on independent replacements and reconcile the completed 453 comparison."""

from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from motion430_stage import require, MODEL
from motion429_hands import SIDES, DIGITS
from motion430_fist import deform, surface
from motion434_screen import fk
from human_deformation import read
from motion502_digits import test_points

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion569"


def confirm(tag, k):
    root = ART / ("motion" + tag)
    base = ART / "astraArt18/fitting" / root.name
    path = root / "views" / (k + ".json")
    data = json.loads(path.read_bytes())
    frames = data["frames"]
    require(data["entry"] == data["clip"] == k and len(frames) == data["n"], "mount")
    pins = json.loads((base / (tag + ".json")).read_bytes())["inputs"]
    served = json.loads((base / data["folder"] / "served.json").read_bytes())
    require(
        served
        == {
            "studio.js": pins["studio.js"],
            "amemori_sumiha-astra_fit.glb": pins[MODEL],
        },
        "hash",
    )
    raw, d, a = read(base / MODEL)
    require(sha256(raw).hexdigest() == pins[MODEL], "model drift")
    q = {b: np.array([x["joints"][b][3:] for x in frames]) for b in frames[0]["joints"]}
    q.update(time=np.arange(len(frames)), hip=np.zeros((len(frames), 3)))
    _, delta = fk(d, a, q)
    rec = dict(clip=k, study=tag, frames=len(frames))
    result = {}
    for side in SIDES:
        f, labels, g, x = surface(d, a, side)
        ids = [
            np.flatnonzero([name.startswith(label) for name in labels])
            for label in (*DIGITS, "Hand")
        ]
        require(sum(map(len, ids)) == len(f) and min(map(len, ids)) > 0, "groups")
        hits = {}
        for i in range(len(frames)):
            p = deform(g, {name: delta[name][i] for name in g}, len(x))
            counts = test_points(p, f, ids, labels)
            if counts:
                hits[i] = dict(counts)
        rec[side] = len(hits)
        result[side] = hits
    print(rec, flush=True)
    (OUT / (k + ".json")).write_text(
        json.dumps(
            dict(
                summary=rec, receipt=sha256(path.read_bytes()).hexdigest(), hits=result
            ),
            indent=2,
        )
    )


def main():
    OUT.mkdir(exist_ok=True)
    p = ART / "motion453/pairs"
    rows = []
    for file in sorted(p.glob("chr_*.json")):
        x = json.loads(file.read_bytes())
        for tag, r in x["branches"].items():
            control = json.loads((p / (tag + "_" + file.name)).read_bytes())
            raw = ART / ("motion" + tag) / "views" / file.name
            require(
                control["source"] == sha256(raw.read_bytes()).hexdigest()
                and control["result"] == r
                and len(r["crossings"]) == 9,
                "control " + str(raw),
            )
        rows.append(x["summary"])
    total = {
        k: sum(r[k] for r in rows)
        for k in ("frames", "old", "new", "added", "increased")
    }
    require(len(rows) == 93 and total["frames"] == 4149, "scope")
    (OUT / "paired.json").write_text(
        json.dumps(dict(totals=total, records=rows), indent=2)
    )
    for tag, k in [
        ("566", "chr_emote_no"),
        ("492", "chr_ledge_climb_up"),
        ("559", "chr_field_deploy"),
    ]:
        confirm(tag, k)


if __name__ == "__main__":
    main()
