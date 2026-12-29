"""763 428 old and new right eye, face clearance and grips, using the existing project rasterizer."""

from motion763_check import (
    setup,
    data,
    SPECS,
    prop,
    fk,
    unit,
    SOURCE as OUT,
    sha256,
    R,
    np,
)
from motion517_fit import mesh as part
from motion752_body import prop as oldprop, OUT as original
from motion462_verify import pose
import motion430_skin as sk
from PIL import Image, ImageDraw


def render():
    doc, arr, mesh, *_ = setup()
    ident = "raster_" + sha256(sk.C.encode()).hexdigest()[:12]
    assert all(
        (sk.ART / "motion430/skin" / (ident + suffix)).is_file()
        for suffix in (".c", ".dll")
    )
    draw = sk.renderer()
    width, height = sk.W, sk.H
    detail = []
    for node in doc["nodes"]:
        name = node.get("name", "")
        tone = {
            "Pupil": [21, 23, 39],
            "Iris": [162, 76, 48],
            "Brow": [42, 24, 17],
            "Winged eyelid": [41, 28, 36],
            "Almond sclera": [255, 250, 237],
            "Catchlight": [255, 255, 255],
            "Iris rim": [39, 21, 30],
            "Upper lip": [191, 132, 127],
            "Lower lip": [220, 148, 142],
            "Lower lash": [50, 39, 36],
        }.get(name.split(".")[0])
        if tone is not None:
            xx, nn, _, _, ff = part(doc, arr, name)
            detail.append((xx, nn, ff, tone))
    for k in SPECS:
        q, (p, c, tri), event, style, digest, meshhash = data(k)
        current = prop.make(style)[0]
        assert sha256(current[0].tobytes()).hexdigest() == meshhash
        n = SPECS[k][0]
        keys = [
            0,
            event - (8 if style == "sniper" else 3),
            event,
            event + 2,
            event + 8,
            n - 1,
        ]
        sheet = Image.new("RGB", (width * (len(keys) + 1), height * 7))
        fixed = q
        legacy = dict(np.load(original / "body" / f"{k}_{4 * n - 3}.npz"))
        for col, t in enumerate([event, *keys]):
            q = legacy if col == 0 else fixed
            p, c, tri = oldprop.make(style)[0] if col == 0 else current
            _, d = fk(doc, arr, q)
            i = t * 4
            x, normals, v, F = pose(q, d, mesh, i)
            H = d["Head"][i]
            o = q["origin"][i]
            M = q["rotation"][i]
            X = [x]
            N = [normals]
            V = [v]
            F0 = [F]
            base = len(x)
            for xx, nn, ff, tone in detail:
                X.append(xx @ H[:3, :3].T + H[:3, 3])
                N.append(nn @ H[:3, :3].T)
                V.append(np.tile(tone, (len(xx), 1)))
                F0.append(ff.astype(np.int32) + base)
                base += len(xx)
            x, n, v, F = map(np.vstack, (X, N, V, F0))
            tj = (p @ M.T + o)[tri]
            z = unit(np.cross(tj[:, 1] - tj[:, 0], tj[:, 2] - tj[:, 0]))
            points = np.vstack([x, tj.reshape(-1, 3)])
            normals = np.vstack([n, np.repeat(z, 3, axis=0)])
            faces = np.ascontiguousarray(
                np.vstack([F, len(x) + np.arange(tj.size // 3).reshape(-1, 3)]),
                dtype=np.int32,
            )
            colors = np.vstack([v, np.sqrt(c[tri]).reshape(-1, 3) * 255])
            optics = o + M @ (
                np.array([0, 0.184, -0.110]) if col == 0 else prop.EYEPIECE
            )
            centre = H[:3, :3] @ np.array([0, 1.51, 0.07]) + H[:3, 3]
            for row, (yaw, pos, w) in enumerate(
                [
                    (-69, [0, 0.85, 0.21], 3.28),
                    (17, [0, 1.30, 0.12], 1.36),
                    (-74, centre, 0.84),
                    (-90, optics, 0.52),
                    (-23, centre, 0.61),
                    (-77, o + M @ prop.seat(-1), 0.32),
                    (58, o + M @ prop.seat(1), 0.32),
                ]
            ):
                ax = R.from_euler("y", yaw, degrees=True).as_matrix()
                if row > 1:
                    ax = M @ ax
                a = sk.tile(
                    draw,
                    points,
                    normals,
                    (None, faces, colors),
                    ax[:, 0],
                    ax[:, 2],
                    pos,
                    w,
                )
                ImageDraw.Draw(a).text(
                    (5, 5),
                    ("752" if not col else "763") + " f" + str(i / 4),
                    fill="white",
                )
                sheet.paste(a, (width * col, height * row))
        sheet.save(OUT / (k + ".jpg"), quality=95)
        print(k, flush=True)


if __name__ == "__main__":
    render()
