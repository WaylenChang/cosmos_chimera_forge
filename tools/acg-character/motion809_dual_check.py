"""Check weapon reach, spacing and support on the actual 808B rig."""

from motion809_dual import (
    OUT,
    SOURCE,
    SPIN,
    FULL,
    SEGMENTS,
    HANDS,
    load,
    read,
    write,
    m,
    np,
    R,
    rig,
    fk,
)
from motion809_size import resize
from motion807_dual_check import mounted_pairs, parts, test


def tools():
    return {
        k: resize(613, "right", parts.joint(g["left"])[0])
        for k, g in read(SOURCE / "parts.json").items()
    }


def angle(a, b):
    return np.degrees(np.arccos((rig.unit(a) * rig.unit(b)).sum(-1).clip(-1, 1)))


def geometry(r, q, doc, a, vertices):
    src = r.get("baseClip", r["clip"])
    nodes, d = fk(doc, a, q)
    combos = mounted_pairs(src, r.get("variant", ""), vertices)
    if src in ("chr_adv_dual_jump", "chr_adv_dual_roll"):
        combos = [(left, right) for left in vertices for right in vertices]
    selected = sorted({k for pair in combos for k in pair})
    report = dict(events=[], floor={}, pairs={})
    if src == FULL:
        spin = d["Hips"][84:149, :3, :3] @ d["Hips"][84, :3, :3].T
        phase = np.degrees(np.unwrap(np.arctan2(spin[:, 2, 1], spin[:, 1, 1])))
        torso = (nodes["Neck"][:, :3, 3] - q["hip"])[84:149]
        report["wheel"] = dict(
            axis_alignment=float(rig.unit(torso)[:, 0].min()),
            turn_deg=float(phase[-1]),
            step_deg=np.diff(phase[::4]).round(3).tolist(),
            advance_m=float(q["hip"][148, 2] - q["hip"][84, 2]),
            gravity_mps2=np.percentile(
                np.diff(q["hip"][84:149, 1], n=2) * 14400, [0, 100]
            )
            .round(4)
            .tolist(),
        )
        assert np.all(np.diff(phase) > 0) and abs(phase[-1] - 360) < 1e-4
        assert (
            report["wheel"]["axis_alignment"] > 0.999
            and report["wheel"]["advance_m"] > 0
        )
    if src.startswith(("chr_atk_dash_", "chr_atk_melee_")):
        e = r["events"][0] * 4
        lead = nodes[r["sides"][0] + "Foot"][:, :3, 3]
        report["lead_foot_advance_m"] = float(lead[e, 2] - lead[e - 40, 2])
        assert report["lead_foot_advance_m"] > 0.3
    heads = {}
    for p, side in HANDS:
        origin = q[p + "origin"]
        M = q[p + "rotation"]
        g = nodes[side + "Hand"] @ q[p + "mount"]
        assert (
            np.max(abs(g[:, :3, 3] - origin)) < 1e-8
            and np.max(abs(g[:, :3, :3] - M)) < 1e-8
        )
        shoulder, elbow, wrist = [
            nodes[side + k][:, :3, 3] for k in ("UpperArm", "LowerArm", "Hand")
        ]
        bend = angle(elbow - shoulder, wrist - elbow)
        tilt = angle(wrist - elbow, M[:, :, 1])
        length = max(float(vertices[k][:, 1].max()) for k in selected)
        tip = origin + length * M[:, :, 1]
        speed = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 120
        if src == FULL:
            radial = (tip - q["hip"])[:, 1:]
            align = angle(radial, M[:, 1:, 1])
            report[side + "_wheel"] = dict(
                radial_error_deg=float(align[84:149].max()),
                elbow_deg=float(bend[84:149].max()),
                tilt_deg=float(tilt[84:149].max()),
            )
        for e, s in zip(r["events"], r["sides"], strict=True):
            if s != side:
                continue
            i = e * 4
            report["events"].append(
                dict(
                    side=side,
                    frame=e,
                    bend=round(float(bend[i]), 2),
                    tilt=round(float(tilt[i]), 2),
                    forward=(M[i, :, 1]).round(3).tolist(),
                    tip=(tip[i] - q["hip"][i]).round(3).tolist(),
                    grip_chest=(origin[i] - nodes["Chest"][i, :3, 3]).round(3).tolist(),
                    speed=speed.reshape(-1, 4).mean(1)[e - 4 : e + 3].round(2).tolist(),
                    ankles=round(
                        float(
                            abs(
                                nodes["RightFoot"][i, 2, 3] - nodes["LeftFoot"][i, 2, 3]
                            )
                        ),
                        3,
                    ),
                    height=round(float(q["hip"][i, 1]), 3),
                )
            )
        for h in selected:
            v = vertices[h] @ M.transpose(0, 2, 1) + origin[:, None, :]
            low = v[:, :, 1].min(1)
            report["floor"][side + h] = [
                round(float(low.min()), 4),
                float(low.argmin() / 4),
            ]
            heads[side, h] = (v.min(1), v.max(1), v.reshape(len(v), -1, 3, 3))
    for left, right in combos:
        lo, hi, A = heads["Left", left]
        mn, mx, B = heads["Right", right]
        for i in np.flatnonzero(((hi >= mn) & (mx >= lo)).all(1)):
            if test(A[i], B[i]):
                report["pairs"].setdefault(left + "/" + right, []).append(float(i / 4))
    gap = {
        key: np.degrees(
            (R.from_quat(val[:-1]).inv() * R.from_quat(val[1:])).magnitude()
        )
        for key, val in q.items()
        if key[0].isupper()
    }
    name = max(gap, key=lambda k: gap[k].max())
    report["peak"] = [
        name,
        round(float(gap[name].max()), 1),
        float(gap[name].argmax() / 4),
    ]
    report["pair_count"] = len(combos) * len(q["time"])
    return report


def check():
    doc, a = load()
    v = tools()
    result = {}
    for r in read(OUT / "trial.json"):
        src = r.get("baseClip", r["clip"])
        k = r["clip"]
        if k == "chr_adv_dual_roll":
            continue
        if src in SEGMENTS:
            lo, hi = SEGMENTS[src]
            full = dict(np.load(OUT / (FULL + k[len(src) :] + ".npz")))
            part = dict(np.load(OUT / r["file"]))
            for key, value in full.items():
                expected = (
                    value
                    if key.endswith("mount")
                    else value[lo * 4 : hi * 4 + 1].copy()
                )
                if key == "time":
                    expected -= lo / 30
                assert np.allclose(expected, part[key])
            continue
        path = OUT / r["file"]
        assert r["source"] == m.digest(path)
        q = dict(np.load(path))
        rep = geometry(r, q, doc, a, v)
        result[k] = rep
        print(k, min(rep["floor"].values()), len(rep["pairs"]), rep["peak"], flush=True)
    write(OUT / "geometry.json", result)
    assert len(result) == 27 and all(
        not rep["pairs"] and min(rep["floor"].values())[0] > 0
        for rep in result.values()
    )
    for k, rep in result.items():
        if not k.startswith("chr_atk_"):
            continue
        for e in rep["events"]:
            assert e["tilt"] <= 6.1 and e["bend"] <= 4.1 and e["forward"][2] > 0.97
            assert e["speed"][3] == max(e["speed"])
            if k.startswith(("chr_atk_melee_", "chr_atk_dash_", SPIN)):
                assert e["ankles"] > 0.65 and e["height"] <= 0.605


if __name__ == "__main__":
    check()
