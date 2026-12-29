"""Screen 807 dual motions, planted lunges and prop paths on the 806 body."""

from motion807_dual import (
    OUT,
    ORIGINAL,
    SEGMENTS,
    SPIN,
    FULL,
    HANDS,
    m,
    np,
    fk,
    rig,
    matrix,
    read,
    write,
    parts,
    load,
)
from motion803_dual_check import (
    mounted_pairs,
    samples,
    regions,
    hits,
    skin_mesh,
    linear,
    test,
    classify,
)


def compare_motion(row, q, nodes):
    name = row["clip"]
    src = row.get("baseClip", name)
    info = {}
    if row.get("adventure"):
        v = nodes["Neck"][:, :3, 3] - q["hip"]
        lean = np.degrees(np.arctan2(v[:, 2], v[:, 1]))
        assert min(lean) > 0
        assert all(
            np.allclose(abs(v[0] @ v[-1]), 1) for n, v in q.items() if n[0].isupper()
        )
        info.update(
            speed=row["speed"], neck_hip_degrees=[float(min(lean)), float(max(lean))]
        )
    if row.get("mode") in ("jump", "roll"):
        old = dict(np.load(ORIGINAL / row["file"]))
        assert all(
            np.array_equal(old[n], q[n])
            for n in old
            if n in ("hip", "Hips", "Root") or n.endswith(("Leg", "Foot", "Toes"))
        )
    if src == FULL:
        mtx = matrix(q["Hips"])[84:149]
        axis = mtx @ mtx[0].T
        arc = np.degrees(np.unwrap(np.arctan2(axis[:, 2, 1], axis[:, 1, 1])))
        step = np.diff(arc[::4])
        assert np.isclose(arc[-1], 360) and min(step) > 0 and np.ptp(step) > 5
        info.update(forward_deg=arc[-1], steps_deg=step.tolist())
    if src == SPIN:
        M = matrix(q["Hips"])
        yaw = np.degrees(np.unwrap(np.arctan2(M[:, 0, 2], M[:, 2, 2])))
        assert np.isclose(yaw[-1] - yaw[0], 360)
        info["steps_deg"] = np.diff(yaw[28 * 4 : 46 * 4 + 1 : 4]).tolist()
    if src.startswith(
        (
            "chr_atk_melee",
            "chr_atk_dash",
            "chr_atk_dual_cross",
            "chr_atk_dual_jump",
            "chr_atk_dual_roll",
        )
    ):
        p = np.array(row["events"]) * 4
        distance = abs(nodes["RightFoot"][p, 2, 3] - nodes["LeftFoot"][p, 2, 3])
        info["ankle_depth_m"] = distance.tolist()
        info["hip_height_m"] = q["hip"][p, 1].tolist()
        assert min(distance) > 0.54 and max(info["hip_height_m"]) < 0.67
    if src.startswith("chr_atk_dash"):
        for side in ("Left", "Right"):
            lead = side == row["sides"][0]
            start = 32 if lead else 22
            p = nodes[side + "Foot"][4 * start : 4 * 46 + 1, :3, 3]
            error = np.linalg.norm(p - p[0], axis=1).max()
            info[side + "_planted_error_m"] = float(error)
            assert error < 0.00001, (name, side, error)
    return info


def check():
    doc, a = load()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(labels[faces], ["LeftLeg", "RightLeg"]).any(1)]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    vertices = {
        k: parts.joint(g["left"])[0] for k, g in read(OUT / "parts.json").items()
    }
    result = {}
    rows = read(OUT / "trial.json")
    assert len({r["clip"] for r in rows}) == len(rows) == 37
    total = dict(clips=len(rows), segments=0, skin_samples=0, pair_samples=0)
    for row in rows:
        k = row["clip"]
        src = row.get("baseClip", k)
        variant = row.get("variant", "")
        path = OUT / row["file"]
        assert row["source"] == m.digest(path)
        q = dict(np.load(path))
        assert len(q["time"]) == 4 * row["frames"] + 1
        if src in SEGMENTS:
            i, j = SEGMENTS[src]
            full = dict(np.load(OUT / (FULL + k[len(src) :] + ".npz")))
            for n, v in q.items():
                expected = (
                    full[n] if n.endswith("mount") else full[n][4 * i : 4 * j + 1]
                )
                if n == "time":
                    expected = expected - i / 30
                assert np.allclose(expected, v)
            total["segments"] += 1
            continue
        nodes, D = fk(doc, a, q)
        info = result[k] = dict(
            source=row["source"], skin={}, pairs={}, props={}, events=[]
        )
        info.update(compare_motion(row, q, nodes))
        combos = mounted_pairs(src, variant, vertices)
        tools = {h for pair in combos for h in pair}
        heads = {}
        for p, side in HANDS:
            grip = nodes[side + "Hand"] @ q[p + "mount"]
            M, o = q[p + "rotation"], q[p + "origin"]
            assert np.allclose(grip[:, :3, :3], M) and np.allclose(grip[:, :3, 3], o)
            tip = o + 0.3797 * M[:, :, 1]
            if src == FULL:
                outward = (rig.unit((tip - q["hip"])[84:149]) * M[84:149, :, 1]).sum(1)
                info[side + "_outward_min"] = round(float(outward.min()), 5)
            if src in (FULL, SPIN):
                lo, hi = (84, 149) if src == FULL else (112, 181)
                r = np.linalg.norm(tip - q["hip"], axis=1)[lo:hi]
                info[side + "_radius_m"] = [float(min(r)), float(max(r))]
            speed = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 120
            for e, s in zip(row["events"], row["sides"]):
                if s == side:
                    i = e * 4
                    info["events"].append(
                        dict(
                            side=s,
                            frame=e,
                            tip_mps=[
                                float(speed[u : u + 4].mean())
                                for u in range(i - 16, i + 12, 4)
                            ],
                        )
                    )
            for h in tools:
                v = vertices[h] @ M.transpose(0, 2, 1) + o[:, None, :]
                assert v[:, :, 1].min() >= 0, (k, h)
                heads[p + h] = (v.min(1), v.max(1), v.reshape(len(v), -1, 3, 3))
        for left, r in combos:
            lo, hi, A = heads["left_" + left]
            mn, mx, B = heads[r]
            bad = [
                int(i)
                for i in np.flatnonzero(((hi >= mn) & (mx >= lo)).all(1))
                if test(A[i], B[i])
            ]
            if bad:
                info["pairs"][left + "/" + r] = bad
        picks = samples(src, row, len(q["time"]))
        if src in (FULL, SPIN):
            picks.update(range(84, 181, 4))
        if row.get("adventure"):
            picks.update(range(0, 4 * row["frames"] // 3 + 1, 4))
        total["skin_samples"] += len(picks)
        total["pair_samples"] += len(combos) * len(q["time"])
        for i in sorted(picks):
            pts = skin @ np.stack([D[n][i, :3] for n in names]).transpose(
                0, 2, 1
            ).reshape(-1, 3)
            faults = {k: int(v) for k, v in hits(pts, blocks, checks).items()}
            if faults:
                info["skin"][i] = faults
            for p, s in HANDS:
                local = (pts - q[p + "origin"][i]) @ q[p + "rotation"][i]
                bound = local[legs]
                lo, hi = bound.min(1), bound.max(1)
                for h in tools:
                    v = vertices[h]
                    cand = bound[((lo <= v.max(0)) & (hi >= v.min(0))).all(1)]
                    if len(cand) and test(cand, v.reshape(-1, 3, 3)):
                        info["props"].setdefault(i, []).append(p + h)
        print(
            k, len(picks), len(info["pairs"]), info["skin"], info["props"], flush=True
        )
    write(OUT / "review.json", result)
    assert all(
        not any(r[k] for k in ("skin", "pairs", "props")) for r in result.values()
    )
    assert (
        min(
            r[s + "_outward_min"]
            for k, r in result.items()
            if k.startswith(FULL)
            for _, s in HANDS
        )
        > 0.95
    )
    assert total["segments"] == 6
    print(total)
    write(OUT / "verified.json", total)


if __name__ == "__main__":
    check()
