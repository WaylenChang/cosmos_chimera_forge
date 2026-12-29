"""Reopen the private 818 GLB and compare every branch against 817E."""

from motion818_stage import base, c, TAG, STAGE, OUT, META, patch, write, read
import motion816_audit as audit
from motion817_audit import measure
from motion817_carry import h, world, grips, norm, MODES, SIDES, np, pair
from motion818_heavy import AXES, carry


def check():
    with patch.multiple(
        audit,
        STAGE=STAGE,
        META=META,
        OUT=OUT,
        TAG=TAG,
        Study=lambda stage=base.STAGE: c.Study(stage),
    ):
        audit.run()


def metrics():
    a, b = c.Study(base.STAGE), c.Study(STAGE)
    h.b = h.source.b = b.b
    report = {}
    stations = {}
    for k, r in b.menu.items():
        if r.get("stem") in AXES and r["family"] == "heavy":
            x, y = a.read(k), b.read(k)
            g = grips(y)
            events = np.asarray(b.clips[k]["extras"]["events30"], int) * 4
            station = g["Right"][0][:, 1]
            u = grips(x)["Right"][0][:, 1]
            row = dict(
                rear_mm=float(abs(g["Left"][0][:, 1] + 0.28).max() * 1000),
                guide_change_mm=float(abs(station - u).max() * 1000),
                end=float(station[-1] * 1000),
                keys=len(station),
            )
            if k.startswith("chr_atk"):
                row["impact"] = (station[events] * 1000).tolist()
                row["hit_mm"] = float(
                    norm(x["origin"][events] - y["origin"][events]).max() * 1000
                )
            else:
                row["front_mm"] = float(
                    abs(station - carry(r["stem"])["Right"]).max() * 1000
                )
            stations[k] = row
        if (
            not r.get("adventure")
            or r.get("mode") not in MODES
            or r["family"] == "unarmed"
        ):
            continue
        row = report[k] = {
            "mode": r["mode"],
            "stem": r["stem"],
            "family": r["family"],
            "pair": pair(r),
        }
        for tag, s in (("old", a), ("new", b)):
            q = s.read(k)
            W = world(q, s.b)
            i = measure(s, k, q)
            D = W["Neck"][1] - q["hip"]
            i["pitch"] = float(np.rad2deg(np.arctan2(D[:, 2], D[:, 1])).mean())
            i["keys"] = len(D)
            for d in SIDES:
                reach = 1000 * norm(W[d + "Hand"][1] - W[d + "UpperArm"][1])
                i[d + "Reach"] = [
                    float(np.min(reach)),
                    float(np.mean(reach)),
                    float(np.max(reach)),
                ]
            row[tag] = i
        row["speed"] = b.clips[k]["extras"].get("strideSpeedMps")
    write(OUT / "posture.json", report)
    write(OUT / "stations.json", stations)
    for label in ("old", "new"):
        data = [i[label] for i in report.values() if i["pair"]]
        print(label, len(data), sum(i["keys"] for i in data))
        for field in ["above_mm", "plane_mm", "wrist"]:
            print(
                field,
                max(
                    (i[label][d][field], k, d)
                    for k, i in report.items()
                    if i["pair"]
                    for d in SIDES
                ),
            )
        print(
            "floor",
            min((i[label]["floor_mm"], k) for k, i in report.items() if i["pair"]),
        )
        print(
            "mean run",
            np.mean(
                [
                    i[label][d + "Reach"][1]
                    for i in report.values()
                    if i["pair"] and i["mode"] == "run"
                    for d in SIDES
                ]
            ),
        )
    for field in ("rear_mm", "front_mm", "hit_mm", "guide_change_mm"):
        print(field, max((v[field], k) for k, v in stations.items() if field in v))
    print("support", max((i["new"].get("support_mm", 0), k) for k, i in report.items()))
    print("unarmed", b.clips["chr_adv_unarmed_run"]["extras"])
    assert not any(
        i["new"][d]["above_keys"] for i in report.values() if i["pair"] for d in SIDES
    )
    assert all(
        i["rear_mm"] < 0.01 and i.get("front_mm", 0) < 0.01 for i in stations.values()
    )


if __name__ == "__main__":
    import sys

    if "--pose" in sys.argv:
        metrics()
    else:
        check()
