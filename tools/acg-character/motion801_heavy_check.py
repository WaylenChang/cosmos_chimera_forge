"""Bounded 801 bare-skin screen and thrust continuity checks."""

import base64
import numpy as np
from motion801_heavy import m, CONTROL, OUT, read, write, group, SIDES
from motion434_screen import fk, skin_mesh
from motion445_skin import test, classify
from motion742_check import linear
from motion732_skin import regions, hits
from motion431_legs import profile


def verify():
    rows = read(OUT / "trial.json")
    src = {r["clip"]: r for r in rows}
    prefix = "chr_atk_spear_2h_whirlwind"
    q = [
        dict(np.load(OUT / src[prefix + s]["file"]))
        for s in ("", "_start", "_loop", "_finish")
    ]
    full, start, loop, end = q
    for k, z in full.items():
        if k == "time":
            continue
        a = np.concatenate([start[k][:-1], loop[k][:-1], loop[k][:-1], end[k]])
        assert np.allclose(a, z, atol=1e-6), k
        assert np.allclose(loop[k][0], loop[k][-1], atol=1e-6), k
    report = {}
    _, d, a = m.read(CONTROL / m.MODEL)
    b = profile(d, a)
    js = (CONTROL / "studio.js").read_text("utf8")
    names, x, _, _, f, j, w = skin_mesh(d, a)
    label = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    region = np.array([classify(s) for s in names])[j[np.arange(len(j)), w.argmax(1)]]
    trunk = f[(region[f] == "Trunk").any(1)]
    nondigit = f[
        (
            np.isin(region, ["LeftLeg", "RightLeg", "Trunk", "Head"])
            | np.char.endswith(label, "Arm")
        )[f].any(1)
    ]
    arm = {}
    for s, sign in [("Left", 1), ("Right", -1)]:
        k = s + "UpperArm"
        far = (label == k) & ((x[:, 0] - b[k][0, 3]) * sign > 0.063)
        arm[s] = f[far[f].all(1)]
    blocks, checks = regions(names, f, j, w, x)
    skin = linear(names, x, j, w)
    samples = {
        prefix: [0, 12, 14, 15, 16, 18, 28, 32, 76, 82, 98],
        "chr_adv_axe_hammer_2h_run": [0, 3, 6, 10, 13, 16, 19],
        "chr_adv_sword_2h_run": [0, 3, 6, 10, 13, 16, 19],
        "chr_adv_spear_2h_run": [0, 5, 10, 15, 20],
        "chr_atk_sword_2h_dash": [6, 22, 27, 31, 32, 35, 43, 58],
        "chr_atk_dash": [6, 22, 27, 31, 32, 35, 43, 58],
        "chr_atk_spear_2h_dash": [6, 22, 27, 31, 32, 35, 43, 58],
        "chr_atk_axe_hammer_2h_roll": [14, 22, 30, 34, 37, 40, 44, 46, 49, 54],
        "chr_atk_sword_2h_jump": [23, 31, 38, 42, 43, 46, 49, 56],
        "chr_atk_scythe_jump": [23, 31, 38, 42, 43, 46, 49, 56],
    }
    props = {}
    for k, picks in samples.items():
        r = src[k]
        tag = r["camera"]
        if tag not in props:
            props[tag] = group(js, tag)[2]
        obj = props[tag]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(obj["position"]), "<f4").reshape(-1, 3)
        tri = v[np.frombuffer(base64.b64decode(obj["index"]), "<u2").reshape(-1, 3)]
        q = dict(np.load(OUT / r["file"]))
        assert m.digest(OUT / r["file"]) == r["source"]
        _, D = fk(d, a, q)
        mats = (
            np.stack([D[b][np.array(picks) * 4, :3] for b in names], 1)
            .transpose(0, 1, 3, 2)
            .reshape(len(picks), -1, 3)
        )
        findings = {}
        for i, mat in zip(picks, mats):
            pts = skin @ mat
            row = {key: int(n) for key, n in hits(pts, blocks, checks).items()}
            for side in SIDES:
                n = test(pts[arm[side]], pts[trunk])
                if n:
                    row[side + " upper"] = int(n)
            local = (pts - q["origin"][4 * i]) @ q["rotation"][4 * i]
            candidates = nondigit
            for dim in (0, 2, 1):
                pos = local[:, dim][candidates]
                candidates = candidates[
                    (pos.min(1) <= v[:, dim].max()) & (pos.max(1) >= v[:, dim].min())
                ]
            if len(candidates):
                n = test(local[candidates], tri)
                if n:
                    row["tool"] = int(n)
            if row:
                findings[i] = row
        report[k] = dict(picks=picks, source=r["source"], issues=findings)
        print(k, findings, flush=True)
    write(OUT / "skin.json", report)


if __name__ == "__main__":
    verify()
