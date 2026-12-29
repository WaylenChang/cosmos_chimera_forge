"""Frame 807B and 808 body and held meshes from fixed and hip-relative views."""

from hashlib import sha256
from PIL import Image, ImageDraw
from motion808_shield import ART, BEFORE, OUT, SRC, read, load, fk, np, digest
from motion570_check import pose, sk, skin_mesh
import audit


def assemble(body, gear, mats, index):
    x, n, c, f = body
    for key, (points, color, faces) in gear.items():
        mat = mats[key][index]
        tri = points[faces]
        normals = np.zeros_like(points)
        a, b, d = tri.transpose(1, 0, 2)
        np.add.at(normals, faces, np.cross(b - a, d - a)[:, None, :])
        f = np.vstack([f, faces + len(x)])
        x = np.vstack([x, points @ mat[:3, :3].T + mat[:3, 3]])
        n = np.vstack([n, sk.unit(normals) @ mat[:3, :3].T])
        c = np.vstack([c, color * 255])
    return x, n, (None, np.ascontiguousarray(f, np.int32), c)


def main():
    d, a = load()
    data = skin_mesh(d, a)
    audit.SRC = SRC
    mesh = audit.parts()
    pin = sha256(sk.C.encode()).hexdigest()[:12]
    assert all(
        (ART / ("motion430/skin/raster_" + pin + ext)).exists()
        for ext in (".c", ".dll")
    )
    sk.W = sk.H = 185
    draw = sk.renderer()
    checks = read(OUT / "checks.json")
    dest = OUT / "framed"
    dest.mkdir(exist_ok=True)
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        if row.get("variant") or not (
            k.startswith("chr_atk_sword_shield_guard_") or k.endswith("axe_1h_roll")
        ):
            continue
        ticks = np.array([-8, -5, -3, -2, -1, 0, 1, 3, 6, 9, 13]) + row["event"]
        sheet = Image.new("RGB", (len(ticks) * sk.W, 6 * sk.H))
        for i, (name, folder, expected) in enumerate(
            (("807B", BEFORE, checks[k]["control"]), ("808", OUT, row["source"]))
        ):
            p = folder / row["file"]
            assert digest(p) == expected
            src = dict(np.load(p))
            q = {
                b: v[ticks * 4]
                for b, v in src.items()
                if b[0].isupper() or b in ("time", "hip")
            }
            nodes, delta = fk(d, a, q)
            gear = {"sword": mesh[row["held"]], "shield": mesh["shield"]}
            mats = {
                "sword": nodes["RightHand"] @ src["mount"],
                "shield": nodes["LeftHand"] @ src["left_mount"],
            }
            fixed = np.mean(q["hip"][:, 2])
            for j, t in enumerate(ticks):
                xyz, n, part = assemble(pose(q, delta, data, j), gear, mats, j)
                z = q["hip"][j, 2]
                for r, (right, front, target, width) in enumerate(
                    [
                        ([1, 0, 0], [0, 0.06, 1], [0, 1.35, z], 3.62),
                        ([0, 0, 1], [-1, 0.12, 0.01], [0, 1.35, z + 0.15], 3.62),
                        ([0, 0, 1], [-1, 0.12, 0.01], [0, 1.35, fixed + 0.15], 4.55),
                    ]
                ):
                    pic = sk.tile(draw, xyz, n, part, right, front, target, width)
                    data1 = np.asarray(pic, dtype=float)
                    mask = np.max(abs(data1 - data1[0, 0]), axis=2) > 12
                    assert mask.sum() > 350 and not any(
                        np.any(v) for v in (mask[0], mask[-1], mask[:, 0], mask[:, -1])
                    ), (k, t, r)
                    label = ImageDraw.Draw(pic)
                    label.text((5, 4), f"{name}  {t}", fill="white")
                    sheet.paste(pic, (j * sk.W, (i * 3 + r) * sk.H))
        sheet.save(dest / (k + ".jpg"), quality=95)
        print(k, flush=True)


if __name__ == "__main__":
    main()
