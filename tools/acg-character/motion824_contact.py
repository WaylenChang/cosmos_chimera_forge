"""Paired arm-to-body screen at photographed poses and the deepest wrist loads."""

from motion824_stage import c, base, STAGE, OUT, TAG, write
from motion812_blades_check import fk, skin_mesh, linear, regions, hits
from motion810_grips import pose
import numpy as np
import gc

FOCUS = {
    "chr_atk_sword_2h_jump_left": [42, 51, 53],
    "chr_atk_axe_hammer_2h_sweep_r": [23, 29, 35],
    "chr_adv_axe_hammer_2h_idle": [48],
    "chr_atk_spear_2h_rise": [37, 38, 51],
    "chr_atk_axe_1h_sneak_rise": [12, 13],
    "chr_atk_sling_whirl_sweep_l": [39],
    "chr_atk_bow_line_sweep_l": [12],
    "chr_adv_sword_2h_walk": [25],
    "chr_atk_axe_hammer_2h_roll_backward": [45, 48, 52, 56, 60],
    "chr_atk_scythe_roll_right": [42, 45, 48, 52],
}


def sample(path):
    s = c.Study(path)
    names, x, _, _, faces, j, w = skin_mesh(s.d, s.a)
    blocks, checks = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    result = {}
    for k, ticks in FOCUS.items():
        q = pose(s.d, s.a, s.clips[k])
        ids = np.array(ticks) * round(1 / q["time"][1] / 30)
        _, delta = fk(s.d, s.a, {n: a[ids] for n, a in q.items()})
        for i, t in enumerate(ticks):
            pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
            result[f"{k}@{t}"] = {
                key: int(v) for key, v in hits(pts, blocks, checks).items()
            }
    return result


if __name__ == "__main__":
    assert TAG == "824g"
    a = sample(base.STAGE)
    gc.collect()
    b = sample(STAGE)
    assert a.keys() == b.keys()
    for k in a:
        if a[k] or b[k]:
            print(k, a[k], b[k])
    print(len(a), sum(map(bool, a.values())), sum(map(bool, b.values())))
    write(OUT / "skin.json", dict(before=a, after=b))
