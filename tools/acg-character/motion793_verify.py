"""Validate the packaged 793 take and its direct-launch receipts, never transfer poses by name."""

import sys
import json
import base64
import numpy as np
from motion791_stage import (
    m,
    base,
    OUT,
    STAGE,
    META,
    SPIN,
    read,
    write,
    SPEC,
    URL,
    ENTRY,
)
from motion434_screen import fk
from motion791_body import rig
from measure328 import run


def live():
    def select(code, probe, folder):
        if "--warm" in sys.argv:
            assert "steps-init<90" in code
            code = code.replace("steps-init<90", "steps-init<480")
        return code.replace("&gait=climb_move", "&gait=" + SPIN[4:]).replace(
            "'chr_climb_move'", repr(SPIN)
        )

    folder = run(True, False, STAGE, False, select)
    r = read(folder / "result.json")
    assert r["clip"] == SPIN
    pins = read(META)["inputs"]
    assert all(
        pins[k.replace("-astra_fit", "")] == v
        for k, v in read(folder / "served.json").items()
    )
    marks = r["marks"]
    a, b = marks[0], marks[-1]
    dt = (b["now"] - a["now"]) / 1000
    steps = np.diff([v["steps"] for v in marks])
    times = np.diff([v["now"] for v in marks])
    assert (
        dt >= 20
        and np.all(steps >= 0)
        and np.all(np.diff([v["paints"] for v in marks]) == 1)
    )
    score = dict(
        folder=folder.name,
        clip=SPIN,
        seconds=dt,
        fresh=float(np.count_nonzero(steps) / dt),
        hz=float(steps.sum() / dt),
        debt=b["debt"] - a["debt"],
        gap_ms=float(times.max()),
        p95_ms=float(np.percentile(times, 95)),
        initialDebt=a["debt"],
    )
    print(score)
    write(OUT / ("warm.json" if "--warm" in sys.argv else "timing.json"), score)


def verify():
    m.room.verify(STAGE, True, read(META), URL, ENTRY + "&gait=" + SPIN[4:])
    _, d, a = m.read(STAGE / m.MODEL)
    _, prev, _ = m.read(base.STAGE / m.MODEL)
    clips = {c["name"]: c for c in d["animations"]}
    assert len(clips) == len(prev["animations"]) + 1
    assert all(
        c == clips[c["name"]] for c in prev["animations"] if c["name"] not in SPEC
    )
    js = (STAGE / "studio.js").read_text("utf8")
    rows = []
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        kind, n, e = SPEC[k]
        tag = row["camera"]
        q = dict(np.load(OUT / (k + ".npz")))
        assert row["source"] == m.digest(OUT / (k + ".npz"))
        c = clips[k]
        for ch in c["channels"]:
            tar = ch["target"]
            bone = (
                d["nodes"][tar["node"]]["name"] if tar["path"] == "rotation" else "hip"
            )
            slot = c["samplers"][ch["sampler"]]
            u = a(slot["input"]).ravel()
            vals = a(slot["output"])
            assert np.max(np.abs(u - q["time"])) < 2e-7
            assert (
                np.max(
                    np.linalg.norm(vals - q[bone], axis=1)
                    if bone == "hip"
                    else np.minimum(
                        np.linalg.norm(vals - q[bone], axis=1),
                        np.linalg.norm(vals + q[bone], axis=1),
                    )
                )
                < 2e-7
            )
        group = json.JSONDecoder().raw_decode(js.split(f"const props{tag}=")[1])[0]
        mesh = group["parts"][row["held"]]
        verts = np.unique(
            np.frombuffer(base64.b64decode(mesh["position"]), "<f4").reshape(-1, 3),
            axis=0,
        )
        o, M = q["origin"], q["rotation"]
        low = (M[:, 1] @ verts.T + o[:, 1, None]).min()
        marker = (
            rig.hammer.mark("chr_atk_melee_front") if kind == "hammer" else [0, 0.76, 0]
        )
        p = o + M @ marker
        hit = e * 4
        v = p[hit + 1] - p[hit - 1]
        align = float(v @ M[hit, :, 2] / np.linalg.norm(v))
        assert align > 0.8 and p[hit, 2] > 0.8 and abs(p[hit, 0]) < 0.13 and low > 0
        sweep = "sweep" in k or k == SPIN
        follow = (
            p[:, 0]
            if sweep
            else -(o + M[:, :, 1] * 1.03775 if kind == "sword" else p)[:, 1]
        )
        stop = hit + int(np.argmax(follow[hit : hit + 76]))
        assert stop > hit and follow[stop] - follow[hit] > 0.3
        nodes, delta = fk(d, a, q)
        forward = delta["Head"][hit, :3, 2]
        gaze_deg = float(np.rad2deg(np.arctan2(forward[0], forward[2])))
        assert abs(gaze_deg) < 15
        roll = {}
        opposition = {}
        curl = {}
        for side, s in [("Left", 1), ("Right", -1)]:

            def at(b):
                return nodes[side + b][:, :3, 3]

            axis = M[:, :, 1]
            order = np.stack(
                [
                    ((at(f + "Proximal") - o) * axis).sum(1)
                    for f in ("Index", "Middle", "Ring", "Little")
                ]
            )
            assert np.all(np.diff(order, axis=0) < 0)

            # Both hands curl toward the shaft, with opposing thumbs and mirrored winding.
            def radial(name):
                x = at(name) - o
                r = x - axis * (x * axis).sum(1)[:, None]
                return r / np.linalg.norm(r, axis=1)[:, None]

            thumb = radial("ThumbDistal")
            opposition[side] = float(np.max((thumb * radial("IndexDistal")).sum(1)))
            assert opposition[side] < -0.75
            for finger in ("Thumb", "Index", "Middle", "Ring", "Little"):
                start, end = radial(finger + "Proximal"), radial(finger + "Distal")
                turn = (np.cross(start, end) * axis).sum(1)
                sign = s if finger == "Thumb" else -s
                curl[side + finger] = float(np.min(sign * turn))
                assert curl[side + finger] > 0.25
            roll[side] = [float(order[0].mean()), float(order[-1].mean())]
        yaw = np.unwrap(np.arctan2(delta["Hips"][:, 0, 2], delta["Hips"][:, 2, 2]))
        spin = float(np.rad2deg(yaw[-1] - yaw[0]))
        assert abs(spin - (360 if k == SPIN else 0)) < 0.01
        audit = read(OUT / (k + ".audit.json"))
        contact = read(OUT / (k + ".contact.json"))
        assert (
            audit["source"] == contact["source"] == row["source"]
            and contact["samples"] == n * 4 + 1
        )
        assert (
            not any(contact[b] for b in ["body", "weapon", "pair"])
            and not audit["digits"]
        )
        preview = read(OUT / (k + ".preview.json"))
        assert preview["receipt"] == m.digest(OUT / "views" / (k + ".json"))
        entry = dict(
            clip=k,
            seconds=n / 30,
            previous=base.SPEC[k][1] / 30 if k in base.SPEC else None,
            hit=e,
            hit_m=p[hit].tolist(),
            dot=align,
            end=stop / 4,
            travel_m=float(follow[stop] - follow[hit]),
            ground_m=float(low),
            spin=spin,
            grasp_m=roll,
            opposition=opposition,
            curl=curl,
            headYaw=gaze_deg,
            roll=audit["roll"],
            maxGap_mm=max(contact["max_mm"]),
            samples=contact["samples"],
            preview=preview,
        )
        print(
            k,
            n,
            e,
            round(align, 3),
            round(stop / 4, 2),
            round(entry["travel_m"], 3),
            round(low, 3),
            audit["roll"],
        )
        rows.append(entry)
    assert len(rows) == len(SPEC)
    write(OUT / "verified.json", rows)


if __name__ == "__main__":
    if "--live" in sys.argv:
        live()
    else:
        verify()
