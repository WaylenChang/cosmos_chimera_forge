"""Paired front and side diagnostics with the original 808B skin and tools."""

from hashlib import sha256
import base64
from PIL import Image, ImageDraw
import motion809_heavy as edit
from motion809_heavy import np, h, OUT
from motion434_screen import fk, skin_mesh
from motion742_check import linear
import motion430_skin as sk


def main():
    rows, doc, arr = edit.load()
    cache = sk.ART / "motion430/skin"
    name = "raster_" + sha256(sk.C.encode()).hexdigest()[:12]
    assert all((cache / (name + ext)).is_file() for ext in (".c", ".dll"))
    draw = sk.renderer()
    sk.W = sk.H = 174
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    deform = linear(names, x, j, w)
    label = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    body = np.tile([136, 161, 181], (len(x), 1))
    for side, c in [("Left", [70, 204, 241]), ("Right", [240, 135, 109])]:
        body[np.char.startswith(label, side) & (~np.char.endswith(label, ("Leg")))] = c
    for r in rows.values():
        if r["clip"] not in {
            "chr_atk_sword_2h_front",
            "chr_atk_sword_2h_sweep",
            "chr_atk_axe_hammer_2h_front",
            "chr_atk_axe_2h_dash",
            "chr_atk_spear_2h_front",
            "chr_atk_spear_2h_dash",
            "chr_def_sword_2h_parry",
            "chr_atk_scythe_whirlwind",
        }:
            continue
        part = h.kit[r["camera"]]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        tri = (
            np.frombuffer(base64.b64decode(part["index"]), "<u2")
            .reshape(-1, 3)
            .astype(int)
        )
        indices = np.ascontiguousarray(np.vstack((faces, tri + len(x))), np.int32)
        c = np.vstack((body, np.tile([255, 208, 80], (len(v), 1))))
        picks = np.array([-12, -6, -3, -1, 0, 1, 3, 5, 8, 12]) + r["event"]
        sheet = Image.new("RGB", (len(picks) * sk.W, sk.H * 4))
        for ver, (label_v, folder) in enumerate((("808B", h.OUT), ("809", OUT))):
            if ver:
                v = edit.resize(r["camera"], r["held"], v)
            src = dict(np.load(folder / r["file"])) if ver else h.readclip(r["clip"])
            q = {key: a[picks * 4] for key, a in src.items()}
            _, delta = fk(doc, arr, q)
            mats = (
                np.stack([delta[n][:, :3] for n in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(picks), -1, 3)
            )
            for i, mat in enumerate(mats):
                points = np.vstack(
                    (deform @ mat, v @ q["rotation"][i].T + q["origin"][i])
                )
                normals = np.zeros_like(points)
                a, b, d = points[indices].transpose(1, 0, 2)
                np.add.at(normals, indices, np.cross(b - a, d - a)[:, None, :])
                normals = sk.unit(normals)
                for angle, (right, front) in enumerate(
                    (([1, 0, 0], [0, 0.06, 1]), ([0, 0, 1], [-1, 0.12, 0]))
                ):
                    tile = sk.tile(
                        draw,
                        points,
                        normals,
                        (None, indices, c),
                        right,
                        front,
                        [0, 1.02, q["hip"][i, 2] + 0.78],
                        5.8 if r["held"] == "spear" else 4.52,
                    )
                    ImageDraw.Draw(tile).text(
                        (5, 4), f"{label_v}    {picks[i]}", fill="white"
                    )
                    sheet.paste(tile, (i * sk.W, (2 * ver + angle) * sk.H))
        sheet.save(OUT / (r["clip"] + ".jpg"), quality=94)
        print(r["clip"], flush=True)


if __name__ == "__main__":
    main()
