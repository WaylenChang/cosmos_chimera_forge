"""Inspect exported paths, equipment, contacts and hip directions, independent of authors."""

from motion815_stage import STAGE, OUT, TAG, m, read, write, digest
from motion807_stage import catalog, group, profile
from motion815_mobile import world, primary
from motion815_heavy import point
from motion810_grips import pose
from motion797_travel import matrix
from motion797_floor import hull
import numpy as np
import base64, json
from collections import Counter


def groups(js, cam):
    if cam == 446:
        return group(js, cam)[2]
    marker = f"const props{cam}="
    i = js.index(marker) + len(marker)
    if js.startswith("packed815(", i):
        i += len("packed815(")
    g, j = json.JSONDecoder().raw_decode(js, i)
    for t in g["tracks"].values():
        if isinstance(t.get("pose"), str):
            t["pose"] = np.frombuffer(
                base64.b64decode(t["pose"], validate=True), dtype="<f8"
            ).reshape(-1, 7)
    return g


def check():
    js = (STAGE / "studio.js").read_text("utf8")
    menu = catalog(js, "combat794")[2]
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    routes = read(OUT / "routes.json")
    assert (
        json.JSONDecoder().raw_decode(js.split("const routes815=", 1)[1])[0] == routes
    )
    stems = catalog(js, "types803")[2]
    assert len(stems) == 40
    for r in read(OUT / "sources.json"):
        assert digest(OUT.parent / r["folder"] / r["file"]) == r["source"]
    for stem in stems:
        for p, s in (
            ("sweep_l", "idle"),
            ("sweep_r", "idle"),
            ("rise", "crouch"),
            ("sneak_rise", "sneak"),
            ("roll", "roll_forward"),
            ("roll_left", "roll"),
            ("roll_right", "roll_right"),
            ("roll_backward", "roll_backward"),
            ("jump", "jump"),
            ("jump_left", "jump_left"),
            ("jump_right", "jump_right"),
            ("jump_backward", "jump_backward"),
        ):
            assert routes[f"chr_atk_{stem}_{p}"]["from"] == f"chr_adv_{stem}_{s}"
        assert any(r["from"] == "chr_adv_" + stem + "_run" for r in routes.values())
    _, d, a = m.read(STAGE / m.MODEL)
    b = profile(d, a)
    clips = {c["name"]: c for c in d["animations"]}
    result, measure = {}, {}
    actions = Counter()
    groups_seen = {}
    floor = {}
    for key, row in rows.items():
        cam = row["camera"]
        stem = row["stem"]
        if cam not in groups_seen and cam:
            groups_seen[cam] = groups(js, cam)
        g = groups_seen.get(cam)
        q = pose(d, a, clips[key])
        mode = row["mode"]
        n = row["frames"]
        if cam:
            t = g["tracks"][key]
            if cam == 446:
                assert len(t) == n + 1, key
            elif "pose" in t:
                x = np.asarray(t["pose"])
                assert (
                    x.shape[1] == 7
                    and len(x) in (4 * n + 1, 8 * n + 1)
                    and np.isfinite(x).all()
                ), key
            else:
                assert len(t["mount"]) == 16
        if row.get("adventure"):
            if mode not in ("jump", "roll"):
                continue
            axis, sign = dict(
                forward=(2, 1), backward=(2, -1), left=(0, 1), right=(0, -1)
            )[menu[key]["direction"]]
            dist = sign * (q["hip"][-1, axis] - q["hip"][0, axis])
            assert dist > (0.4 if mode == "jump" else 1.5), (key, dist)
            measure[key] = dist
            continue
        if key not in routes:
            raise ValueError(key)
        prev = routes[key]["from"]
        actions[menu[prev]["mode"]] += 1
        assert clips[key]["extras"]["events30"] == row["events"]
        if key.startswith("chr_atk_" + stem + "_") and (
            mode in ("rise", "sweep_l", "sweep_r")
            or row.get("direction") in ("left", "right", "backward")
        ):
            tick = 4 * row["event"]
            direction = row.get("direction")
            if mode == "roll":
                u = matrix(q["Root"]) @ matrix(q["Hips"])
                assert (u[tick] @ u[0].T)[1, 1] > 0.87, key
            right = direction == "right" or mode == "sweep_r"
            side = "Left" if right and row["family"] in ("dual", "unarmed") else "Right"
            if row["family"] == "mobile":
                side = primary(row)
            W = world(q, b)
            v = W[side + "Hand"][1]
            proxy = "wrist"
            if row["family"] == "heavy":
                p = np.asarray(t["pose"])[:: (len(t["pose"]) - 1) // (4 * n)]
                geom = hull(g["parts"][t["held"]])
                orient = matrix(p[:, 3:])
                v = p[:, :3] + orient @ point(dict(row, held=t["held"]), geom)
                proxy = "tool"
                floor[key] = float((p[:, 1] + (orient[:, 1] @ geom.T).min(1)).min())
            rise = mode == "rise" or direction == "backward"
            # Compare the strike in the moving hip frame.
            rel = v - q["hip"]
            speed = (
                (rel[tick + 4] - rel[tick - 4])[1 if rise else 0]
                * 15
                * (-1 if right else 1)
            )
            result[key] = dict(proxy=proxy, signed_mps=float(speed), event=row["event"])
    assert len(result) == 430, len(result)
    report = dict(
        tag=TAG,
        stems=len(stems),
        attacks=dict(actions),
        travel=len(measure),
        contacts=len(result),
        directionFlags={k: r for k, r in result.items() if r["signed_mps"] <= 0},
        floorFlags={k: v for k, v in floor.items() if v < -0.001},
    )
    write(
        OUT / "directions.json",
        dict(report, measure=measure, events=result, floor=floor),
    )
    print(report)


if __name__ == "__main__":
    check()
