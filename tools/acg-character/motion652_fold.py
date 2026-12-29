"""Isolate upper-arm contact near the axilla and compare with 641."""

from motion652_support import read, fk, OUT, STAGE, MODEL, source, NAMES, np
from motion652_check import skin_mesh, rotate, tile_view, Image, ImageDraw
from motion445_skin import classify, test
import csv


def compare():
    _, doc, arr = read(STAGE / MODEL)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    body = faces[(label[faces] == "Trunk").any(1)]
    rows = []
    for clip, side, keys in [
        (NAMES[0], "Left", [23, 25, 28, 35, 44]),
        (NAMES[1], "Right", [12, 13, 14, 15, 16]),
    ]:
        arm = side + "UpperArm"
        levels = [0.202, 0.220, 0.240, 0.260, 0.280]
        bands = {
            k: faces[((tags[faces] == arm) & (np.abs(x[faces, 0]) > k)).all(1)]
            for k in levels
        }
        q = source(doc, arr, clip)
        img = Image.new("RGB", (336 * 4, 196 * len(keys)))
        draw = ImageDraw.Draw(img)
        for j, pose in enumerate([q, q | dict(np.load(OUT / (clip + ".npz")))]):
            m, d = fk(doc, arr, pose)
            for row, i in enumerate(keys):
                mats = np.stack([d[b][i, :3] for b in names])
                mm = np.einsum("ntij,nt->nij", mats[idx], w)
                v = np.einsum("nij,nj->ni", mm[:, :, :3], x) + mm[:, :, 3]
                normal = np.einsum("nij,nj->ni", mm[:, :, :3], n)
                eye = 0.60 * m[arm][i, :3, 3] + 0.40 * m[side + "LowerArm"][i, :3, 3]
                version = "652" if j else "641"
                hits = {
                    f"from_{round((k - 0.137) * 1000)}mm": test(v[g], v[body])
                    for k, g in bands.items()
                }
                rows.append(
                    dict(clip=clip, side=side, frame=i, version=version, **hits)
                )
                for col, yaw in enumerate(
                    ([66, 130] if side == "Left" else [-65, -128])
                ):
                    rot = rotate("y", yaw) @ rotate("x", -15)
                    tile = tile_view(
                        (v - eye) * (0.185 / 0.69),
                        normal,
                        (None, faces, c),
                        rot[:, 0],
                        rot[:, 2],
                        np.zeros(3),
                    )
                    px, py = 336 * (2 * j + col), 196 * row
                    img.paste(tile, (px, py))
                    draw.text(
                        (px + 4, py + 5),
                        version + " f" + str(i),
                        fill="white",
                        stroke_width=1,
                        stroke_fill="black",
                    )
        img.save(OUT / (clip + "_fold.jpg"), quality=94)
    with (OUT / "fold.csv").open("w", newline="", encoding="utf8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    compare()
