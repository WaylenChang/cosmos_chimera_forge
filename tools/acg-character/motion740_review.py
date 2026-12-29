import sys
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
from motion711_check import tile_view, pose
from motion740_candidate import unit, OUT, CLIPS, setup, fk, prop
import json
import numpy as np
from motion702_contact import groups
from motion434_screen import skin_mesh
from motion445_skin import deform_blocks
from motion675_skin import hits
from motion610_verify import broad


def load(ctx, name):
    return dict(
        np.load(OUT / ("body" if name in CLIPS else "transitions") / (name + ".npz"))
    )


def run(items):
    ctx = setup()
    mesh = skin_mesh(*ctx[:2])
    op, oc, idx = prop.geometry()

    def render(sheet, row, col, q, d, i, label, detail):
        v, n, c, f = pose(q, d, mesh, i)
        o, M = q["origin"][i], q["rotation"][i]
        p = op @ M.T + o
        a, b, g = p[idx].transpose(1, 0, 2)
        nn = unit(np.cross(b - a, g - a))
        V = np.vstack([v, p])
        N = np.vstack([n, np.repeat(nn, 3, axis=0)])
        C = np.vstack([c, (oc.clip(0, 1) ** 0.4545) * 255])
        indices = np.ascontiguousarray(np.vstack([f, idx + len(v)]), dtype=np.int32)
        opts = [
            (8, [0, 0.84, q["hip"][i, 2] + 0.15], 3.31),
            (-79, [0, 0.92, q["hip"][i, 2] + 0.40], 3.18),
            (-65, o - 0.201 * M[:, 1], 0.39),
            (68, o + 0.145 * M[:, 1], 0.39),
        ]
        for j, (yaw, anchor, width) in enumerate(opts if detail else opts[:2]):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            if j >= 2:
                axis = M @ axis
            tile = tile_view(
                (V - anchor) * (0.185 / width),
                N,
                (None, indices, C),
                axis[:, 0],
                axis[:, 2],
                np.zeros(3),
            )
            ImageDraw.Draw(tile).text(
                (4, 3),
                label + " " + ("front", "profile", "right", "left")[j],
                fill="white",
            )
            if detail:
                sheet.paste(tile, (336 * j, 196 * row))
            else:
                sheet.paste(tile.resize((218, 127)), (218 * (2 * col + j), 127 * row))

    if items == ["bridges"]:
        sheet = Image.new("RGB", (218 * 6, 127 * 10))
        for row, path in enumerate(sorted((OUT / "transitions").glob("*.npz"))):
            q = load(ctx, path.stem)
            _, d = fk(*ctx[:2], q)
            for col, i in enumerate((0, len(q["time"]) // 2, -1)):
                render(sheet, row, col, q, d, i, path.stem.split("2h_")[1], False)
        sheet.save(OUT / "bridges.jpg", quality=94)
        return

    for k in items:
        q = load(ctx, k)
        _, d = fk(*ctx[:2], q)
        detail = Image.new("RGB", (336 * 4, 196 * 6))
        p = min(len(q["time"]) - 1, 48 if k.endswith(("front", "dash")) else 56)
        for r, i in enumerate(
            [0, p // 2, p - 6, p, min(len(q["time"]) - 1, p + 10), len(q["time"]) - 1]
        ):
            render(detail, r, 0, q, d, i, k.rsplit("_", 1)[-1] + " " + str(i / 4), True)
        detail.save(OUT / (k + ".jpg"), quality=94)


def check(names0):
    ctx = setup()
    geometry = prop.geometry()
    names, x, _, _, faces, j, w = skin_mesh(*ctx[:2])
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    chunks, pairs = groups((names, x, None, faces, j, w, None))
    report = {}

    for name in names0:
        q = load(ctx, name)
        _, d = fk(*ctx[:2], q)
        mats = np.stack([d[key][:, :3] for key in names], axis=1)
        contact = {}
        low = []
        for i, mat in enumerate(mats):
            v = deform_blocks(mat, j, w, x)
            low.append(float(v[:, 1].min() * 1000))
            a = hits(v, chunks, pairs)
            tool = (v - q["origin"][i]) @ q["rotation"][i]
            other = broad(tool, faces, labels, geometry)
            if a or other:
                contact[i] = {"body": a, "tool": other}
        report[name] = dict(
            samples=len(mats),
            intersections=contact,
            lowest_mm=min(low),
            largest_gap_mm=max(low),
        )
        (OUT / (name + "_contact.json")).write_text(
            json.dumps(report[name], indent=2, default=int)
        )
        print(
            name,
            len(mats),
            len(contact),
            list(contact.items())[:1],
            min(low),
            max(low),
            flush=True,
        )


if __name__ == "__main__":
    labels = sys.argv[1:] or list(CLIPS)
    run(labels)
    if labels != ["bridges"]:
        check(labels)
    if not sys.argv[1:]:
        run(["bridges"])
        check([p.stem for p in (OUT / "transitions").glob("*.npz")])
