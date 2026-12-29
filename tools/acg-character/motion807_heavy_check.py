"""Bounded 807 two-hand source, seam, grip, tip and skin comparisons."""

import base64
import json
import motion807_heavy as h
from motion807_heavy import OUT, source, fk, SIDES, BALANCE, REAR, m, mv, tr
from motion434_screen import fk as skin_fk, skin_mesh
from motion445_skin import classify, test
from motion742_check import linear
from motion732_skin import regions, hits
import numpy as np


def keys(k):
    return dict(np.load(OUT / (k + ".npz")))


def audit(rows):
    runs = {}
    for k, r in rows.items():
        q = keys(k)
        assert m.digest(OUT / r["file"]) == r["source"]
        assert len(q["time"]) == r["frames"] * 4 + 1
        assert np.allclose(q["time"], np.arange(len(q["time"])) / 120)
        assert r["template"] == k and all(r[j] == v for j, v in h.menu[k].items())
        assert r["events"] == h.clips[k].get("extras", {}).get("events30", [])
        assert np.min(h.elevation(q, h.mesh(r))) > -0.00011
        if k.startswith("chr_adv"):
            assert np.min(h.lean(q)) > (25 if r["mode"] == "run" else 15)
            if r["held"] == "sword":
                v = h.mesh(r)
                tip = v[v[:, 1] > v[:, 1].max() - 0.001]
                y = h.elevation(q, tip)
                assert abs(y - 0.0006).max() < 0.00001
                assert (q["rotation"][:, 2, 1] < 0).all()
        if k.endswith(("_dash", "_sweep")):
            i = 4 * r["event"]
            split = h.leg(q, "Left")[0][i] - h.leg(q, "Right")[0][i]
            assert split[2] > 0.63 and q["hip"][i, 1] < 0.66
            if r["held"] != "spear" or k.endswith("_sweep"):
                v = h.mesh(r)
                head = q["origin"] + q["rotation"] @ v[v[:, 1].argmax()]
                assert head[i + 12, 0] - head[i - 12, 0] > 0.8
        if r["held"] in BALANCE:
            wrist = h.station(q)
            if k.startswith("chr_atk"):
                assert np.max(abs(wrist[np.array(r["events"]) * 4] - REAR)) < 0.001
                if not k.endswith(("_loop", "_finish")):
                    assert abs(wrist[0] - BALANCE[r["held"]]) < 0.001
                if not k.endswith(("_loop", "_start")):
                    assert abs(wrist[-1] - BALANCE[r["held"]]) < 0.001
                if k.endswith(("_jump", "_roll", "_front", "_burst")):
                    i = 4 * r["event"]
                    delta = h.leg(q, "Left")[0][i] - h.leg(q, "Right")[0][i]
                    assert delta[0] > 0.68 and abs(delta[2]) < 0.03
            else:
                assert np.max(abs(wrist - BALANCE[r["held"]])) < 0.001
        if k.endswith("_whirlwind"):
            start, loop, end = [keys(k + "_" + a) for a in ["start", "loop", "finish"]]
            for name in q:
                if name == "time":
                    continue
                stitched = np.concatenate(
                    [start[name][:-1], loop[name][:-1], loop[name][:-1], end[name]]
                )
                if stitched.shape[-1] == 4:
                    assert np.allclose(
                        abs((q[name] * stitched).sum(1)), 1, atol=1e-6
                    ), (k, name)
                else:
                    assert np.allclose(q[name], stitched, atol=1e-6), (k, name)
        h0 = h.readclip(k)
        results = {}
        for key, take in [("806", h0), ("807", q)]:
            high = {}
            for side in SIDES:
                ref = fk(take, h.b, side)
                upper, elbow, wrist = [
                    ref[side + part][1] for part in ["UpperArm", "LowerArm", "Hand"]
                ]
                u, v = h.unit(upper - elbow), h.unit(wrist - elbow)
                angle = np.degrees(np.arccos(np.clip(np.sum(u * v, axis=1), -1, 1)))
                radial = mv(tr(take["rotation"]), wrist - take["origin"])
                radius = np.linalg.norm(radial[:, [0, 2]], axis=1)
                high[side] = dict(
                    angle_deg=[angle.min(), angle.max()],
                    radius_m=[radius.min(), radius.max()],
                )
            v = h.mesh(r)
            point = v[v[:, 1] > v[:, 1].max() - 0.001].mean(0)
            if r["held"] in ("hammer", "axe", "scythe"):
                point = v[v[:, 2] > v[:, 2].max() - 0.001].mean(0)
            head = take["origin"] + take["rotation"] @ point
            intervals = np.linalg.norm(np.diff(head, axis=0), axis=1) * 120
            events = {
                str(e): [
                    np.mean(intervals[4 * (e - 4) : 4 * (e - 3)]),
                    np.mean(intervals[4 * (e - 1) : 4 * e]),
                    np.mean(intervals[4 * e : 4 * (e + 1)])
                    if e < r["frames"]
                    else None,
                ]
                for e in r["events"]
            }
            results[key] = dict(arms=high, tip_speed_before4_arrival_after1_mps=events)
        runs[k] = results
    h.write(OUT / "comparison.json", runs)
    print(
        "Verified",
        len(runs),
        "clips",
        sum(4 * r["frames"] + 1 for r in rows.values()),
        "keys",
        flush=True,
    )


def skin(rows):
    d, a = source.d, source.a
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    label = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    region = np.array([classify(s) for s in names])[j[np.arange(len(j)), w.argmax(1)]]
    body = faces[
        (
            np.isin(region, ["LeftLeg", "RightLeg", "Trunk", "Head"])
            | np.char.endswith(label, "Arm")
        )[faces].any(1)
    ]
    trunk = faces[(region[faces] == "Trunk").any(1)]
    arms = {}
    for s, sign in [("Left", 1), ("Right", -1)]:
        far = (label == s + "UpperArm") & (
            (x[:, 0] - h.b[s + "UpperArm"][0, 3]) * sign > 0.063
        )
        arms[s] = faces[far[faces].all(1)]
    blocks, checks = regions(names, faces, j, w, x)
    deform = linear(names, x, j, w)
    tests = {
        "chr_adv_sword_2h_walk": [0, 6, 12, 18, 24, 30, 36],
        "chr_adv_sword_2h_run": [0, 3, 6, 9, 12, 15, 18, 21],
        "chr_adv_axe_hammer_2h_run": [0, 3, 6, 9, 12, 15, 18, 21],
        "chr_adv_spear_2h_run": [0, 3, 6, 9, 12, 15, 18, 21],
        "chr_atk_sword_2h_dash": [
            0,
            12,
            15,
            17,
            19,
            21,
            23,
            25,
            29,
            31,
            32,
            33,
            35,
            38,
        ],
        "chr_atk_dash": [0, 12, 15, 17, 19, 21, 23, 25, 29, 31, 32, 33, 35, 38, 42, 50],
        "chr_atk_banner_2h_dash": [
            0,
            12,
            15,
            17,
            19,
            21,
            23,
            25,
            29,
            31,
            32,
            33,
            35,
            38,
        ],
        "chr_atk_axe_hammer_2h_front": [
            0,
            10,
            19,
            23,
            27,
            30,
            33,
            35,
            36,
            38,
            40,
            43,
            47,
            50,
            55,
        ],
        "chr_atk_axe_2h_sweep": [
            0,
            10,
            19,
            23,
            27,
            30,
            33,
            35,
            36,
            38,
            40,
            43,
            47,
            50,
            55,
        ],
        "chr_atk_sword_2h_front": [
            0,
            12,
            19,
            23,
            27,
            30,
            33,
            35,
            36,
            38,
            40,
            43,
            47,
            50,
            55,
        ],
        "chr_atk_axe_hammer_2h_jump": [25, 33, 36, 39, 41, 43, 45, 47, 50, 54, 56, 59],
        "chr_atk_axe_hammer_2h_roll": [
            20,
            33,
            36,
            39,
            41,
            43,
            45,
            46,
            48,
            50,
            54,
            56,
            59,
        ],
        "chr_atk_banner_2h_roll": [
            0,
            11,
            13,
            16,
            20,
            23,
            26,
            29,
            34,
            43,
            46,
            48,
            50,
            54,
            56,
            59,
        ],
        "chr_atk_sword_2h_whirlwind": [
            0,
            8,
            16,
            27,
            39,
            48,
            51,
            54,
            56,
            61,
            81,
            108,
            124,
            128,
            131,
            150,
        ],
        "chr_atk_axe_hammer_2h_whirlwind": [
            0,
            8,
            16,
            27,
            39,
            48,
            51,
            54,
            56,
            61,
            81,
            108,
            124,
            128,
            131,
            150,
        ],
        "chr_def_axe_hammer_2h_guard": [0, 8, 12, 18, 24, 32, 38, 45],
        "chr_def_sword_2h_block": [0, 10, 12, 13, 14, 16, 22, 30],
        "chr_hit_sword_2h_front": [0, 8, 10, 12, 14, 18, 25, 35],
    }
    out = {}
    for k, picks in tests.items():
        r = rows[k]
        part = h.kit[r["camera"]]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        tri = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        result = {}
        for name, series in [("806", h.readclip(k)), ("807", keys(k))]:
            q = {j: arr[np.array(picks) * 4] for j, arr in series.items()}
            _, delta = skin_fk(d, a, q)
            mats = (
                np.stack([delta[n][:, :3] for n in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(picks), -1, 3)
            )
            problems = {}
            for i, mat in enumerate(mats):
                pts = deform @ mat
                issue = {key: int(n) for key, n in hits(pts, blocks, checks).items()}
                for s in SIDES:
                    n = test(pts[arms[s]], pts[trunk])
                    if n:
                        issue[s + " upper"] = int(n)
                local = (pts - q["origin"][i]) @ q["rotation"][i]
                candidates = body
                for axis in (0, 2, 1):
                    pos = local[:, axis][candidates]
                    candidates = candidates[
                        (pos.min(1) <= v[:, axis].max())
                        & (pos.max(1) >= v[:, axis].min())
                    ]
                if len(candidates):
                    n = test(local[candidates], tri)
                    if n:
                        issue["tool"] = int(n)
                if issue:
                    problems[picks[i]] = issue
            result[name] = problems
        out[k] = dict(picks=picks, issues=result)
        print(k, result, flush=True)
        h.write(OUT / "skin.json", out)


if __name__ == "__main__":
    h.load()
    rows = {r["clip"]: r for r in json.loads((OUT / "trial.json").read_bytes())}
    audit(rows)
    skin(rows)
