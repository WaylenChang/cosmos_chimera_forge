"""Show the actor's upper arm and chest in the return to ready."""

from PIL import Image, ImageDraw
from motion672_audit import OUT, CLIP, setup, fk, mesh, posed, normals, tile, geometry
import numpy as np
import motion430_skin as sk


def main():
    doc, arr, src, _, _ = setup()
    image = Image.new("RGB", (7 * 238, 4 * 238))
    samples = [0, 22, 24, 26, 28, 30, 33]
    draw = sk.renderer()
    sk.W = sk.H = 238
    geo = mesh(doc, src, "Fitting surface")
    x, N, j, w, f = geo
    names = np.array([doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]])
    region = names[j[np.arange(len(x)), w.argmax(1)]]
    color = np.tile([195, 211, 225], (len(x), 1))
    color[region == "LeftUpperArm"] = [105, 186, 231]
    color[region == "LeftLowerArm"] = [131, 220, 220]
    p, c, faces = geometry()["staff"]
    for i, folder in enumerate([OUT, OUT / "clearance"]):
        q = dict(np.load(folder / f"body/{CLIP}_133.npz"))
        m, d = fk(doc, arr, q)
        for a, s in enumerate(samples):
            t = s * 4
            M = np.stack([d[k][t] for k in names])
            v, B = posed(M, geo)
            body = (v, sk.unit(np.einsum("ijk,ik->ij", B, N)), color, f)
            tool = (
                p @ q["rotation"][t].T + q["origin"][t],
                normals(p, faces) @ q["rotation"][t].T,
                np.sqrt(c) * 255,
                faces,
            )
            center = m["LeftUpperArm"][t, :3, 3] + [0, -0.10, 0.07]
            for b, (eye, right) in enumerate(
                [([1, -0.22, 0.27], [0, 0, -1]), ([0.3, -0.87, 0.54], [1, 0, 0])]
            ):
                img = tile(draw, [body, tool], eye, right, center, 0.39)
                ImageDraw.Draw(img).text(
                    (6, 6), ("A" if i == 0 else "B") + f" f{s}", fill="white"
                )
                image.paste(img, (238 * a, 238 * (2 * i + b)))
    image.save(OUT / "recovery.jpg", quality=95)


if __name__ == "__main__":
    main()
