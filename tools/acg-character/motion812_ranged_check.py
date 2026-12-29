"""Check native track alignment and paired skinned guard contacts on the 811 rig."""

import motion812_ranged as ranged
from motion812_ranged import (
    np,
    read,
    write,
    DEST,
    world,
    HANDS,
    pose,
    m,
    mount,
    CONTROL,
    arms,
)
from motion732_skin import regions, hits
from motion445_skin import test
import base64
from motion809_geo import unpack
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from copy import deepcopy


def triangle(obj):
    tri = np.frombuffer(base64.b64decode(obj["index"]), "<u2").reshape(-1, 3)
    return unpack(obj["position"])[tri]


def crossing(vertices, faces, tri):
    for axis in (0, 2, 1):
        bounds = vertices[:, axis][faces]
        faces = faces[
            (bounds.min(1) <= tri[:, :, axis].max())
            & (bounds.max(1) >= tri[:, :, axis].min())
        ]
        if not len(faces):
            return 0
    return test(vertices[faces], tri)


def check():
    ranged.load()
    d, a, b, weapons = ranged.d, ranged.a, ranged.b, ranged.weapons
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    keep = {}
    for side in ("Right", "Left", "Both"):
        hand = np.isin(
            bones,
            [
                n
                for n in names
                if (side == "Both" or n.startswith(side))
                and any(
                    f in n
                    for f in ("Hand", "Thumb", "Index", "Middle", "Ring", "Little")
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    results = {}
    import sys

    tagB = "B" if "--refine" in sys.argv else ""
    receipt = DEST / ("skin" + tagB + ".json")
    old = (
        read(receipt) if receipt.exists() else read(DEST / "skin.json") if tagB else {}
    )
    rows = read(DEST / ("trial" + tagB + ".json"))
    for r in rows:
        k = r["clip"]
        assert r["source"] == m.digest(DEST / r["file"])
        raw = dict(np.load(DEST / r["file"]))
        original = pose(d, a, ranged.clips[k])
        assert np.allclose(raw["time"], original["time"])
        tag = r["camera"]
        track = weapons.kit(tag)["tracks"][k]
        after = mount(deepcopy(track), dict(raw), r)
        if tag == 446:
            assert len(track) == len(after)
        elif "pose" in track:
            assert len(track["pose"]) == len(after["pose"])
        if r["mode"] != "block":
            continue
        if k in old and old[k].get("source") == r["source"] and "manifest" in old[k]:
            results[k] = old[k]
            continue
        ticks = [4, 8, 13, 17, 23, 34, 43]
        row = results[k] = dict(
            source=r["source"], manifest=m.digest(CONTROL / "811.json"), ticks=ticks
        )
        for label, q, t in [("control", original, track), ("trial", raw, after)]:
            ids = np.asarray(ticks) * 4
            weapons.kit(tag)["tracks"][k] = t
            pairs = []
            if tag != 446:
                W = world(q, b)
                for side, p in HANDS if tag == 612 else HANDS[:1]:
                    A, origin, _ = weapons.mounted(r, W, side, p, len(q["time"]))
                    pairs.append(
                        (
                            A,
                            origin,
                            triangle(weapons.part(r, side)),
                            side if len(arms(r)) == 1 else "Both",
                        )
                    )
            weapons.kit(tag)["tracks"][k] = track
            sample = {
                name: v[ids]
                for name, v in q.items()
                if v.ndim and len(v) == len(q["time"])
            }
            _, delta = fk(d, a, sample)
            flags = row[label] = {}
            for idx, tick in enumerate(ticks):
                pts = skin @ np.stack([delta[n][idx, :3].T for n in names]).reshape(
                    -1, 3
                )
                counts = {k: int(v) for k, v in hits(pts, blocks, tests).items()}
                pair = []
                for A, origin, tri, side in pairs:
                    M = A[tick * 4]
                    P = origin[tick * 4]
                    count = crossing((pts - P) @ M, keep[side], tri)
                    if count:
                        counts[side + "_weapon"] = int(count)
                    pair.append(tri @ M.T + P)
                if len(pair) == 2:
                    c = test(*pair)
                    if c:
                        counts["pair"] = int(c)
                if counts:
                    flags[str(tick)] = counts
        if row["trial"]:
            print(k, row["control"], row["trial"], flush=True)
        write(receipt, {**old, **results})
    write(receipt, results)
    print(
        len(rows),
        "mount clocks",
        len(results),
        "paired block clips",
        sum(len(z["ticks"]) for z in results.values()),
        "samples",
    )


if __name__ == "__main__":
    check()
