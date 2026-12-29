"""Spot-check the 240 Hz FK interpolants around contact and halfway between every stored key."""

from motion721_attack import BASE, CLIPS, EVENT, design, fk, np, screen, json, read, SRC
from motion702_contact import groups
from motion445_skin import deform_blocks
from motion434_screen import skin_mesh
from scipy.spatial.transform import Rotation as R, Slerp

OUT = BASE / "motion721"


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    chunks, pairs = groups((names, x, None, faces, j, w, None))
    result = {}
    for k in CLIPS:
        q = dict(np.load(OUT / "body" / (k + ".npz")))
        p = dict(np.load(OUT / "body" / (k + "_prop.npz")))
        u = p["time"]
        ts = q["time"]
        assert np.array_equal(u[::8], ts)
        assert all(
            np.array_equal(p[key][::8], q[key]) for key in ("origin", "rotation")
        )
        dense = {
            key: Slerp(ts, R.from_quat(v))(u).as_quat()
            for key, v in q.items()
            if v.shape == (len(ts), 4)
        }
        dense.update(
            **p, hip=np.stack([np.interp(u, ts, col) for col in q["hip"].T], 1)
        )
        m, d = fk(doc, arr, dense)
        report = screen.metrics(495, k, design, dense, m, d)
        index = np.arange(len(u))
        selected = index[
            (index % 8 != 0) & ((index % 8 == 4) | (abs(index - EVENT[k][0] * 8) < 8))
        ]
        mats = np.stack([d[name][selected, :3] for name in names], axis=1)
        hits = {}
        geo = design.prop.geometry()
        for i, mat in zip(selected, mats):
            v = deform_blocks(mat, j, w, x)
            a = screen.hits(v, chunks, pairs)
            b = screen.broad(
                (v - p["origin"][i]) @ p["rotation"][i], faces, labels, geo
            )
            if a or b:
                hits[int(i)] = [a, b]
        report.update(skin_k240=selected.tolist(), hits=hits)
        result[k] = report
        print(k, len(selected), len(hits), report["Left"], report["Right"], flush=True)
    (OUT / "interpolants.json").write_text(json.dumps(result, indent=2, default=int))


if __name__ == "__main__":
    run()
