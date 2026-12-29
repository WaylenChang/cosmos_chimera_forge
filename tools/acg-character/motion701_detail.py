"""Review the support hand and the sole contact region independently of overlying limbs."""

from motion701_plant import setup, OUT, FILE, h, np, BONES, json, digest
from motion430_free import axis_rotation
from motion432_extra import unit, plane
from scipy.spatial.transform import Rotation as R
from motion671_verify import projector
from PIL import Image, ImageDraw
import motion430_skin as sk


def detail():
    doc, arr, t, q, pose, inv, x = setup()
    assert digest(FILE) == json.loads((OUT / "support.json").read_bytes())["npz_sha256"]
    with np.load(FILE) as fp:
        state = q | {(k, "rotation"): fp[k] for k in BONES}
    names, v0, rgb, ix, idx, w, groups = x
    ix = np.ascontiguousarray(ix, dtype=np.int32)
    place = projector(v0, idx, w, len(names))
    for s, hue in zip(h.SIDES, ([85, 220, 189], [255, 153, 103])):
        for part in ["Sole", "Fingers", "Hand"]:
            rgb[groups[s + part]] = hue
    m = pose(state, 4)
    report = {}
    for side in h.SIDES:
        arms = [side + b for b in ["UpperArm", "LowerArm", "Hand"]]
        A, B, H = [R.from_matrix((m[k] @ inv[k])[:, :3, :3]) for k in arms]
        axis = unit(B.inv().apply(m[arms[-1]][:, :3, 3] - m[arms[1]][:, :3, 3]))
        _, shaft = axis_rotation(A.inv() * B, axis)
        swing, spin = axis_rotation(B.inv() * H, axis)
        flex, offset = plane(m, inv, side)
        palm = H.apply([0.0, -1.0, 0.0])

        def limits(v):
            return [float(v.min()), float(v.max())]

        report[side] = dict(
            shaft_deg=limits(np.degrees(shaft)),
            swing_deg=limits(np.degrees(swing.magnitude())),
            axial_deg=limits(np.degrees(spin)),
            event_palm=palm[120].tolist(),
            event_wrist=m[arms[-1]][120, :3, 3].tolist(),
            elbow_flex=limits(flex),
            elbow_plane=limits(offset),
        )
    print(report, flush=True)
    (OUT / "hands.json").write_text(json.dumps(report, indent=2) + "\n")
    sk.W = sk.H = 206
    keys = [0, 15, 25, 28, 30, 31, 33, 48]
    atlas = Image.new("RGB", (len(keys) * sk.W, 6 * sk.H))
    draw = sk.renderer()
    for col, key in enumerate(keys):
        i = key * 4
        v = place(np.stack([(m[b][i] @ inv[b])[:3] for b in names]))
        a, b, c = v[ix].transpose(1, 0, 2)
        normals = sk.unit(
            np.column_stack(
                [
                    np.bincount(ix.ravel(), weights=np.repeat(g, 3), minlength=len(v))
                    for g in np.cross(b - a, c - a).T
                ]
            )
        )
        cam = []
        for j, s in enumerate(h.SIDES):
            side = 1 - 2 * j
            center = (
                m[s + "Hand"][i, :3, 3] * 0.5 + m[s + "MiddleProximal"][i, :3, 3] * 0.5
            )
            cam.extend(
                [
                    ([0, 0, -side], [side, 0.09, 0.08], center, 0.47),
                    ([1, 0, 0], [0.32 * side, -0.16, 1], center, 0.32),
                ]
            )
        cam.extend(
            [
                ([0, 0, -1], [1, 0.07, 0.11], [0, 0.175, 0.10], 0.73),
                ([1, 0, 0], [0, -1, 0], [-0.075, 0, 0.08], 0.65),
            ]
        )
        for row, (right, depth, center, width) in enumerate(cam):
            pic = sk.tile(
                draw, v, normals, (None, ix, rgb), right, depth, center, width
            )
            pen = ImageDraw.Draw(pic)
            pen.text((5, 4), f"f{key}", fill="white")
            if row == 5:
                for p in ((0.034, 0.126), (-0.186, 0.277)):
                    px, py = sk.W * (
                        0.5 + (np.array(p) - [-0.075, 0.08]) * [1, -1] / width
                    )
                    pen.ellipse(
                        [px - 4, py - 4, px + 4, py + 4], outline="#fff473", width=2
                    )
            atlas.paste(pic, (col * sk.W, row * sk.H))
    atlas.save(OUT / "details.jpg", quality=94)


if __name__ == "__main__":
    detail()
