"""Inspect the limb and local weapon section associated with a triangle flag."""

import sys
from motion809_shield import geometry, mesh, load, OUT, read, fk, np
from motion807_shield_check import skin_mesh, linear, crossing, test


def main():
    d, a, b = load()
    g = geometry()
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    skin = linear(names, x, j, w)
    names_v = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    bones = names_v[faces[:, 0]]
    keep = {
        bone: faces[bones == bone]
        for bone in set(bones)
        if not bone.startswith(
            (
                "RightHand",
                "RightThumb",
                "RightIndex",
                "RightMiddle",
                "RightRing",
                "RightLittle",
            )
        )
    }
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        if row.get("variant") or not any(f in k for f in sys.argv[1:]):
            continue
        q = dict(np.load(OUT / row["file"]))
        nodes, D = fk(d, a, q)
        v, s = mesh(g, row)
        e = row["event"]
        end = q["origin"] + q["rotation"][:, :, 1] * v[:, :, 1].max()
        z = end[::4, 2] - q["hip"][::4, 2]
        print(k, np.round(z[e - 3 : e + 6], 4), flush=True)
        if "def_" in k:
            sternum = nodes["UpperChest"][4 * e, :3, 3]
            print(
                "sternum,handle,dir",
                np.round([sternum, q["origin"][4 * e], q["rotation"][4 * e, :, 1]], 3),
                flush=True,
            )
        for tick in range(e, min(row["frames"], e + 12)):
            i = tick * 4
            pts = skin @ np.stack([D[name][i, :3].T for name in names]).reshape(-1, 3)
            local = (pts - q["origin"][i]) @ q["rotation"][i]
            part = {}
            for bone, f in keep.items():
                if not len(f):
                    continue
                if crossing(local, f, v):
                    part[bone] = [
                        int(crossing(local, f, subset))
                        for subset in (
                            v[v[:, :, 1].mean(1) < 0],
                            v[v[:, :, 1].mean(1) >= 0],
                        )
                    ]
            if row["shield"]:
                shield = s @ q["left_rotation"][i].T + q["left_origin"][i]
                t = (shield - q["origin"][i]) @ q["rotation"][i]
                if test(t, v):
                    part["shield"] = [
                        test(t, u)
                        for u in (v[v[:, :, 1].mean(1) < 0], v[v[:, :, 1].mean(1) >= 0])
                    ]
            if part:
                print(tick, part, flush=True)


if __name__ == "__main__":
    main()
