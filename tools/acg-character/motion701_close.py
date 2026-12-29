"""Arm/leg clearance in the loaded part of the 701 field cast."""

from motion701_plant import setup, FILE, OUT, np, json, BONES, h
from motion445_skin import test, classify
from motion671_verify import projector
from scipy.spatial import cKDTree


def run():
    doc, arr, t, q, pose, inv, x = setup()
    names, v0, color, faces, idx, w, groups = x
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(k) for k in tags])
    with np.load(FILE) as data:
        qs = q | {(k, "rotation"): data[k] for k in BONES}
    record = {}
    for version, state in [("698", q), ("701", qs)]:
        mm = pose(state, 4)
        record[version] = {}
        for side in h.SIDES:
            arms = faces[
                ((label[faces] == side).any(1))
                | (
                    (tags[faces] == side + "UpperArm") & (abs(v0[faces, 0]) > 0.220)
                ).all(1)
            ]
            leg = faces[(label[faces] == side + "Leg").any(1)]
            vv, ii = np.unique(np.vstack([arms, leg]), return_inverse=True)
            ia = ii.reshape((-1, 3))[: len(arms)]
            ib = ii.reshape((-1, 3))[len(arms) :]
            maska = np.unique(ia)
            maskb = np.unique(ib)
            proj = projector(v0[vv], idx[vv], w[vv], len(names))
            cross = {}
            distance = {}
            for i in range(23 * 4, 34 * 4 + 1):
                v = proj(np.stack([(mm[k][i] @ inv[k])[:3] for k in names]))
                cd = cKDTree(v[maskb]).query(v[maska])[0].min()
                distance[str(i / 4)] = round(float(cd * 1000), 4)
                n = test(v[ia], v[ib])
                if n:
                    cross[str(i / 4)] = n
            print(
                version,
                side,
                "hits",
                len(cross),
                "min mm",
                min(distance.values()),
                flush=True,
            )
            record[version][side] = dict(crossings=cross, nearest_vertex_mm=distance)
    (OUT / "clearance.json").write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    run()
