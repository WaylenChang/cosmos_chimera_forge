"""Measure FK after 707 application, evaluate the fitted body and draw diagnostic views."""

import motion711_body as b
from motion711_body import P, OUT, prop, K, R, norm, unit, dot
from motion462_verify import pose, skin_mesh, overlap
from motion432_fist import tile_view
import motion675_skin as skin
import numpy as np
import json
import sys
from PIL import Image, ImageDraw


def limits(v):
    return [round(float(np.min(v)), 3), round(float(np.max(v)), 3)]


def report(w, k, M, origin, side):
    s = 1 if side == "Left" else -1

    def pt(key):
        return w[side + key][:, :3, 3]

    A, E, W = [pt(k) for k in ("UpperArm", "LowerArm", "Hand")]
    F, H = [
        w[side + t][:, :3, :3] @ b.inv[side + t][:3, :3] for t in ("LowerArm", "Hand")
    ]
    f, u = unit(W - E), unit(E - A)
    thumb = F[:, :, 2]
    plane = (
        np.degrees(
            np.arctan2(
                dot(np.cross(-u, thumb), f), dot(-u, thumb) + dot(u, f) * dot(thumb, f)
            )
        )
        * s
    )
    station = s * (0.16 if k == b.guard.P else (0.145 if s > 0 else 0.201))
    local, palm = prop.palm(s)
    local[1] = 0
    reconstructed = W - H @ (palm.T @ local)
    axis = H @ palm[1]
    offset = norm(reconstructed - (origin + M[:, :, 1] * station))
    return dict(
        plane=limits(plane),
        wrist=limits(b.angle(H[:, :, 0] * s, f)),
        flex=limits(b.angle(u, f)),
        axis_dot=limits(dot(axis, M[:, :, 1])),
        axial_error_deg=limits(
            np.degrees(np.arccos(np.abs(dot(axis, M[:, :, 1])).clip(0, 1)))
        ),
        grip_mm=limits(offset * 1000),
    )


def run(full):
    b.setup()
    if full:
        skin.PACK = P / "motion630/667/gear"
        skin.setup()
        mesh = skin_mesh(b.d, b.a)
        names, x, _, _, faces, j, weight = mesh
        labels = np.asarray(names)[j[np.arange(len(j)), weight.argmax(1)]]
        geom = prop.geometry()
        op, oc, idx = geom
        mask = {
            s + d: np.flatnonzero(np.char.startswith(labels, s + d))
            for s in ("Left", "Right")
            for d in ("Thumb", "Index", "Middle", "Ring", "Little")
        }
    results = {}
    for k in K:
        q, t, origin, M = b.sample(k)
        rec = {}
        for step in ("initial", "solved"):
            if step == "solved":
                qfile = np.load(OUT / "body" / (k + ".npz"))
                rec["step_peak_degrees"] = {}
                rec["endpoint_deg"] = {}
                for bone in set(qfile) - {"time"}:
                    q[bone, "rotation"] = v = qfile[bone]
                    rec["endpoint_deg"][bone] = round(
                        float(
                            np.degrees(
                                (
                                    R.from_quat(v[0]) * R.from_quat(v[-1]).inv()
                                ).magnitude()
                            )
                        ),
                        3,
                    )
                    rec["step_peak_degrees"][bone] = round(
                        float(
                            np.degrees(
                                (
                                    R.from_quat(v[1:]) * R.from_quat(v[:-1]).inv()
                                ).magnitude()
                            ).max()
                        ),
                        3,
                    )
            w = b.pose(b.d["nodes"], b.order, q, len(t))
            rec[step] = {s: report(w, k, M, origin, s) for s in ("Left", "Right")}
        results[k] = rec
        print(
            k,
            max(rec["step_peak_degrees"].values()),
            [(r["plane"], r["grip_mm"], r["wrist"]) for r in rec["solved"].values()],
            flush=True,
        )
        if not full:
            continue
        delta = {bone: w[bone] @ b.inv[bone] for bone in names}
        rec.update(body_hits={}, tool_hits={})
        nearest = []
        f0 = 12 if k.endswith(("front", "block", "dash")) else 14
        frame_ids = [0, 4 * f0, 4 * round((len(t) - 1) * 0.75 / 4), len(t) - 1]
        sheet = Image.new("RGB", (4 * 336, 196 * len(frame_ids)), (12, 16, 24))
        draw = ImageDraw.Draw(sheet)
        tip = origin + M[:, :, 1] * op[:, 1].max()
        rec["reference_frame_30hz"] = f0
        rec["tip_m"] = tip[f0 * 4].tolist()
        rec["tip_velocity_mps"] = ((tip[f0 * 4 + 1] - tip[f0 * 4 - 1]) * 60).tolist()

        def draw_frame(row, i):
            p = op @ M[i].T + origin[i]
            tris = p[idx]
            nn = unit(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]))
            indices = np.concatenate([faces, idx + len(v)])
            V, N, C = (
                np.vstack([v, p]),
                np.vstack([n, np.repeat(nn, 3, axis=0)]),
                np.vstack([c, (oc.clip(0, 1) ** 0.4545) * 255]),
            )
            for col, (yaw, anchor, span) in enumerate(
                [
                    (8, [0, 0.83, origin[i, 2]], 3.02),
                    (-78, [0, 0.92, origin[i, 2] + 0.3], 2.95),
                    (-65, origin[i] - 0.201 * M[i, :, 1], 0.35),
                    (68, origin[i] + 0.145 * M[i, :, 1], 0.35),
                ]
            ):
                axis = R.from_euler("y", yaw, degrees=True).as_matrix()
                if col >= 2:
                    axis = M[i] @ axis
                tile = tile_view(
                    (V - anchor) * (0.185 / span),
                    N,
                    (None, indices, C),
                    axis[:, 0],
                    axis[:, 2],
                    np.zeros(3),
                )
                sheet.paste(tile, (336 * col, 196 * row))
                draw.text(
                    (336 * col + 5, 196 * row + 4),
                    str(i / 4) + " " + ("front", "profile", "right", "left")[col],
                    fill="white",
                )

        for i in range(len(t)):
            if i % 4 == 0 or i in frame_ids:
                v, n, c, faces = pose(q, delta, mesh, i)
            else:
                v = skin.deform_blocks(
                    np.stack([delta[z][i, :3] for z in names]), j, weight, x
                )
            if i in frame_ids:
                draw_frame(frame_ids.index(i), i)
            a = skin.hits(v, *skin.surface[-2:])
            if a:
                rec["body_hits"][i] = a
            local = (v - origin[i]) @ M[i]
            nearest.append(
                {
                    digit: 1000 * (norm(local[ids][:, [0, 2]]).min() - prop.GRIP)
                    for digit, ids in mask.items()
                }
            )
            if i % 4 == 0:
                hit = overlap(local, faces, labels, geom)
                if hit:
                    rec["tool_hits"][i] = hit
        rec["digit_gap_mm"] = {d: limits([n[d] for n in nearest]) for d in mask}
        sheet.save(OUT / (k + ".jpg"), quality=92)
        print(
            "hits",
            len(rec["body_hits"]),
            len(rec["tool_hits"]),
            "gap",
            limits(list(rec["digit_gap_mm"].values())),
            flush=True,
        )
        (OUT / "validation.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    run("quick" not in sys.argv)
