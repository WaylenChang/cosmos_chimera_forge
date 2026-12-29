"""652. Verify the source support side, obstacle triangles and upper-arm clearances."""

import json
import csv
from motion652_support import h, read, fk, OUT, STAGE, MODEL, NAMES, source, np
from motion652_landing import raw_data
from motion652_check import skin_mesh, live, box
from motion445_skin import classify, test
from motion430_axe import tool_hits


def earlier():
    p = (
        h.BASE
        / "astraArt18/fitting/drive83/cache/v4_8_batch18_quaternius_cc0_unarmed_62b/chr_vault_obstacle_combined.glb"
    )
    m = raw_data(p)
    with (OUT / "vault_source.csv").open("w", newline="", encoding="utf8") as stream:
        wr = csv.writer(stream)
        fields = [
            "Hips",
            "RightArm",
            "RightForeArm",
            "RightHand",
            "RightHandMiddle3",
            "LeftHand",
            "LeftFoot",
            "RightFoot",
        ]
        wr.writerow(["frame"] + fields)
        for i in range(23):
            wr.writerow(
                [i] + ["/".join(map(str, m[k][2 * i, :3, 3].round(5))) for k in fields]
            )


def verify():
    earlier()
    _, doc, arr = read(STAGE / MODEL)
    names, x, _, _, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    groups = {
        side: faces[
            ((tags[faces] == side + "UpperArm") & (np.abs(x[faces, 0]) > 0.202)).all(
                axis=1
            )
        ]
        for side in h.SIDES
    }
    groups.update(
        {
            k: faces[(label[faces] == k).any(axis=1)]
            for k in ("Head", "Trunk", "LeftLeg", "RightLeg")
        }
    )
    assert all(len(g) > 0 for g in groups.values())
    results = {}
    for clip in NAMES:
        vault = clip == NAMES[1]
        q = source(doc, arr, clip) | dict(np.load(OUT / (clip + ".npz")))
        samples = live(q, 4 if vault else 1)
        m, d = fk(doc, arr, samples)
        rec = {
            "frames": len(samples["time"]),
            "upper_arm": {},
            "post": {},
            "head_range_m": [10, -10],
        }
        for i in range(len(samples["time"])):
            mats = np.stack([d[b][i, :3] for b in names])
            mm = np.einsum("ntij,nt->nij", mats[idx], w)
            v = np.einsum("nij,nj->ni", mm[:, :, :3], x) + mm[:, :, 3]
            frame = i / 4 if vault else i
            hh = v[tags == "Head", 1]
            rec["head_range_m"] = [
                min(rec["head_range_m"][0], float(hh.min())),
                max(rec["head_range_m"][1], float(hh.max())),
            ]
            if vault:
                center, radius = box(frame, vault)
                corners = np.array(
                    [[a, b, c] for a in [-1, 1] for b in [-1, 1] for c in [-1, 1]]
                )
                pts = corners * radius + center
                fs = []
                for k in range(3):
                    for sign in [-1, 1]:
                        p, q1, r, s = np.flatnonzero(corners[:, k] == sign)
                        fs.extend([[p, q1, r], [r, s, q1]])
                mask = (
                    (v[faces].min(1) <= center + radius)
                    & (v[faces].max(1) >= center - radius)
                ).all(1)
                if mask.any():
                    sub = faces[mask]
                    hit = tool_hits(v * 1000, sub, tags[sub[:, 0]], pts, np.asarray(fs))
                    if hit:
                        rec["post"][frame] = dict(hit)
            for side in h.SIDES:
                for region in ["Trunk", "Head", "LeftLeg", "RightLeg"]:
                    count = test(v[groups[side]], v[groups[region]])
                    if count:
                        rec["upper_arm"].setdefault(side + "-" + region, {})[frame] = (
                            count
                        )
        print(clip, rec, flush=True)
        results[clip] = rec
    (OUT / "edge.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    verify()
