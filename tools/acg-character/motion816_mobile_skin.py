"""Paired local body screen for kept roll changes. Excludes garment and grip contact."""

from motion816_mobile_check import Study, apply, lowest, write, OUT, src, np, geometry
from motion815_mobile_check import (
    fk,
    skin_mesh,
    linear,
    regions,
    hits,
    triangle,
    crossing,
)
import sys


def audit(version=None):
    old = Study()
    s = Study(src.STAGE.with_name("motion" + version)) if version else Study()
    if not version:
        apply(s)
    names, x, _, _, faces, joints, weights = skin_mesh(s.d, s.a)
    blocks, tests = regions(names, faces, joints, weights, x)
    skin = linear(names, x, joints, weights)
    bones = np.array(names)[joints[np.arange(len(joints)), weights.argmax(1)]]
    hands = np.isin(
        bones,
        [
            n
            for n in names
            if any(
                tag in n
                for tag in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
            )
        ],
    )
    keep = faces[~hands[faces].any(1)]
    rec = {}
    for stem in [
        "sniper_2h_line",
        "ranged_arc_r",
        "blowgun_shot",
        "bow_arc",
        "marksman_2h_line",
        "harpoon_reel",
        "revolver_1h_line",
    ]:
        for suffix in ("roll", "roll_backward"):
            k = "chr_atk_" + stem + "_" + suffix
            a = old.read(k)
            b = s.read(k) if version else s.edits[k]
            i = int(lowest(old, k, a)[:168].argmin())
            ids = np.array([i - 4, i, i + 4])
            rec[k] = []
            for source, q in [(old, a), (s, b)]:
                samples = {name: v[ids] for name, v in q.items()}
                _, T = fk(source.d, source.a, samples)
                row = source.menu[k]
                g = source.kit(row["camera"])
                t = source.track(k)
                gear = list(geometry(source, k, q))
                flags = {}
                rec[k].append(flags)
                for j, tick in enumerate(ids):
                    pts = skin @ np.stack([T[n][j, :3].T for n in names]).reshape(-1, 3)
                    counts = {
                        key: int(v) for key, v in hits(pts, blocks, tests).items()
                    }
                    if row["camera"] != 446:
                        tri = triangle(g["parts"][t.get("profile", t["held"])])
                        for side, (A, p, _) in enumerate(gear):
                            n = crossing((pts - p[tick]) @ A[tick], keep, tri)
                            if n:
                                counts["weapon" + str(side)] = int(n)
                    flags[str(tick / 4)] = counts
            print(k, rec[k], flush=True)
            OUT.mkdir(exist_ok=True, parents=True)
            write(OUT / ("skin-" + (version or "trial") + ".json"), rec)


if __name__ == "__main__":
    audit(*sys.argv[1:])
