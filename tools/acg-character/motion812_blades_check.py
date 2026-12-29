"""Pair the actual 811 control against the authored 812 body and prop surfaces."""

import base64
from motion812_blades import DEST, SRC, HANDS, Rig, m, np, read, write
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion445_skin import test
from motion732_skin import regions, hits


def triangle(part):
    pts = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
    ids = np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)
    return pts[ids].astype(float)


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


def main():
    rig = Rig()
    d, a = rig.doc, rig.a
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    keep = {}
    for side, p in HANDS:
        hand = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    part in n
                    for part in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    receipt = DEST / "skin.json"
    previous = read(receipt) if receipt.exists() else {}
    results = {}
    for r in sorted(
        read(DEST / "trial.json"),
        key=lambda r: not (r["clip"].startswith("chr_def") or "dash" in r["clip"]),
    ):
        k = r["clip"]
        if not (
            "dash" in k
            or k.startswith(("chr_def", "chr_wpn"))
            or k
            in {
                "chr_atk_dual_flurry",
                "chr_atk_sword_1h_charged_spin",
                "chr_atk_dual_spin",
                "chr_atk_sword_1h_jump",
                "chr_atk_dual_roll",
                "chr_atk_sword_1h_front",
            }
        ):
            continue
        events = r["events"] or [r["event"] or r["frames"] // 2]
        times = (-4, 0, 4)
        ticks = sorted(
            {e + dt for e in events for dt in times if 0 <= e + dt <= r["frames"]}
        )
        assert m.digest(DEST / r["file"]) == r["source"]
        result = results[k] = dict(
            ticks=ticks, source=r["source"], control=m.digest(SRC / "811.json")
        )
        ids = np.array(ticks) * 4
        tools = {"Right": triangle(rig.part(r, "Right"))}
        if r["family"] == "dual":
            tools["Left"] = triangle(rig.part(r, "Left"))
        elif r["shield"]:
            tools["Left"] = triangle(rig.kit(530)["parts"]["shield"])
        old = previous.get(k, {})
        for label in ("control", "source"):
            if (
                old.get(label) == result[label]
                and old.get("ticks") == ticks
                and label + "_flags" in old
            ):
                result[label + "_flags"] = old[label + "_flags"]
                continue
            raw = (
                rig.source(k)[0]
                if label == "control"
                else dict(np.load(DEST / r["file"]))
            )
            q = {
                key: v[ids]
                for key, v in raw.items()
                if v.ndim and len(v) == len(raw["time"])
            }
            _, delta = fk(d, a, q)
            flags = result[label + "_flags"] = {}
            for idx, t in enumerate(ticks):
                pts = skin @ np.stack([delta[n][idx, :3].T for n in names]).reshape(
                    -1, 3
                )
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                pair = []
                for side, p in HANDS:
                    if side not in tools:
                        continue
                    A = q[p + "rotation"][idx]
                    origin = q[p + "origin"][idx]
                    tri = tools[side]
                    count = crossing((pts - origin) @ A, keep[side], tri)
                    if count:
                        counts[side + "_weapon"] = int(count)
                    pair.append(tri @ A.T + origin)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["weapons"] = int(c)
                if counts:
                    flags[str(t)] = counts
        if result["source_flags"]:
            print(k, result["control_flags"], result["source_flags"], flush=True)
        write(receipt, {**previous, **results})
    write(receipt, results)
    print(
        len(results),
        "clips",
        sum(len(r["ticks"]) for r in results.values()),
        "paired poses",
    )


if __name__ == "__main__":
    main()
