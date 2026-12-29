"""Check actual staff, sight, arc, grip and 647 phase correspondence on 667."""

import csv
from hashlib import sha256
from base64 import b64decode
import json
import numpy as np
from motion429_hands import BASE, SRC, MODEL, check

from motion653_inspect import tile
from PIL import Image, ImageDraw
import motion430_skin as sk
from human_deformation import read
from motion665_study import tracks, err, rig
from motion434_screen import fk
from motion614_prop import geometry, GRIP, FOCUS
from scipy.spatial.transform import Rotation as R
from motion517_fit import hand_mesh, mesh, parts, posed, normals
import motion431_contact as contact
from motion653_inspect import smooth, blocked

from motion430_fist import surface, deform, candidates, intersections
from motion433_guard import degrees
from motion635_audit import axis_rotation
from motion429_hands import SIDES, DIGITS
from motion430_skin import unit

CLIP = "chr_atk_ranged_arc"
STAGE = BASE / "astraArt18/fitting/motion667"
DIR = BASE / "motion619"

OUT = BASE / "motion672"
OUT.mkdir(exist_ok=True)


def grip(s, doc, src):
    x, n, j, w, f = hand_mesh(doc, src, s)
    labels = np.array([doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]])
    region = labels[j[np.arange(len(x)), w.argmax(1)]]
    code = [s + "Hand"] + [s + k + "Distal" for k in DIGITS]
    tags = np.zeros(len(f), np.int32)
    for a, key in enumerate(code):
        tags[region[f[:, 0]] == key] = a + 1
    return (x, n, j, w, f), tags


def distances(hand, tags, A, center, rot, geo, measure):
    v = (posed(A, hand)[0] - center) @ rot
    x, _, f = geo
    out = measure(
        np.ascontiguousarray(v, float),
        np.ascontiguousarray(hand[-1], np.int32),
        tags,
        x[f[:32]],
        7,
    )
    return np.sqrt(out[:, 0]) * 1000


def table(filename, rows):
    with (OUT / (filename + ".csv")).open("w", encoding="utf8", newline="") as fout:
        w = csv.DictWriter(fout, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def setup():
    raw, doc, arr = read(STAGE / "amemori_sumiha.glb")
    q = tracks(doc, arr, CLIP)
    design = dict(np.load(BASE / f"motion614/body/{CLIP}_133.npz"))
    room = dict(np.load(DIR / (CLIP + ".npz")))
    play = json.loads((DIR / f"views/{CLIP}.json").read_bytes())
    frames = play["frames"]
    pins = json.loads((STAGE / "667.json").read_bytes())["inputs"]
    js = (STAGE / "studio.js").read_bytes()
    check(
        sha256(js).hexdigest() == pins["studio.js"]
        and sha256(raw).hexdigest() == pins["amemori_sumiha.glb"],
        "667",
    )
    check(sha256((SRC / "amemori_sumiha.glb").read_bytes()).hexdigest() == MODEL, "428")
    src = smooth(doc, arr, js.decode())
    pack = json.loads(js.split(b"const props619=")[1].split(b";", 1)[0])
    check(pack["tracks"][CLIP]["held"] == "staff", "Prop")
    geo = geometry()["staff"]
    for k, v, dtype in zip(["position", "color", "index"], geo, ["<f4", "<f4", "<u2"]):
        check(
            np.array_equal(
                np.frombuffer(b64decode(pack["parts"]["staff"][k]), dtype=dtype),
                v.astype(dtype).ravel(),
            ),
            k,
        )
    pose = np.array(pack["tracks"][CLIP]["pose"])
    check(all(np.array_equal(v, room[k]) for k, v in design.items()), "619 data")
    check(
        np.allclose(pose[:, :3], design["origin"], atol=1e-6)
        and np.allclose(
            R.from_quat(pose[:, 3:]).as_matrix(), design["rotation"], atol=1e-6
        ),
        "Mounted pose",
    )
    check(
        np.allclose(q["hip"], room["hip"], atol=1e-6)
        and np.array_equal(q["time"], room["time"]),
        "Continuity",
    )
    m, d = fk(doc, arr, q)
    joint_error = max(float(err(q[k], design[k]).max()) for k in rig["core"])
    capture_error = max(
        float(err(q[k][:-1:4], np.array([f["joints"][k][3:] for f in frames])).max())
        for k in rig["core"]
    )
    staff = (
        np.array([f["objects"]["staff"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    check(
        np.allclose(staff[:, :3, :3], room["rotation"][:-1:4])
        and np.allclose(staff[:, :3, 3], room["origin"][:-1:4]),
        "619 capture",
    )
    return (
        doc,
        arr,
        src,
        room,
        dict(
            sha=sha256(raw).hexdigest(),
            script_sha=sha256(js).hexdigest(),
            joint_error_deg=joint_error,
            capture_error_deg=capture_error,
            samples=len(pose),
            capture=len(frames),
        ),
    )


def compare(doc, arr, q, k):
    m, d = fk(doc, arr, q)
    source = list(
        csv.DictReader((BASE / "motion647/observations.csv").open(encoding="utf-8-sig"))
    )
    rows = []
    for a in source:
        if a["clip"] != CLIP:
            continue
        i = 4 * int(a["design_key"])
        r = {
            name: a[name]
            for name in (
                "url",
                "f30",
                "phase",
                "A_shoulder",
                "A_elbow",
                "A_wrist",
                "A_evidence",
                "B_evidence",
                "cue",
                "cue_kind",
                "uncertainty",
                "design_key",
            )
        }
        for side in SIDES:
            S, E, W = [m[side + b][i, :3, 3] for b in ("UpperArm", "LowerArm", "Hand")]
            r[side + "_upper_mm"] = " ".join(
                str(round(float(v * 1000), 2)) for v in E - S
            )
            r[side + "_reach_mm"] = " ".join(
                str(round(float(v * 1000), 2)) for v in W - S
            )
            r[side + "_elbow_deg"] = round(degrees(S - E, W - E), 2)
            if k == "619":
                check(
                    np.max(
                        abs(
                            np.fromstring(a["design_" + side + "_reach_mm"], sep="/")
                            - 1000 * (W - S)
                        )
                    )
                    < 1,
                    "647",
                )
        r["aim_deg"] = round(float(np.rad2deg(np.arcsin(q["aim"][i, 1]))), 2)
        r["focus_height_m"] = round(float(q["muzzle"][i, 1]), 4)
        rows.append(r)
    table(k + "_comparison", rows)
    return len(rows)


def analyze(doc, arr, src, q, k):
    m, d = fk(doc, arr, q)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    A = np.stack([d[b] for b in names], axis=1)
    p, c, f = geometry()["staff"]
    measure = contact.binary()
    checks = {}
    rows = []
    folds = {}
    samples = [0, 36, 60, 72, 84, 96, 132]
    draw = sk.renderer()
    sk.W = sk.H = 240
    sheet = Image.new("RGB", (len(samples) * sk.W, 6 * sk.H))
    for mode, act in [("raw", arr), ("viewer", src)]:
        hands = {s: grip(s, doc, act) for s in SIDES}
        gloves = {s: [mesh(doc, act, t) for t in parts(s)] for s in SIDES}
        for side in SIDES:
            g, labels, groups, x = surface(doc, act, side)
            for i in samples:
                v = deform(groups, dict(zip(names, A[i])), len(x))
                cross = intersections(v, g, labels, candidates(v, g))
                if cross:
                    folds[f"{mode}_{side}_{i}"] = dict(cross)
        for i, M in enumerate(A):
            center = q["origin"][i]
            r = q["rotation"][i]
            for side in SIDES:
                hand, tags = hands[side]
                gap = distances(hand, tags, M, center, r, (p, c, f), measure)
                record = dict(frame=i / 4, side=side, mode=mode)
                record.update(
                    {
                        key: round(float(v), 5)
                        for key, v in zip(["other", "palm", *DIGITS], gap)
                    }
                )
                record["glove"] = round(
                    float(
                        min(
                            distances(
                                gl,
                                np.zeros(len(gl[-1]), np.int32),
                                M,
                                center,
                                r,
                                (p, c, f),
                                measure,
                            )[0]
                            for gl in gloves[side]
                        )
                    ),
                    5,
                )
                rows.append(record)
                if mode == "viewer" and i in samples:

                    def plot(geo, hue):
                        v, B = posed(M, geo)
                        nv = np.einsum("ijk,ik->ij", B, geo[1])
                        return (
                            (v - center) @ r,
                            sk.unit(nv @ r),
                            np.tile(hue, (len(v), 1)),
                            geo[-1],
                        )

                    block = plot(hand, [246, 179, 126])
                    tool = (p, normals(p, f), np.sqrt(c[:, :3]) * 255, f)
                    thumb = 1 if side == "Left" else -1
                    worn = [plot(gl, [52, 62, 79]) for gl in gloves[side]]
                    for row, (eye, right) in enumerate(
                        [
                            ([0, -1, 0.005], [1, 0, 0]),
                            ([0.15, 0.15, 1], [1, 0, 0]),
                            ([-1 * thumb, 0.1, -0.17], [0, 0, thumb]),
                        ]
                    ):
                        img = tile(
                            draw,
                            [block, tool] + (worn if row == 2 else []),
                            eye,
                            right,
                            [0, GRIP[side], 0],
                            0.175,
                        )
                        ImageDraw.Draw(img).text(
                            (6, 6), side + f"  f{i / 4:g}", fill="white"
                        )
                        sheet.paste(
                            img,
                            (
                                samples.index(i) * sk.W,
                                (row + 3 * (side == "Right")) * sk.H,
                            ),
                        )
    table(k + "_grip_mm", rows)
    sheet.save(OUT / (k + "_hands.jpg"), quality=94)
    checks["folds"] = folds
    for side in SIDES:
        for mode in ["raw", "viewer"]:
            selected = [a for a in rows if a["side"] == side and a["mode"] == mode]
            checks[side + mode] = {
                key: [min(a[key] for a in selected), max(a[key] for a in selected)]
                for key in ["other", "palm", *DIGITS, "glove"]
            }
        up, lo, hand = [side + b for b in ("UpperArm", "LowerArm", "Hand")]
        axis = unit(np.array([0.188 * (1 if side == "Left" else -1), -0.006, 0]))

        def rel(a, b):
            return R.from_matrix(d[a][:, :3, :3].transpose(0, 2, 1) @ d[b][:, :3, :3])

        swing, spin = axis_rotation(rel(lo, hand), axis)
        _, roll = axis_rotation(rel(up, lo), axis)
        checks[side] = dict(
            wrist_peak_deg=float(np.rad2deg(swing.magnitude().max())),
            spin_peak_deg=float(np.rad2deg(abs(spin).max())),
            roll_range_deg=np.rad2deg([min(roll), max(roll)]).tolist(),
        )
    i = int(q["spawn_frame"]) * 4
    target = q["target"]
    direction = q["aim"][i]
    time = float(q["flight_time"])
    point = q["origin"][i] + q["rotation"][i] @ FOCUS
    v = q["velocity"]
    hit = point + v * time - [0, 4.905 * time * time, 0]
    checks["flight"] = dict(
        origin=point.tolist(),
        angle=float(np.rad2deg(np.arcsin(direction[1]))),
        direction=direction.tolist(),
        velocity=v.tolist(),
        time=time,
        target=target.tolist(),
        error_mm=float(1000 * np.linalg.norm(hit - target)),
        aim_error_deg=degrees(v, direction),
        apex_y_m=float(point[1] + v[1] ** 2 / 19.62),
        head_forward_deg=degrees(d["Head"][i, :3, 2], target - m["Head"][i, :3, 3]),
    )
    eyes = [mesh(doc, src, k) for k in ("Iris", "Iris.001")]
    checks["sight_blocked"] = []
    for j, M in enumerate(A):
        tool = p @ q["rotation"][j].T + q["origin"][j]
        if any(blocked(posed(M, eye)[0].mean(0), target, tool[f]) for eye in eyes):
            checks["sight_blocked"].append(j / 4)
    return checks


if __name__ == "__main__":
    doc, arr, src, room, result = setup()
    result["samples647"] = compare(doc, arr, room, "619")
    result.update(analyze(doc, arr, src, room, "619"))
    (OUT / "619.json").write_text(json.dumps(result, indent=1))
    print(result)
