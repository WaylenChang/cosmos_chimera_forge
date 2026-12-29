"""Inspect authored 803 dual motions on the actual 802 skin and paired tool meshes."""

from motion803_dual import (
    OUT,
    STAGE,
    BASE,
    JUMP,
    FULL,
    SEGMENTS,
    SPIN,
    HANDS,
    SHORT,
    read,
    write,
    m,
    np,
    parts,
    fk,
    rig,
    matrix,
)
from motion732_skin import regions, hits
from motion434_screen import skin_mesh
from motion742_check import linear
from motion445_skin import test, classify


def mounted_pairs(src, variant, vertices):
    def match(keys):
        heads = set(keys)
        if src == JUMP and heads == {"dagger"}:
            return variant == "dagger"
        if heads <= SHORT:
            return variant == "short"
        if src == JUMP and heads <= SHORT | {"hammer"}:
            return variant == "medium"
        return variant == ""

    combos = [(left, r) for left in vertices for r in vertices if match((left, r))]
    if src.startswith(("chr_def_", "chr_hit_")):
        combos = [(left, r) for left in vertices for r in vertices]
    return combos


def samples(src, row, count):
    picks = set(range(0, count, 40))
    picks.update(i for e in row["events"] for i in range(e * 4 - 8, e * 4 + 17, 4))
    if src == JUMP:
        picks.update(range(160, 213, 2))
    return picks


def check():
    _, doc, a = m.read(STAGE / m.MODEL)
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array([classify(n) for n in names])[j[np.arange(len(j)), w.argmax(1)]]
    legs = faces[np.isin(labels[faces], ["LeftLeg", "RightLeg"]).any(1)]
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    vertices = {
        k: parts.joint(g["left"])[0] for k, g in read(OUT / "parts.json").items()
    }
    result = {}
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        src = row.get("baseClip", k)
        variant = row.get("variant", "")
        if src.startswith(FULL + "_"):
            continue
        path = OUT / row["file"]
        assert row["source"] == m.digest(path)

        q = dict(np.load(path))
        nodes, D = fk(doc, a, q)
        if src == JUMP:
            old = dict(np.load(BASE / "poses" / (JUMP + ".npz")))
            assert all(
                np.array_equal(old[n], q[n])
                for n in old
                if n in ("hip", "Hips", "Root") or n.endswith(("Leg", "Foot", "Toes"))
            )
        if row.get("adventure"):
            assert all(
                np.allclose(abs(v[0] @ v[-1]), 1)
                for n, v in q.items()
                if n[0].isupper()
            )
        if src == FULL:
            mtx = matrix(q["Hips"])[84:149]
            axis = mtx @ mtx[0].T
            arc = np.unwrap(np.arctan2(axis[:, 2, 1], axis[:, 1, 1]))
            assert np.allclose(np.degrees(arc), np.arange(65) * 360 / 64, atol=0.0001)

        info = result[k] = dict(
            source=row["source"], skin={}, pairs={}, props={}, events=[]
        )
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
            for e, s in zip(row["events"], row["sides"]):
                if s != side:
                    continue
                i = e * 4
                speed = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 120
                info["events"].append(
                    [s, e, float(speed[i - 1]), float(speed[i : i + 4].mean())]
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
    verify()


def verify():
    """Validate clip reuse, the pitch wheel joins and the chosen tool pair screens."""
    vertices = read(OUT / "parts.json")
    rows = read(OUT / "trial.json")
    assert len({row["clip"] for row in rows}) == len(rows) == 37
    result = read(OUT / "review.json")
    receipt = dict(
        clips=len(rows), skin_samples=0, pair_samples=0, segments=0, locomotion={}
    )
    for row in rows:
        path = OUT / row["file"]
        k = row["clip"]
        src = row.get("baseClip", k)
        variant = row.get("variant", "")
        assert m.digest(path) == row["source"]
        q = dict(np.load(path))
        assert len(q["time"]) == row["frames"] * 4 + 1
        if src in SEGMENTS:
            suffix = "_" + variant if variant else ""
            full = dict(np.load(OUT / (FULL + suffix + ".npz")))
            a, b = SEGMENTS[src]
            for name, value in q.items():
                if name.endswith("mount"):
                    expected = full[name]
                else:
                    expected = full[name][4 * a : 4 * b + 1]
                    if name == "time":
                        expected = expected - a / 30
                assert np.allclose(value, expected), (k, name)
            receipt["segments"] += 1
            continue
        info = result[k]
        assert info["source"] == row["source"]
        assert not any(info[g] for g in ("skin", "pairs", "props")), k
        if src == FULL:
            assert min(info[s + "_outward_min"] for _, s in HANDS) > 0.95
        if src == SPIN:
            # The local hips contain some torso yaw as well as the root turn.
            R = matrix(q["Hips"])
            yaw = np.degrees(np.unwrap(np.arctan2(R[:, 0, 2], R[:, 2, 2])))
            receipt[k + "_mid_turn_deg"] = round(float(yaw[162] - yaw[152]), 2)
            assert 85 < receipt[k + "_mid_turn_deg"] < 95
        if row.get("adventure"):
            from motion803_dual_gait import gait

            c = gait(row["mode"], variant == "short")
            support = (c["1"][:, 1] <= 0.145001).astype(int) + (
                c["-1"][:, 1] <= 0.145001
            ).astype(int)
            assert set(support) == ({1, 2} if row["mode"] == "walk" else {0, 1})
            assert c["lean"].min() > 0
            receipt["locomotion"][k] = dict(
                speed_mps=c["speed"],
                lean_deg=[round(float(op(c["lean"])), 2) for op in (min, max)],
                flight_samples=int(sum(support == 0)),
                double_support_samples=int(sum(support == 2)),
            )
        pairs = len(mounted_pairs(src, variant, vertices))
        picks = samples(src, row, len(q["time"]))
        receipt["skin_samples"] += len(picks)
        receipt["pair_samples"] += pairs * len(q["time"])
    assert receipt["segments"] == 6 and len(result) == 31
    print(receipt)
    write(OUT / "verified.json", receipt)


if __name__ == "__main__":
    check()
