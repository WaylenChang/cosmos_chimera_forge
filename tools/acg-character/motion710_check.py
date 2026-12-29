"""Full 578 surface tests scoped to the two new variants of guard_sweep."""

from motion578_check import (
    pose,
    render,
    json,
    sha256,
    distance,
    np,
    Image,
    sk,
    fk,
    skin_mesh,
    test,
    classify,
    deform_blocks,
    P,
    S,
    SRC,
    read,
    h,
    require,
    geometry,
    profile,
)
from motion710_body import OUT as BASE, evidence, call
import motion578_fingers as fingers
import motion578_gap as gap
import sys


def run(OUT, fast=False, views=False):
    _, doc, arr = read(SRC)
    bind = profile(doc, arr)
    data = skin_mesh(doc, arr)
    names, x, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    classes = np.array([classify(k) for k in labels])
    areas = {
        k: faces[(classes[faces] == k).any(1)]
        for k in ("Trunk", "Head", "LeftLeg", "RightLeg", "Left", "Right")
    }
    for s in h.SIDES:
        upper = s + "UpperArm"
        zone = ((x[:, 0] - bind[upper][0, 3]) * (1 if s == "Left" else -1) > 0.063) & (
            labels == upper
        )
        areas[upper] = faces[zone[faces].all(1)]
    face_labels = labels[faces[:, 0]]
    full = geometry()
    draw = sk.renderer()
    sk.W = sk.H = 198
    samples = {
        P: [0, 3, 5, 7, 9, 12, 16, 19, 22, 24, 26, 29],
        S: [0, 4, 7, 9, 10, 11, 12, 13, 14, 16, 19, 21, 23, 25],
    }
    report = {}
    if not (
        distance.CACHE
        / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
    ).is_file():
        distance.CACHE = OUT
    measure = distance.binary()
    facets = np.ascontiguousarray(faces, dtype=np.int32)

    def inspect(v, regions):
        boxes = {}
        for region, indices in regions.items():
            p, q, r = v[indices].transpose(1, 0, 2)
            bot = np.minimum(p, np.minimum(q, r))
            top = np.maximum(p, np.maximum(q, r))
            boxes[region] = (bot, top, bot.min(0), top.max(0))

        def contact(part, k):
            a, b, lo, hi = boxes[part]
            c, d, mx, my = boxes[k]
            if (lo > my).any() or (hi < mx).any():
                return 0
            g = ((a <= my) & (b >= mx)).all(1)
            if not g.any():
                return 0
            f = ((c <= b[g].max(0)) & (d >= a[g].min(0))).all(1)
            if not f.any():
                return 0
            return test(v[regions[part][g]], v[regions[k][f]])

        return contact

    joints = ["Hand"] + [k + "Distal" for k in h.DIGITS]
    groups = {}
    for key, side in [("sword", "Right"), ("shield", "Left")]:
        group = np.zeros(len(faces), dtype=np.int32)
        for code, k in enumerate(joints, 1):
            group[face_labels == side + k] = code
        groups[key] = group
    groups["spear"] = groups["sword"] + groups["shield"]
    contracts = evidence()
    for clip in [S]:
        meshes = {k: full[k] for k in (["spear"] if clip == P else ["sword", "shield"])}
        c = contracts[clip]
        n = 4 * (c["frames"] - 1) + 1
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        if clip == P:
            a = np.tile(np.eye(4), (n, 1, 1))
            a[:, :3, :3] = q["rotation"]
            a[:, :3, 3] = q["origin"]
            mats = {"spear": a}
        else:
            mats = {
                key: m[s + "Hand"] @ q[prefix + "mount"]
                for key, s, prefix in [
                    ("sword", "Right", ""),
                    ("shield", "Left", "left_"),
                ]
            }
            for key, prefix in [("sword", ""), ("shield", "left_")]:
                require(
                    np.max(abs(mats[key][:, :3, :3] - q[prefix + "rotation"])) < 1e-5
                    and np.max(abs(mats[key][:, :3, 3] - q[prefix + "origin"])) < 1e-5,
                    "Mount",
                )
        sheet = Image.new("RGB", (len(samples[clip]) * sk.W, 6 * sk.H))
        hits = {}
        count = 0
        low = []
        feet = {s: [] for s in h.SIDES}
        feet_ix = {
            s: np.flatnonzero(np.isin(labels, [s + "Foot", s + "Toes"]))
            for s in h.SIDES
        }
        clearances = []
        for i in np.array(samples[clip]) * 4 if fast else np.arange(n):
            if i // 4 in samples[clip] and i % 4 == 0:
                skin = pose(q, d, data, i)
                v = skin[0]
                render(
                    draw,
                    (clip, i),
                    skin,
                    samples[clip].index(i // 4),
                    mats,
                    meshes,
                    sheet,
                )
            else:
                transforms = np.stack([d[k][i, :3] for k in names])
                v = deform_blocks(transforms, j, w, x)
            if views:
                continue
            v = np.ascontiguousarray(v, dtype=float)
            gaps = {}
            low.append(float(v[:, 1].min()))

            def record(k, value):
                if value:
                    hits.setdefault(k, {})[float(i) / 4] = value

            geoms = {}
            for key, (pts, _, indices) in meshes.items():
                mat = mats[key][i]
                p = pts @ mat[:3, :3].T + mat[:3, 3]
                geoms[key] = p[indices]
                readings = [
                    measure(v, facets, groups[key], t, len(joints) + 1)
                    for t in np.array_split(geoms[key], 1 if len(indices) <= 168 else 2)
                ]
                mm = 1000 * np.sqrt(np.min([r[:, 0] for r in readings], axis=0))
                gaps[key] = dict(zip(["other"] + joints, mm.tolist()))
                for r in readings:
                    for z in np.flatnonzero(r[:, 3] > 0):
                        record(key + "_" + face_labels[int(r[z, 1])], int(r[z, 3]))
            clearances.append(gaps)
            for s in h.SIDES:
                feet[s].append(float(v[feet_ix[s], 1].min()))
            check = inspect(v, areas)
            if clip == S:
                record("pair_tools", test(geoms["sword"], geoms["shield"]))
            for s, t in [("Left", "Right"), ("Right", "Left")]:
                for part in (s, s + "UpperArm"):
                    for k in ("Trunk", "Head", "LeftLeg", "RightLeg", t):
                        record(part + "_" + k, check(part, k))
            count += 1
            if count % 30 == 0:
                print(clip, count, list(hits), flush=True)
        sheet.save(OUT / (clip + ".jpg"), quality=95)
        print(
            clip,
            count,
            {k: (len(v), list(v.items())[:2]) for k, v in hits.items()},
            flush=True,
        )
        report[clip] = dict(
            samples=count,
            min_y=low,
            foot_min_y=feet,
            hits=hits,
            clearance_mm=clearances,
        )
    if views:
        return
    (OUT / ("preview.json" if fast else "audit.json")).write_text(
        json.dumps(report, indent=1), encoding="utf8"
    )

    return not any(row["hits"] for row in report.values())


def main():
    for reverse in [False, True]:
        dest = BASE / ("reverse" if reverse else "")
        if (
            "--normal" in sys.argv
            and reverse
            or "--reverse" in sys.argv
            and not reverse
        ):
            continue
        print("reverse" if reverse else "normal", flush=True)
        for check in [fingers.run, gap.run]:
            call(check, OUT=dest, evidence=evidence)()
        if "--hands" not in sys.argv:
            require(run(dest, "--fast" in sys.argv), "Body or prop intersections")


if __name__ == "__main__":
    main()
