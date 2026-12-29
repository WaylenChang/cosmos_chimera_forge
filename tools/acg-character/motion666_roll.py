"""Offline 428 roll audit. Read stored GLB tracks and independently check recorded placements."""

from motion635_audit import ROOT, rows, read, digest, h
from motion434_screen import skin_mesh
from motion449_check import order_all
from motion445_skin import deform_blocks
import numpy as np
import json
import csv
from scipy.spatial.transform import Rotation as R

P = ROOT / "astraArt18/fitting/motion445/amemori_sumiha.glb"
OUT = ROOT / "motion666"
cases = {
    r["clip"]: r for r in rows(ROOT / "motion642/receipt.csv") if "roll" in r["clip"]
}


def tracks(doc, arr, clip):
    (a,) = [a for a in doc["animations"] if a["name"] == clip]
    t = None
    q = {}
    for c in a["channels"]:
        s = a["samplers"][c["sampler"]]
        k = c["target"]
        assert s.get("interpolation", "LINEAR") == "LINEAR"
        time = arr(s["input"]).ravel()
        if q:
            assert np.array_equal(t, time)
        t = time
        q[doc["nodes"][k["node"]]["name"], k["path"]] = arr(s["output"])
    return t, q


def prepare(doc, arr, clip):
    path = ROOT / "motion445/views" / f"{clip}.json"
    assert digest(path) == cases[clip]["sha"]
    frames = read(path)["frames"]
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    t, q = tracks(doc, arr, clip)
    m = h.pose(doc["nodes"], order, q, len(t))
    y = {k: np.array([r["joints"][k][:3] for r in frames]) for k in frames[0]["joints"]}
    return t, q, m, y, inv


def contacts(doc, arr):
    names, x, n, c, f, j, w = skin_mesh(doc, arr)
    tags = np.array(names)[j[np.arange(len(j)), np.argmax(w, axis=1)]]
    v = {}
    for name in ["Head", "Neck", "Spine", "Hips", "Chest", "UpperChest"]:
        v[name] = tags == name
    for side in ("Left", "Right"):
        for name in (
            "LowerArm",
            "UpperArm",
            "Shoulder",
            "LowerLeg",
            "UpperLeg",
            "Foot",
            "Hand",
        ):
            v[side + name] = tags == side + name
        v[side + "Fingers"] = np.isin(
            tags, [side + d + link for d in h.DIGITS for link in h.LINKS]
        )
    for side, label in zip(("Right", "Left"), ("Lug sole", "Lug sole.001")):
        (p,) = [
            doc["meshes"][node["mesh"]]["primitives"][0]
            for node in doc["nodes"]
            if node.get("name") == label
        ]
        count = len(arr(p["attributes"]["POSITION"]))
        v[side + "Sole"] = np.zeros(len(j), bool)
        start = np.flatnonzero(c[:, 0] == 93)[0] if side == "Right" else len(j) - count
        v[side + "Sole"][start : start + count] = True
        assert v[side + "Foot"][v[side + "Sole"]].all()
        v[side + "Foot"][v[side + "Sole"]] = False
    groups = {name: np.flatnonzero(sel) for name, sel in v.items() if sel.any()}
    return names, x, c, f, j, w, groups


def points(m, inv, mesh):
    names, x, c, f, j, w, groups = mesh
    mats = np.stack([m[n] @ inv[n] for n in names], axis=1)[:, :, :3, :]

    def deform(i):
        return deform_blocks(mats[i], j, w, x)

    return deform, mats


def heights(mats, mesh):
    names, x, c, f, j, w, groups = mesh
    out = {k: [] for k in [*groups, "All"]}
    for mat in mats:
        # Only world Y is needed for the floor sweep.
        coeff = np.einsum("nkj,nk->nj", mat[:, 1, :][j], w)
        v = np.einsum("ni,ni->n", coeff[:, :3], x) + coeff[:, 3]
        for k, index in groups.items():
            out[k].append(v[index].min())
        out["All"].append(v.min())
    return {k: np.array(v) * 1000 for k, v in out.items()}


def verify_model(d, a, doc, arr):
    # Do not infer absence of weights from bone labels alone.
    checked = {}
    for label, e, b in [("428", d, a), ("445", doc, arr)]:
        names = [e["nodes"][k]["name"] for k in e["skins"][0]["joints"]]
        ids = [names.index(s + "Toes") for s in h.SIDES]
        for j in ids:
            assert not e["nodes"][e["skins"][0]["joints"][j]].get("children", [])
        n = 0
        for node in e["nodes"]:
            if "mesh" not in node or "skin" not in node:
                continue
            for p in e["meshes"][node["mesh"]]["primitives"]:
                attrs = p["attributes"]
                assert "JOINTS_1" not in attrs
                assert not (
                    np.isin(b(attrs["JOINTS_0"]), ids) & (b(attrs["WEIGHTS_0"]) > 0)
                ).any()
                n += 1
        assert n > 2
        checked[label] = n
    parts = contacts(doc, arr)
    orig = contacts(d, a)
    for actual, expected in zip(parts[:-1], orig[:-1]):
        assert np.array_equal(actual, expected)
    names, x, c, f, j, w, groups = parts
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    assert not (w[j == names.index("Root")] > 0).any()
    assert np.max(np.abs(w.sum(1) - 1)) < 1e-5
    return parts, dict(
        primitives=checked,
        sole_bind_min_mm={
            k: float(1000 * x[g, 1].min())
            for k, g in groups.items()
            if k.endswith("Sole")
        },
        vertex_count=len(j),
    )


def sample(q, n, div):
    # Subdivide glTF LINEAR rotations with spherical interpolation.
    from scipy.spatial.transform import Slerp

    keys = np.arange(n)
    query = np.arange((n - 1) * div + 1) / div
    out = {}
    for k, v in q.items():
        if k[1] == "rotation":
            out[k] = Slerp(keys, R.from_quat(v))(query).as_quat()
        else:
            out[k] = np.stack([np.interp(query, keys, b) for b in v.T], 1)
    return out


def solve(z, live, div):
    from scipy.optimize import minimize

    dense = np.arange(len(z["All"])) / div
    n = int(dense[-1]) + 1
    interp = np.stack(
        [np.interp(dense, np.arange(n), basis) for basis in np.eye(n)], axis=1
    )
    # Bound only existing intersections. Keep clearance for the inverted skull.
    floor = np.maximum.reduce([-z["All"] + 0.3, -z["Head"] + 11, np.zeros(len(dense))])
    floor[: -1 : 4 * div] = np.maximum.reduce(
        [floor[: -1 : 4 * div], -live["All"] + 0.3, -live["Head"] + 11]
    )

    # The lift complements the clip rather than solving another gait. Limit
    # high-frequency changes with squared second and third differences.
    def penalty(k):
        a = np.diff(np.eye(n), n=k, axis=0)
        return a.T @ a

    H = np.eye(n) + 1 * penalty(1) + 170 * penalty(2) + 600 * penalty(3)
    # Avoid a discontinuity between the repeated entry and exit.
    pad = np.eye(n)[0] - np.eye(n)[-1]
    mask = floor > 0
    A = interp[mask]
    b = floor[mask]
    scale = 2000.0
    fit = minimize(
        lambda x: x @ H @ x * 0.5 / scale,
        np.full(n, floor.max() + 1),
        jac=lambda x: H @ x / scale,
        bounds=[(0, None)] * n,
        constraints=[
            dict(type="ineq", fun=lambda x: A @ x - b, jac=lambda x: A),
            dict(type="eq", fun=lambda x: pad @ x, jac=lambda x: pad),
        ],
        method="SLSQP",
        options={"ftol": 1e-9, "maxiter": 800},
    )
    assert fit.success and (interp @ fit.x - floor).min() > -1e-4, fit.message
    return fit.x


def examine(doc, arr, d, a, mesh, clip, div):
    t, q, m, y, inv = prepare(doc, arr, clip)
    assert np.max(np.abs(t * 120 - np.arange(len(t)))) < 1e-4
    assert np.max(np.abs(m["Root"][:, 1, :3] - [0, 1, 0])) < 1e-6
    ts, src = tracks(d, a, clip)
    changed = [k for k in q if not np.array_equal(src[k], q[k])]
    assert all(
        k[1] == "rotation"
        and k[0].startswith(("Left", "Right"))
        and any(s in k[0] for s in ["UpperArm", "LowerArm", "Hand", *h.DIGITS])
        for k in changed
    )
    assert np.array_equal(t, ts)
    order, _, _ = h.rig(doc, arr)
    order_all(doc, order)
    frames = read(ROOT / "motion445/views" / f"{clip}.json")["frames"]
    recorded = {k: v[:-1:4] for k, v in q.items()}
    for bone in y:
        recorded[bone, "rotation"] = np.array([r["joints"][bone][3:] for r in frames])
    rm = h.pose(doc["nodes"], order, recorded, len(frames))
    residual = max(np.max(abs(v[:, 1] - rm[k][:, 1, 3])) for k, v in y.items()) * 1000
    assert residual < 0.1, residual
    live = heights(points(rm, inv, mesh)[1], mesh)
    raw = sample(q, len(t), div)
    dense = h.pose(doc["nodes"], order, raw, (len(t) - 1) * div + 1)
    z = heights(points(dense, inv, mesh)[1], mesh)
    lift = solve(z, live, div)
    hip = q["Hips", "translation"].copy()
    hip[:, 1] += lift / 1000
    assert np.array_equal(hip[:, [0, 2]], q["Hips", "translation"][:, [0, 2]])
    actual = (hip[:, 1].astype(float) - q["Hips", "translation"][:, 1]) * 1000
    result = np.interp(np.arange(len(z["All"])) / div, np.arange(len(lift)), actual)
    assert (z["All"] + result).min() >= 0 and (live["All"] + actual[:-1:4]).min() >= 0
    assert max(abs(np.diff(lift, 2))) < 2 and max(abs(np.diff(lift))) < 7
    np.savez(OUT / (clip + ".npz"), time=t, hip=hip)
    toe = "LeftToes"
    ref = (
        R.from_matrix(inv["LeftFoot"][:3, :3]).inv()
        * R.from_quat(q[toe, "rotation"])
        * R.from_matrix(inv[toe][:3, :3])
    )
    pitch = np.degrees(ref.as_rotvec())[:, 0]
    rows_ = []
    for i in range(len(result)):
        line = {
            "k120": i / div,
            "frame30": i / div / 4,
            "lift_mm": result[i],
            "before_mm": z["All"][i],
            "after_mm": z["All"][i] + result[i],
            "lowest": min(z, key=lambda k: z[k][i]),
        }
        line.update({k + "_mm": v[i] for k, v in z.items() if k != "All"})
        if i % div == 0:
            line["LeftToes_rest_X_deg"] = pitch[i // div]
        if i % (4 * div) == 0 and i + 1 < len(result):
            j = i // (4 * div)
            line.update(
                {
                    "live445_before_mm": live["All"][j],
                    "projected_after_mm": live["All"][j] + result[i],
                    "live445_lowest": min(live, key=lambda k: live[k][j]),
                }
            )
        rows_.append(
            {
                k: round(float(v), 4) if not isinstance(v, str) else v
                for k, v in line.items()
            }
        )
    with (OUT / (clip + ".csv")).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows_[0].keys())
        writer.writeheader()
        writer.writerows(rows_)
    pulse = 48 if clip == "chr_roll_dodge" else 32
    detail = {
        k: dict(
            before=float(v.min()),
            after=float((v + result).min()),
            k120=float(v.argmin() / div),
        )
        for k, v in z.items()
    }
    print(
        clip,
        "mounted center error",
        round(float(residual), 5),
        "before / after",
        np.round(
            [
                z["All"].min(),
                (z["All"] + result).min(),
                live["All"].min(),
                (live["All"] + actual[:-1:4]).min(),
            ],
            3,
        ),
        "peak acceleration of correction",
        round(float(abs(np.diff(lift, n=2)).max() * 14.4), 2),
        "max step",
        round(float(abs(np.diff(lift)).max()), 2),
        flush=True,
    )
    print("lift", np.round(lift[::2], 1), flush=True)
    upper_leg_span_mm = {
        s: (np.ptp(q[s + "UpperLeg", "translation"], axis=0) * 1000).tolist()
        for s in h.SIDES
    }
    return dict(
        keys=len(t),
        subdivision=div,
        upper_leg_span_mm=upper_leg_span_mm,
        changed445=len(changed),
        mounted_center_y_residual_mm=float(residual),
        toe_pitch_deg=pitch[pulse - 4 : pulse + 5].tolist(),
        left_sole_at_pulse_mm=float(z["LeftSole"][pulse * div]),
        left_sole_after_at_pulse_mm=float((z["LeftSole"] + result)[pulse * div]),
        lift_max_mm=float(lift.max()),
        lift_step_mm=float(abs(np.diff(lift)).max()),
        lift_second_difference_mm=float(abs(np.diff(lift, 2)).max()),
        live_before_mm=float(live["All"].min()),
        live_projected_mm=float((live["All"] + actual[:-1:4]).min()),
        regions_mm=detail,
    )


def run():
    OUT.mkdir(exist_ok=True)
    assert digest(P) == read(P.parent / "445.json")["inputs"][P.name]
    assert digest(h.SRC / P.name) == h.MODEL
    _, doc, arr = h.read(P)
    _, d, a = h.read(h.SRC / P.name)
    mesh, summary = verify_model(d, a, doc, arr)
    print(summary, flush=True)
    summary["clips"] = {clip: examine(doc, arr, d, a, mesh, clip, 4) for clip in cases}
    (OUT / "audit.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run()
