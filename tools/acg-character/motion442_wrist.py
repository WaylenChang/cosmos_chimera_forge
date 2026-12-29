"""Compare forearm and hand swing/twist in the actual 428 bind frame."""

import csv
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import motion429_hands as h
from motion430_free import axis_rotation
from motion429_rig import require
from motion432_extra import unit
from motion430_stage import release

OUT = h.BASE / "motion442"


def evaluate(rev, focus=False):
    root = h.BASE / ("motion" + rev)
    folder = h.BASE / "astraArt18/fitting" / root.name
    meta = json.loads((folder / (rev + ".json")).read_bytes())["inputs"]
    model = "amemori_sumiha.glb"
    require(release.digest(folder / model) == meta[model], "model")
    _, d, a = h.read(folder / model)
    order, inv, _ = h.rig(d, a)
    bind = {k: np.linalg.inv(v) for k, v in inv.items()}
    selected = {
        r["clip"] for r in json.loads((h.BASE / "motion432/trial.json").read_bytes())
    }
    records = []
    for clip, t, data in h.clips(d, a, order):
        path = (root / "focus" if focus else root) / "views" / (clip + ".json")
        if clip not in selected or not path.exists():
            continue
        read = json.loads(path.read_bytes())
        if rev == "445":
            require(read["bare"], "bare")
        require(read["clip"] == clip == read["entry"], "name")
        served = json.loads((folder / read["folder"] / "served.json").read_bytes())
        require(
            served
            == {
                "studio.js": meta["studio.js"],
                "amemori_sumiha-astra_fit.glb": meta[model],
            },
            "player",
        )
        frames = read["frames"]
        now = np.array([f["time"] for f in frames])
        require(abs(now - np.arange(len(now)) / 30).max() < 1.0e-5, "time")
        for side in h.SIDES:
            upper, lower, hand = [side + k for k in ("UpperArm", "LowerArm", "Hand")]
            axis = unit(bind[hand][:3, 3] - bind[lower][:3, 3])
            row = dict(clip=clip, side=side, n=len(now))

            def calc(mounted):
                def delta(p, c):
                    parent = R.from_matrix(bind[p][:3, :3])
                    r = R.from_matrix(inv[c][:3, :3])
                    if mounted:
                        q = R.from_quat([f["joints"][c][3:] for f in frames])
                    else:
                        q = Slerp(t, R.from_quat(data[c, "rotation"]))(
                            now.clip(*t[[0, -1]])
                        )
                    return parent * q * r

                fore = delta(upper, lower)
                wrist = delta(lower, hand)
                _, roll = axis_rotation(fore, axis)
                bend, spin = axis_rotation(wrist, axis)
                temporal = (wrist[1:] * wrist[:-1].inv()).magnitude()
                prefix = "live_" if mounted else "glb_"
                for k, x in dict(
                    roll=roll, spin=spin, bend=bend.magnitude(), step=temporal
                ).items():
                    i = abs(x).argmax()
                    row[prefix + k] = round(float(np.degrees(abs(x[i]))), 3)
                    row[prefix + k + "_at"] = int(i) + int(k == "step")
                return fore, wrist

            f, w = calc(False)
            fc, wc = calc(True)
            row["distal_deg"] = round(
                float(np.degrees(((fc * wc) * (f * w).inv()).magnitude()).max()), 3
            )
            records.append(row)
    OUT.mkdir(exist_ok=True)
    with (OUT / ("wrist" + rev + ("focus" if focus else "") + ".csv")).open(
        "w", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(rev, len(records) // 2, sum(r["n"] for r in records) // 2)
    for k, threshold in [("roll", 95), ("spin", 12), ("bend", 40), ("step", 18)]:
        for prefix in ["glb_", "live_"]:
            name = prefix + k
            print(
                name,
                sum(r[name] > threshold for r in records),
                [
                    (r["clip"][4:], r["side"][0], r[name], r[name + "_at"])
                    for r in sorted(records, key=lambda r: -r[name])[:5]
                ],
            )


if __name__ == "__main__":
    for rev in sys.argv[1:]:
        evaluate(rev.removesuffix("focus"), rev.endswith("focus"))
