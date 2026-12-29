"""Summarize the 752 bare-mesh comparison and the projected sensor clearance."""

from motion753_check import (
    setup,
    data,
    SPECS,
    fk,
    OUT,
    prop,
    np,
    json,
    deform_blocks,
    clone,
    Parts,
    sha256,
)
import csv


def summarize():
    doc, arr, mesh, lab, *_ = setup()
    names, x, n, c, F, j, w = mesh
    summary = []
    for k in SPECS:
        q, g, ev, style, digest, meshhash = data(k)
        r = json.loads((OUT / (k + ".json")).read_bytes())
        ss = [r["arms"][s] for s in ("Left", "Right")]
        assert (
            digest == r["sha256"]
            and meshhash == r["mesh"]
            and not r["intersections"]
            and not r["self_hits"]
        )
        assert sha256(prop.make(style)[0][0].tobytes()).hexdigest() == meshhash
        parts, _ = clone(prop.make.__wrapped__, Model=Parts)(style)
        limits = []
        for part in (4, 5):
            v = 1000 * (parts[part][0] - prop.seat(-1)) @ prop.tilt(-1)
            limits.append((v.min(0), v.max(0)))
        _, d = fk(doc, arr, q)
        mats = np.stack([d[b][:, :3] for b in names], 1)
        mask = np.char.startswith(lab, "RightIndex")
        gaps = []
        for i in [0, ev * 4]:
            v = deform_blocks(mats[i], j[mask], w[mask], x[mask])
            p = (
                ((v - q["origin"][i]) @ q["rotation"][i] - prop.seat(-1))
                @ prop.tilt(-1)
                * 1000
            )
            dist = min(
                np.linalg.norm(np.maximum(0, np.maximum(u - p, p - b)), axis=1).min()
                for u, b in limits
            )
            gaps.append(float(dist))
        summary.append(
            [
                k,
                r["native"],
                r["peak"][0],
                max(abs(t) for s in ss for t in s["roll_deg"]),
                max(s["max_bend_deg"] for s in ss),
                max(s["grip_mm"] for s in ss),
                max(s["grip_interpolated_mm"] for s in ss),
                max(s["axis_deg"] for s in ss),
                ss[0]["min_elbow_drop_mm"],
                ss[1]["min_elbow_drop_mm"],
                *gaps,
            ]
        )
    with (OUT / "summary.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            "clip native peak_deg max_roll_deg max_bend_deg grip_mm midpoint_mm axis_deg left_drop_mm right_drop_mm start_index_decor_bbox_mm event_index_decor_bbox_mm".split()
        )
        writer.writerows(summary)
    print(len(summary), sum(r[1] for r in summary))


if __name__ == "__main__":
    summarize()
