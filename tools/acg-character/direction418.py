"""Check functional axes in Amemori's +Z world frame at game event clocks."""

import csv
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation
from stage418 import ROOM


def directions(folder, correction=None):
    trace = json.loads((folder / "trace.json").read_bytes())
    assert len(trace["clips"]) == 159 and trace["summary"]["ticks"] == 5723
    if correction:
        trace["clips"].update(
            json.loads((correction / "trace.json").read_bytes())["clips"]
        )
    rows = []

    def add(name, step, kind, label, value, unit, limit):
        rows.append(
            [
                name,
                step,
                kind,
                label,
                round(value, 3),
                unit,
                limit,
                "檢查" if value < limit else "通過",
            ]
        )

    for name, clip in trace["clips"].items():
        if not clip.get("gear"):
            continue
        j = clip["ev"]
        for i, kind in enumerate(clip["gear"]):
            samples = np.asarray(clip["props"])[:, i]
            rot = Rotation.from_quat(samples[:, 4:8] * 1e-4)
            x, y, z = [rot.apply(axis) for axis in np.eye(3)]
            pos = samples[:, 1:4] / 1000
            if name.endswith(("_r", "_l")) and (name.endswith("_l") != (i == 1)):
                continue
            if kind == "Shield":
                add(name, j, kind, "盾面前向", z[j, 2], "cos", 0.8)
            if kind in ["HarpoonGun", "HeavyCrossbow", "Longbow"]:
                add(name, j, kind, "射擊前向", z[j, 2], "cos", 0.75)
                if name.endswith("_arc"):
                    add(name, j, kind, "曲射上仰", z[j, 1], "cos", 0.14)
            if kind == "Blowgun" and name.endswith("shot"):
                add(name, j, kind, "筒口前向", y[j, 2], "cos", 0.9)
            if "spear" in name and name.endswith(("front", "dash", "ranged")):
                add(name, j, kind, "槍尖前向", y[j, 2], "cos", 0.75)
            if kind in ("MagicStaff", "Wand") and "_idle" not in name:
                add(
                    name,
                    j,
                    kind,
                    "法器向上"
                    if name.endswith(("arc", "arc_r", "arc_l"))
                    else "法器前向",
                    y[j, 1 if "_arc" in name else 2],
                    "cos",
                    0.45,
                )
            if kind == "WarBanner":
                add(name, j, kind, "旗桿垂直", y[j, 1], "cos", 0.98)
                add(
                    name,
                    j,
                    kind,
                    "桿底距地容差",
                    10 - abs((pos[j] - 0.88 * y[j])[1] * 1000),
                    "mm",
                    0,
                )
            if kind in (
                "Sword",
                "Dagger",
                "Greatsword",
                "Axe",
                "GreataxeHammer",
                "Scythe",
                "Pickaxe",
                "ForgeHammer",
            ) and name.startswith(("chr_atk_", "chr_mine_", "chr_craft_")):
                if (
                    "guard_" in name
                    and "sweep" not in name
                    or "dash" in name
                    and kind in ("Sword", "Dagger")
                    or kind == "Dagger"
                    and name.endswith("front")
                ):
                    add(name, j, kind, "刺擊前向", y[j, 2], "cos", 0.8)
                    continue
                length = dict(
                    Sword=0.62,
                    Dagger=0.26,
                    Greatsword=0.98,
                    Axe=0.52,
                    GreataxeHammer=1.15,
                    Scythe=0.8,
                    Pickaxe=0.5,
                    ForgeHammer=0.32,
                )[kind]
                end = pos + length * y
                delta = end[j + 1] - end[max(j - 3, 0)]
                normal = z if kind in ("Pickaxe", "ForgeHammer") else x
                v = delta / max(np.linalg.norm(delta), 1.0e-6)
                add(
                    name, j, kind, "工作端沿揮擊方向", float(normal[j] @ v), "cos", 0.45
                )
                if "sweep" not in name and kind != "Scythe":
                    add(name, j, kind, "工作端下落速度", -delta[1] * 7.5, "m/s", 0.05)
            if kind == "Boomerang":
                v = pos[j + 1] - pos[j - 1]
                add(
                    name,
                    j,
                    kind,
                    "擲出或飛回速度",
                    v[2] * (-15 if "catch" in name else 15),
                    "m/s",
                    0.25,
                )
    print(
        "checks",
        len(rows),
        "clips",
        len({r[0] for r in rows}),
        "flags",
        [r for r in rows if r[-1] == "檢查"],
    )
    with ((ROOM if correction else folder) / "directions.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        csv.writer(f).writerows(
            [["動作", "步", "裝備", "檢查", "量測", "單位", "初篩下限", "初篩"], *rows]
        )
    return rows


if __name__ == "__main__":
    directions(ROOM / sys.argv[1], ROOM / sys.argv[2] if len(sys.argv) > 2 else None)
