"""Paired sampling of the actual near-side arms, legs, torso and active gear."""

from motion816_stage import Study, HOME, STAGE, TAG, catalog, write, np
from motion812_blades_check import (
    fk,
    skin_mesh,
    linear,
    regions,
    hits,
    triangle,
    crossing,
    test,
)
from motion810_blades import HANDS
import sys


def audit(source=False):
    base, s = Study(), Study() if source else Study(STAGE)
    if source:
        from motion816_blades import apply

        apply(s)
    dual = catalog(s.js, "paired794")[2]
    names, x, _, _, faces, joints, weights = skin_mesh(s.d, s.a)
    blocks, tests = regions(names, faces, joints, weights, x)
    skin = linear(names, x, joints, weights)
    bones = np.array(names)[joints[np.arange(len(joints)), weights.argmax(1)]]
    keep = {}
    for side, p in HANDS:
        own = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    word in n
                    for word in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~own[faces].any(1)]
    rec = {}
    for name, ticks in [
        ("unarmed_fist_dash", [6, 6.5, 7, 8, 9, 10, 11, 12, 13, 14, 16]),
        ("dual_jump", [38, 42, 43, 43.5, 44, 45, 46, 48, 53]),
        ("dual_roll_left", [32.75, 35, 42, 50, 52, 54, 64]),
        ("dual_roll_right", [32.75, 35, 42, 50, 52, 54, 64]),
        ("sword_shield_guard_jump_left", [36, 42, 43, 44, 46, 51]),
        ("sword_shield_guard_roll_right", [32.75, 35, 42, 50, 52, 54, 64]),
        ("dual_sweep_r", [8, 11, 14, 16, 18, 24]),
        ("unarmed_sweep_l", [8, 11, 13, 15, 21]),
        ("sword_1h_sneak_rise", [6, 9, 12, 18, 22]),
    ]:
        if TAG != "816" and name == "dual_roll_left":
            ticks = sorted(set(ticks) | set(np.arange(124, 184) / 4))
        k = "chr_atk_" + name
        indices = (4 * np.array(ticks)).astype(int)
        rec[k] = {}
        row = s.menu[k]
        gear = {}
        if row["family"] != "unarmed":
            track = s.track(k)
            if row["family"] == "dual":
                gear = {
                    side: triangle(dual["sword"][side.lower()]) for side, p in HANDS
                }
            else:
                gear["Right"] = triangle(s.kit(548)["parts"]["sword"])
                if row["stem"] == "sword_shield_guard":
                    gear["Left"] = triangle(s.kit(530)["parts"]["shield"])
        for label, src in (("before", base), ("after", s)):
            pose = s.edits[k] if label == "after" and source else src.read(k)
            sample = {bone: v[indices] for bone, v in pose.items()}
            joints, T = fk(src.d, src.a, sample)
            report = rec[k][label] = {}
            for j, t in enumerate(ticks):
                pts = skin @ np.stack([T[n][j, :3].T for n in names]).reshape(-1, 3)
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                pair = []
                for side, p in HANDS:
                    if side not in gear:
                        continue
                    transform = (
                        joints[side + "Hand"][j]
                        @ np.array(track[p + "mount"]).reshape(4, 4).T
                    )
                    A, P = transform[:3, :3], transform[:3, 3]
                    c = crossing((pts - P) @ A, keep[side], gear[side])
                    if c:
                        counts[side + "_gear"] = int(c)
                    pair.append(gear[side] @ A.T + P)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["weapons"] = int(c)
                report[str(t)] = counts
        print(
            k,
            {
                r: {i: flags for i, flags in table.items() if flags}
                for r, table in rec[k].items()
            },
            flush=True,
        )
        write(
            HOME / "blades" / (("source-skin-" if source else "skin-") + TAG + ".json"),
            rec,
        )


if __name__ == "__main__":
    audit("--source" in sys.argv)
