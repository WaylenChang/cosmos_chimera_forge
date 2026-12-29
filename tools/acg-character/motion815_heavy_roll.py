"""Level the held shaft through the rolling shoulder without changing root motion."""

from functools import lru_cache

from motion815_heavy import (
    STAGE,
    read,
    digest,
    OUT,
    h,
    np,
    ease,
    mv,
    grips,
    tool,
    pose,
    rot,
    tr,
    saved,
)
from motion797_floor import hull
from motion809_heavy import fit
from scipy.spatial.transform import Rotation as R


@lru_cache(None)
def geometry():
    pins = read(STAGE / "814.json")["inputs"]
    assert digest(STAGE / "studio.js") == pins["studio.js"]
    js = (STAGE / "studio.js").read_text("utf8")
    rows = [r for r in read(OUT / "trial.json") if r["mode"] == "rise"]
    parts = {cam: h.group(js, cam)[2]["parts"] for cam in {r["camera"] for r in rows}}
    return {r["stem"]: hull(parts[r["camera"]][r["held"]]) for r in rows}


def correct(q, stem, b):
    """Update the arms and the rigid tool together. Each key uses the same clock."""
    h.b = b
    v = geometry()[stem]
    t = np.arange(len(q["time"])) / 4
    o = q["origin"]
    M = q["rotation"]
    floor = h.elevation(q, v)
    mask = floor < 0.002
    if not mask.any():
        return q
    source = q.copy()
    q.update({k: z.copy() for k, z in q.items()})
    right = q["hip"][-1, 0] < q["hip"][0, 0]
    if right and stem in ("spear_2h", "banner_2h", "scythe", "staff_2h"):
        active = ease(t, 8, 13) * (1 - ease(t, 33, 38))
        pivot = o + M @ (sum(p[0] for p in saved(stem).values()) / 2)
        axis = M[:, :, 1]
        horizontal = np.c_[-axis[:, 2], 0 * t, axis[:, 0]]
        horizontal /= np.linalg.norm(horizontal, axis=1)[:, None]
        # Axial roll keeps the broad face clear while the grip rotates with it.
        # The scythe has an asymmetric head and needs no extra axial turn.
        angle = (
            -np.arcsin(np.clip(axis[:, 1], -1, 1))
            * active
            * (0.71 if stem == "scythe" else 0.62)
        )
        turn = R.from_rotvec(angle[:, None] * horizontal).as_matrix()
        if stem != "scythe":
            turn = turn @ M @ rot("y", 30 * active) @ tr(M)
        new = turn @ M
        center = pivot + mv(turn, o - pivot)
        down = center[:, 1] + (new[:, 1] @ v.T).min(1)
        center[:, 1] += np.maximum(0, 0.008 - down)
        fit(q, new, center, cap=0.37)
        mask |= active > 0
    for _ in range(12):
        depth = h.elevation(q, v)
        if depth.min() >= 0.00015:
            break
        ids = depth < 0.00015
        mask |= ids
        sample = {k: z[ids] for k, z in q.items()}
        target = sample["origin"].copy()
        target[:, 1] += 0.002 - depth[ids]
        fit(sample, sample["rotation"], target, cap=0.371)
        for k, z in sample.items():
            q[k][ids] = z
    for k, z in q.items():
        z[~mask] = source[k][~mask]
    assert h.elevation(q, v).min() > 0, (stem, h.elevation(q, v).min())
    return q


def test(tag="815c"):
    from motion815_verify import groups, catalog, profile, m
    from motion812_heavy_revision import worst
    from motion814_heavy import check

    stage = STAGE.with_name("motion" + tag)
    js = (stage / "studio.js").read_text("utf8")
    menu = catalog(js, "combat794")[2]
    _, d, a = m.read(stage / m.MODEL)
    clips = {c["name"]: c for c in d["animations"]}
    h.b = b = profile(d, a)
    seen = {}
    for stem, v in geometry().items():
        for side in ("left", "right"):
            pairs = []
            for key in (
                "chr_adv_" + stem + ("_roll" if side == "left" else "_roll_right"),
                "chr_atk_" + stem + "_roll_" + side,
            ):
                cam = menu[key]["camera"]
                if cam not in seen:
                    seen[cam] = groups(js, cam)
                q = pose(d, a, clips[key])
                tool(q, seen[cam]["tracks"][key])
                initial = h.elevation(q, v).min()
                old = grips(q)
                if tag == "815c":
                    correct(q, stem, b)
                else:
                    assert initial > 0, (key, initial)
                err = max(
                    np.abs(z - o).max()
                    for s, pair in grips(q).items()
                    for z, o in zip(pair, old[s])
                )
                assert err < 1e-5, (key, err)
                pairs.append(q)
                peak = max(
                    g["wrist_deg"]
                    for g in check(q, dict(clip=key), v, saved(stem))["grips"].values()
                )
                print(
                    key,
                    round(initial, 4),
                    round(h.elevation(q, v).min(), 6),
                    np.round(worst(q)[1:], 1),
                    round(peak, 1),
                    flush=True,
                )
            assert max(abs(pairs[0][k][:85] - pairs[1][k][:85]).max() for k in q) < 1e-6


if __name__ == "__main__":
    import sys

    test(*sys.argv[1:])
