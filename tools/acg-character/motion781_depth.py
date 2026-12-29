"""Estimate short upper-arm contact from local surface normals, with fixed oblique review views."""

from motion781_body import setup, fk, OUT, K, np, json
from motion445_skin import skin_mesh, deform_blocks
from scipy.spatial import cKDTree
from PIL import Image
import motion430_skin as sk


def run():
    d, a, _, _ = setup()
    q = dict(np.load(OUT / "body" / f"{K}_133.npz"))
    m, D = fk(d, a, q)
    N, x, _, col, f, j, w = skin_mesh(d, a)
    labels = np.asarray(N)[j[np.arange(len(j)), w.argmax(1)]]
    torso = np.isin(labels, ["UpperChest", "Chest", "Spine"])
    arm = labels == "RightUpperArm"
    sk.W = 215
    sk.H = 198
    draw = sk.renderer()
    sheet = Image.new("RGB", (sk.W * 5, sk.H * 2))
    report = []
    for i in range(59, 64):
        mats = np.stack([D[b][i, :3] for b in N])
        v = deform_blocks(mats, j, w, x)
        a, b, c = v[f].transpose(1, 0, 2)
        normals = sk.unit(
            np.stack(
                [
                    np.bincount(f.ravel(), np.repeat(ax, 3), minlength=len(v))
                    for ax in np.cross(b - a, c - a).T
                ],
                axis=1,
            )
        )
        dist, k = cKDTree(v[torso]).query(v[arm])
        signed = ((v[arm] - v[torso][k]) * normals[torso][k]).sum(1)
        overlap = (
            (dist < 0.018)
            & (np.linalg.norm(x[arm] - x[torso][k], axis=1) > 0.055)
            & (signed < 0)
        )
        peak = max(-signed[overlap], default=0) * 1000
        armids = np.flatnonzero(arm)[overlap]
        report.append(dict(index=i, approx_mm=peak, vertices=int(overlap.sum())))
        colors = col.copy()
        colors[arm] = [229, 154, 99]
        colors[armids] = [255, 20, 20]
        target = 0.5 * (m["RightUpperArm"][i, :3, 3] + m["RightLowerArm"][i, :3, 3])
        for row, cam in enumerate([[-0.35, 0.14, 1], [-1, 0.08, -0.32]]):
            tile = sk.tile(
                draw,
                v,
                normals,
                (None, np.ascontiguousarray(f, dtype=np.int32), colors),
                np.cross([0, 1, 0], cam),
                cam,
                target,
                0.46,
            )
            sheet.paste(tile, ((i - 59) * sk.W, row * sk.H))
    sheet.save(OUT / "depth.jpg", quality=95)
    print(report)
    (OUT / "depth.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    run()
