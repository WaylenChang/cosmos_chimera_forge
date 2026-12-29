"""Compare matched room captures. Preserve per-panel and per-contact regressions."""

import json
import sys
from collections import defaultdict
import numpy as np
from silk115 import clips, src, dst
import verify_silk91 as audit

room = dst if len(sys.argv) == 1 else dst.with_name("rain82silk" + sys.argv[1])


def load(name):
    if (room / name / "mount.json").read_bytes() != (
        dst / "base/mount.json"
    ).read_bytes():
        raise ValueError("Outfit drift")
    import hashlib

    pins = json.loads((room / name / "served.json").read_bytes())
    if (
        pins[audit.MODEL] != audit.GLB
        or pins["studio.js"]
        != hashlib.sha256((room / "studio.js").read_bytes()).hexdigest()
    ):
        raise ValueError("Player drift")
    return json.loads((room / name / "result.json").read_bytes())["results"]


def save(name, value):
    (room / name).write_text(
        json.dumps(value, indent=1, allow_nan=False), encoding="utf8"
    )


def compare(old=None, new=None):
    if old is None and new is None:
        old = audit.load("base", src, dst)
        new = load("check")
    assert {r["name"] for r in new} == set(clips)
    stats = {}
    regress = []
    for x, y in zip(old, new, strict=True):
        assert all(x[k] == y[k] for k in ("name", "j", "t", "bones", "loads"))
        assert len(x["values"]) == len(y["values"]) == 4
        for p, q in zip(x["values"], y["values"], strict=True):
            assert p["n"] == q["n"] and q["seam"] < 1e-5
            assert p["columns"][-1]["root"] == q["columns"][-1]["root"]
            if (
                q["strain"][2] > p["strain"][2] + 1e-6
                or q["maxEdge"] > p["maxEdge"] + 1e-6
            ):
                regress.append(
                    [
                        x["name"],
                        x["j"],
                        p["n"],
                        p["strain"][2],
                        q["strain"][2],
                        p["maxEdge"],
                        q["maxEdge"],
                    ]
                )
    for name in clips:
        values = []
        vel = []
        for data in (old, new):
            frames = [x for x in data if x["name"] == name]
            assert [x["j"] for x in frames] == list(range(len(frames)))
            assert frames[-2]["t"] == 0
            rows = [audit.measure(p) for x in frames for p in x["values"]]
            means = {
                k: np.mean([r[k] for r in rows], axis=0).tolist()
                for k in ["bands", "strain", "drop", "arc", "lateral", "paths"]
            }
            means.update(
                frames=len(frames),
                peak=max(r["maxEdge"] for r in rows),
                minDrop=min(r["drop"] for r in rows),
            )
            points = np.array([[p["points"] for p in x["values"]] for x in frames])
            vel.append(np.diff(points.reshape(-1, 4, 9, 15, 3)[:, :, 2:, 4:], axis=0))
            values.append(means)
        speed = np.linalg.norm(vel[1]) / np.linalg.norm(vel[0])
        delta = np.linalg.norm(vel[1] - vel[0]) / np.linalg.norm(vel[0])
        stats[name] = [*values, dict(speed=speed, change=delta)]
        print(
            name,
            *(
                np.round([r["strain"][2], r["peak"], r["drop"], r["bands"][1]], 3)
                for r in values
            ),
            round(speed, 3),
        )
    save("metrics.json", stats)
    save("regressions.json", regress)


def contacts(old=None, new=None):
    if old is None and new is None:
        old = audit.load("basehit", src, dst)
        new = load("checkhit")
    assert len(old) == len(new) == 4 * len(clips)
    changes = []
    counts = {name: defaultdict(lambda: [0, 0, 0, 0]) for name in clips}
    for a, b in zip(old, new, strict=True):
        assert (a["name"], a["t"]) == (b["name"], b["t"])
        for key in sorted(a["hits"].keys() | b["hits"].keys()):
            x, y = a["hits"].get(key, 0), b["hits"].get(key, 0)
            other = [p.split(".")[0] for p in key.split("|") if "Draped silk" not in p]
            label = (
                other[0]
                if other
                else "separate"
                if key.startswith("separate:")
                else "opposite"
                if "|" in key
                else "self"
            )
            row = counts[a["name"]][label]
            row[0] += x
            row[1] += y
            row[2] += int(y > x)
            row[3] += int(y > x == 0)
            if x != y:
                changes.append([a["name"], a["t"], key, x, y])
    for name, group in counts.items():
        print(
            name, *(group[k] for k in ["self", "opposite", "separate", "Knife pleat"])
        )
    save("contacts.json", dict(counts=counts, changes=changes))


if __name__ == "__main__":
    if (room / "check/result.json").exists():
        compare()
    if (room / "checkhit/result.json").exists():
        contacts()
