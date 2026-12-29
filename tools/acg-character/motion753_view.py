"""753 full body and grip samples, using the existing project rasterizer."""

from motion753_check import setup, data, SPECS, prop, fk, unit, OUT, sha256, R, np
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
    for k in SPECS:
        q, (p, c, tri), event, style, digest, meshhash = data(k)
        current = prop.make(style)[0]
        assert sha256(current[0].tobytes()).hexdigest() == meshhash
        _, d = fk(doc, arr, q)
        N = len(q["time"])
        peak = int(np.argmax(q["aim"][:, 1]))
        keys = (
            [0, max(0, 4 * event - 8), 4 * event, peak, N - 1]
            if event
            else [0, 60, 118, 178, N - 1]
        )
        if len(set(keys)) != 5:
            keys[-2] = 4 * event + 7
        sheet = Image.new("RGB", (width * 5, height * 5))
        for col, i in enumerate(keys):
            x, n, v, F = pose(q, d, mesh, i)
            o = q["origin"][i]
            M = q["rotation"][i]
            tj = (p @ M.T + o)[tri]
            z = unit(np.cross(tj[:, 1] - tj[:, 0], tj[:, 2] - tj[:, 0]))
            points = np.vstack([x, tj.reshape(-1, 3)])
            normals = np.vstack([n, np.repeat(z, 3, axis=0)])
            faces = np.ascontiguousarray(
                np.vstack([F, len(x) + np.arange(tj.size // 3).reshape(-1, 3)]),
                dtype=np.int32,
            )
            colors = np.vstack([v, np.sqrt(c[tri]).reshape(-1, 3) * 255])
            for row, (yaw, pos, w) in enumerate(
                [
                    (-67, [0, 0.85, 0.21], 3.28),
                    (161, [0, 1.16, 0.12], 1.72),
                    (-77, o + M @ prop.seat(-1), 0.27),
                    (-32, o + M @ (prop.seat(-1) + [0, 0.02, 0.025]), 0.22),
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
                ImageDraw.Draw(a).text((5, 5), style + " " + str(i / 4), fill="white")
                sheet.paste(a, (width * col, height * row))
        sheet.save(OUT / (k + ".jpg"), quality=95)
        print(k, flush=True)


if __name__ == "__main__":
    render()
