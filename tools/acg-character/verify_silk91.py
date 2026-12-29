"""Compare mounted sleeve studies, retaining per-pose deltas."""

import base64
import json
import sys
import numpy as np
from hashlib import sha256
from resume_amemori import ROOT, MODEL, GLB, CLIPS

room = ROOT / "rain82silk91"
control = ROOT / "rain82silk90"


def load(folder, player, room=room):
    pins = json.loads((room / folder / "served.json").read_bytes())
    if (
        pins[MODEL] != GLB
        or pins["studio.js"] != sha256((player / "studio.js").read_bytes()).hexdigest()
    ):
        raise ValueError(folder)
    if (room / folder / "mount.json").read_bytes() != (
        room / "base" / "mount.json"
    ).read_bytes():
        raise ValueError("Outfit drift")
    return json.loads((room / folder / "result.json").read_bytes())["results"]


def summarize(rows):
    for key in (
        "bands",
        "paths",
        "strain",
        "maxEdge",
        "armDistance",
        "seam",
        "drop",
        "lateral",
        "arc",
    ):
        data = np.array([row[key] for row in rows])
        print(key, data.mean(axis=0).round(4), data.max(axis=0).round(4))


def measure(panel):
    cuff = panel["columns"][-1]
    delta = np.subtract(cuff["end"], cuff["root"])
    return dict(
        bands=np.divide(panel["bands"][:2], panel["bands"][2:]).tolist(),
        paths=panel["paths"],
        strain=panel["strain"],
        maxEdge=panel["maxEdge"],
        armDistance=panel["armDistance"],
        seam=panel["seam"],
        drop=cuff["drop"],
        lateral=float(np.linalg.norm(delta[[0, 2]])),
        arc=cuff["arc"],
    )


def compare(name, *, free_hem=False, write=True, room=room, control=control):
    inputs = [("base", control), (name, room)]
    old, new = [load(folder, player, room) for folder, player in inputs]
    for folder, _ in inputs if write else []:
        for key, shots in json.loads((room / folder / "result.json").read_bytes())[
            "pictures"
        ].items():
            for i, shot in enumerate(shots):
                (room / folder / f"{key}_{i}.jpg").write_bytes(
                    base64.b64decode(shot.split(",")[1])
                )
    for data in (old, new):
        for clip, n in {**CLIPS, "chr_craft_forge": 50}.items():
            assert [r["j"] for r in data if r["name"] == clip] == list(range(n))
        assert len(data) == 145 and all(len(row["values"]) == 4 for row in data)
    output = {}
    for clip in sorted({r["name"] for r in old}):
        rows = []
        for a, b in zip(old, new, strict=True):
            if a["name"] != clip:
                continue
            assert all(a[k] == b[k] for k in ("name", "j", "t", "bones", "loads"))
            for p, q in zip(a["values"], b["values"], strict=True):
                assert p["n"] == q["n"] and q["seam"] < 1e-5
                if free_hem:
                    # The lower opening can deflect horizontally. Check the
                    # supported rim and the vertical response independently.
                    x, y = p["columns"][-1], q["columns"][-1]
                    if "climb" in clip:
                        assert np.allclose(x["root"], y["root"], atol=1e-6, rtol=0)
                        assert abs(x["drop"] - y["drop"]) < 1e-6
                elif "climb" in clip:
                    assert p["columns"][-1] == q["columns"][-1]
                rows.append(dict(mesh=p["n"], j=a["j"], old=measure(p), new=measure(q)))

        def velocity(data):
            pts = np.array(
                [[p["points"] for p in r["values"]] for r in data if r["name"] == clip]
            )
            return np.diff(pts.reshape(-1, 4, 9, 15, 3)[:, :, 1:8, 4:13], axis=0)

        u, v = velocity(old), velocity(new)
        speed = float(np.linalg.norm(v) / np.linalg.norm(u))
        relative_change = float(np.linalg.norm(v - u) / np.linalg.norm(u))
        print(clip, len(rows), speed, relative_change)
        for version in ("old", "new"):
            summarize([r[version] for r in rows])
        print(
            "peak increases",
            sum(r["new"]["maxEdge"] > r["old"]["maxEdge"] for r in rows),
        )
        output[clip] = dict(rows=rows, speed=speed, velocityChange=relative_change)
    if not write:
        return output
    (room / name / "comparison.json").write_text(
        json.dumps(output, allow_nan=False), encoding="utf8"
    )


def contacts(name, *, write=True, room=room, control=control):
    old, new = [
        load(folder + "hit", player, room)
        for folder, player in [("base", control), (name, room)]
    ]
    assert len(old) == len(new) == 12
    changes = []
    counts = {}
    for a, b in zip(old, new, strict=True):
        assert (a["name"], a["t"]) == (b["name"], b["t"])
        for key in sorted(a["hits"].keys() | b["hits"].keys()):
            x, y = a["hits"].get(key, 0), b["hits"].get(key, 0)
            if "Draped silk" not in key:
                assert x == y
                continue
            other = [p.split(".")[0] for p in key.split("|") if "Draped silk" not in p]
            label = (
                other[0]
                if other
                else (
                    "separate"
                    if key.startswith("separate:")
                    else "opposite"
                    if "|" in key
                    else "self"
                )
            )
            totals = counts.setdefault(a["name"], {}).setdefault(label, [0, 0, 0, 0])
            totals[0] += x
            totals[1] += y
            totals[2] += int(y > x)
            totals[3] += int(y > x == 0)
            if x != y:
                changes.append([a["name"], a["t"], key, x, y])
    print(counts)
    if not write:
        return dict(counts=counts, changes=changes)
    (room / name / "contacts.json").write_text(
        json.dumps(dict(counts=counts, changes=changes), indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    compare(sys.argv[1])
    contacts(sys.argv[1])
