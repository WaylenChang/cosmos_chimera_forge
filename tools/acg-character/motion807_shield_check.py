"""Compare 806 GLB skin and held equipment with authored 807 shield tracks."""

import json
from unittest.mock import patch

from motion807_shield import SRC, OUT, load, fk, np, read, write, digest, group
import motion803_shield_check as legacy
from motion434_screen import skin_mesh
from motion742_check import linear
from motion445_skin import test
from motion732_skin import regions, hits
from scipy.spatial.transform import Rotation, Slerp


def baseline(d, a, clip, phase):
    q = {"time": phase}
    for channel in clip["channels"]:
        target = channel["target"]
        name = d["nodes"][target["node"]]["name"]
        sam = clip["samplers"][channel["sampler"]]
        assert sam["interpolation"] == "LINEAR"
        u = a(sam["input"]).reshape(-1).astype(float)
        v = a(sam["output"])
        t = phase * u[-1]
        if target["path"] == "translation":
            assert name == "Hips"
            q["hip"] = np.column_stack([np.interp(t, u, x) for x in v.T])
        else:
            q[name] = Slerp(u, Rotation.from_quat(v))(t).as_quat()
    return q


def crossing(vertices, faces, tri):
    selected = faces
    for axis in (0, 2, 1):
        column = vertices[:, axis][selected]
        selected = selected[
            (column.min(1) <= tri[:, :, axis].max())
            & (column.max(1) >= tri[:, :, axis].min())
        ]
        if not len(selected):
            return 0
    return test(vertices[selected], tri)


def compare():
    d, a = load()
    js = (SRC / "studio.js").read_text("utf8")
    clips = {c["name"]: c for c in d["animations"]}
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    # Exclude only the gripping hand for its own prop. Keep the forearm, upper arm,
    # other hand, both feet, head and torso in the equipment contact screen.
    bones = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    keep = {}
    for side in ("Left", "Right"):
        hand = np.isin(
            bones,
            [
                b
                for b in names
                if b.startswith(side)
                and any(
                    part in b
                    for part in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    swaps = json.JSONDecoder().raw_decode(js.split("shield794=", 1)[1])[0]
    rows = read(OUT / "trial.json")
    groups = {i: group(js, i)[2] for i in {r["camera"] for r in rows}}
    stock = {
        head: legacy.triangle(groups[tag]["parts"][head])
        for head, tag in (
            ("shield", 530),
            ("axe", 530),
            ("sword", 548),
            ("dagger", 605),
        )
    }
    results = {}
    for row in rows:
        k = row["clip"]
        if not (
            ("_dash" in k)
            or k.startswith(
                (
                    "chr_atk_sword_shield_guard_",
                    "chr_atk_axe_1h_",
                    "chr_atk_dagger_wand_1h_",
                )
            )
            or k
            in (
                "chr_adv_dagger_wand_1h_run",
                "chr_adv_sword_shield_guard_run_short",
                "chr_adv_sword_shield_guard_walk",
                "chr_def_sword_shield_guard_guard",
                "chr_def_sword_shield_guard_block",
                "chr_hit_sword_shield_guard_front",
                "chr_def_sword_1h_block",
                "chr_atk_sword_1h_front",
            )
        ):
            continue
        e = row["event"]
        ticks = (
            [
                0,
                e - 7,
                e - 4,
                e - 2,
                e - 1,
                e,
                e + 1,
                e + 3,
                e + 6,
                e + 9,
                e + 13,
                row["frames"],
            ]
            if e
            else list(range(0, row["frames"] + 1, 4))
        )
        if row.get("mode") == "roll":
            ticks.extend([8, 12, 16, 20, 24, 28, 32])
        if row.get("mode") == "run" and not row["adventure"]:
            ticks.extend([0, 4, 8, 12, 16, 20, 22, 24, 26, 28, 30])
        ticks = sorted(set(ticks))
        assert digest(OUT / row["file"]) == row["source"]
        take = dict(np.load(OUT / row["file"]))
        g = groups[row["camera"]]
        kit = g["tracks"][k]
        head = row["held"]
        if row.get("variant"):
            head = {"medium": "axe", "short": "dagger"}.get(
                row["variant"], row["variant"]
            )
            blade = legacy.triangle(swaps[head])
        else:
            blade = stock[head]
        tools = [(head, "Right", "mount", blade)]
        if row["shield"]:
            tools.append(("shield", "Left", "left_mount", stock["shield"]))
        control = baseline(d, a, clips[k], np.asarray(ticks) / row["frames"])
        trial = {b: v[np.array(ticks) * 4] for b, v in take.items() if b in control}
        assert len(control) == len(trial) == 55
        report = dict(source=row["source"], ticks=ticks)
        for version, q in (("806", control), ("807", trial)):
            nodes, delta = fk(d, a, q)
            poses = (
                np.stack([delta[b][:, :3] for b in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(ticks), -1, 3)
            )
            issues = {}
            for i, tick in enumerate(ticks):
                v = skin @ poses[i]
                result = {k: int(n) for k, n in hits(v, blocks, tests).items()}
                for name, side, mount, tri in tools:
                    M = (
                        np.asarray(kit[mount]).reshape(4, 4).T
                        if version == "806"
                        else take[mount]
                    )
                    world = nodes[side + "Hand"][i] @ M
                    n = crossing(v, keep[side], tri @ world[:3, :3].T + world[:3, 3])
                    if n:
                        result[name] = int(n)
                if result:
                    issues[tick] = result
            report[version] = issues
        for field in ("new", "worse"):
            changes = {}
            for tick, issues in report["807"].items():
                for name, value in issues.items():
                    previous = report["806"].get(tick, {}).get(name, 0)
                    if value > previous and (field == "new") == (previous == 0):
                        changes.setdefault(name, []).append(tick)
            report[field] = changes
        results[k] = report
        print(k, report["new"], report["worse"], flush=True)
    assert len(results) == 37 and sum(len(r["ticks"]) for r in results.values()) == 533
    print("Paired", len(results), sum(len(r["ticks"]) for r in results.values()))
    write(OUT / "paired.json", results)


if __name__ == "__main__":
    import sys

    if "--limbs" in sys.argv:
        with (
            patch.multiple(legacy, OUT=OUT, SRC=SRC, load=load),
            patch.object(sys, "argv", sys.argv[:1]),
        ):
            legacy.screen()
    compare()
