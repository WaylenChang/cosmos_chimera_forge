"""Targeted skinned checks for right roll and representative guards."""

import sys
from motion817_guards_check import (
    Study,
    STAGE,
    apply,
    np,
    HANDS,
    triangle,
    both,
    OUT,
    write,
)
from motion812_blades_check import fk, skin_mesh, linear, regions, hits, crossing


def audit(target=None):
    s = Study(STAGE)
    if not target:
        apply(s)
    other = Study(STAGE.with_name("motion" + target)) if target else s
    names, x, _, _, faces, j, w = skin_mesh(s.d, s.a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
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
    blades = [
        triangle(s.kit(548)["parts"]["sword"]),
        triangle(s.kit(530)["parts"]["shield"]),
    ]
    results = {}
    for k, ticks in [
        (
            "chr_atk_sword_shield_guard_roll_right",
            list(range(16, 23)) + list(np.arange(92, 137) / 4) + list(range(35, 40)),
        ),
        (
            "chr_adv_sword_shield_guard_roll_right",
            [17.75, 22, 23, 24, 24.5, 25, 25.5, 26, 26.5, 27, 27.5, 28, 30, 32.75, 35],
        ),
        ("chr_def_sword_1h_parry", [5, 9, 14, 17, 22, 29]),
        ("chr_def_banner_2h_parry", [6, 10, 12, 16, 22]),
        ("chr_def_sword_2h_guard", [6, 12, 24, 38]),
        ("chr_def_sniper_2h_line_parry", [6, 12, 13, 18, 26]),
        ("chr_def_dagger_wand_1h_block", [8, 14, 21]),
    ]:
        report = results[k] = dict(ticks=ticks)
        for label, src in (("before", s), ("after", other)):
            pose = src.edits[k] if not target and label == "after" else src.read(k)
            sample = {
                key: v[(4 * np.array(ticks)).astype(int)] for key, v in pose.items()
            }
            _, T = fk(src.d, src.a, sample)
            checks = report[label] = {}
            for i, tick in enumerate(ticks):
                pts = skin @ np.stack([T[n][i, :3].T for n in names]).reshape(-1, 3)
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                if "sword_shield" in k or "sword_1h" in k:
                    for idx, ((side, p), (M, P)) in enumerate(
                        zip(HANDS, both(src, k, sample))
                    ):
                        if p and "shield" not in k:
                            continue
                        c = crossing((pts - P[i]) @ M[i], keep[side], blades[idx])
                        if c:
                            counts[side + "_gear"] = int(c)
                if counts:
                    checks[str(tick)] = counts
        print(k, report, flush=True)
        OUT.mkdir(parents=True, exist_ok=True)
        write(OUT / ("skin-" + (target or "proposal") + ".json"), results)


if __name__ == "__main__":
    audit(*sys.argv[1:])
