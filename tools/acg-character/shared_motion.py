"""Retarget the shared 828C local channels onto compatible fitted skins (metres, Y up)."""

from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from character_profile import parse
from motion429_rig import require

HERE = Path(__file__).parent
MASTER = "amemori_sumiha"
ROLES = (MASTER, "roen", "yeh_chengxi")
GAITS = {"chr_walk", "chr_run", "chr_sneak_move", "chr_crouch_move"}
HIPS = ("Hips", "translation")
ROOT = ("Root", "translation")


def body(role):
    spec = parse((HERE / "specs" / f"chr_{role}.json").read_bytes())
    require(spec["id"] == "chr_" + role, role)
    fields = {k: spec["macro"][k] for k in ("weight", "muscle", "gender")}
    require(all(type(x) in (int, float) and 0 <= x <= 1 for x in fields.values()), role)
    height = spec["height_cm"]
    require(type(height) in (int, float) and 0 < height < 300, role)
    return dict(height_cm=height, **fields)


class Rig:
    def __init__(self, doc, array):
        (skin,) = doc["skins"]
        nodes = doc["nodes"]
        names = {i: nodes[i]["name"] for i in skin["joints"]}
        self.ids = {name: i for i, name in names.items()}
        require(len(names) == len(self.ids) == 276, "Ambiguous fitting rig")
        parents = {
            child: i
            for i, node in enumerate(nodes)
            for child in node.get("children", [])
        }
        self.parents = {n: names.get(parents.get(i)) for i, n in names.items()}
        ibm = (
            array(skin["inverseBindMatrices"])
            .astype(float)
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        bind = dict(zip(names.values(), np.linalg.inv(ibm), strict=True))
        self.bind_height = {k: m[1, 3] for k, m in bind.items()}
        self.local = {}
        for n, i in self.ids.items():
            parent = self.parents[n]
            require((parent is None) == (n == "Root"), n)
            local = np.linalg.solve(bind[parent], bind[n]) if parent else bind[n]
            self.local[n] = local
            node = nodes[i]
            require(
                np.allclose(local[:3, 3], node.get("translation", [0] * 3), atol=2e-5),
                "Posed joint " + n,
            )
        self.width = np.linalg.norm(
            bind["LeftUpperLeg"][:3, 3] - bind["RightUpperLeg"][:3, 3]
        )

    def compatible(self, other):
        require(self.parents == other.parents, "Joint hierarchy changed")
        for name, mat in self.local.items():
            require(
                np.allclose(mat[:3, :3], other.local[name][:3, :3], atol=1e-5),
                "Bind axes changed " + name,
            )

    def offset(self, name):
        return self.local[name][:3, 3]


def tracks(doc, array, clip, core):
    inputs = {s["input"] for s in clip["samplers"]}
    require(len(inputs) == 1, "Expected one native time grid")
    times = array(inputs.pop()).ravel()
    require(
        times[0] == 0 and np.isfinite(times).all() and np.all(np.diff(times) > 0),
        "Bad grid",
    )
    result = {}
    for ch in clip["channels"]:
        target = ch["target"]
        name = doc["nodes"][target["node"]]["name"]
        if name not in core:
            continue
        key = name, target["path"]
        sampler = clip["samplers"][ch["sampler"]]
        values = array(sampler["output"])
        require(
            key not in result
            and sampler.get("interpolation", "LINEAR") == "LINEAR"
            and len(values) == len(times)
            and np.isfinite(values).all(),
            key,
        )
        if key[1] == "rotation":
            require(
                values.shape[1] == 4
                and np.max(abs(np.linalg.norm(values, axis=1) - 1)) < 1e-4,
                key,
            )
        else:
            require(
                key
                in {
                    HIPS,
                    ROOT,
                    ("LeftUpperLeg", "translation"),
                    ("RightUpperLeg", "translation"),
                }
                and values.shape[1] == 3,
                key,
            )
        result[key] = values
    require(
        HIPS in result and {n for n, k in result if k == "rotation"} == core,
        clip["name"],
    )
    return times, result


def settings(catalog, core):
    cfg = parse((HERE / "shared_motion.json").read_bytes())
    require(
        cfg.keys() == {"gait", "shared", "by_profile", "roles"}
        and cfg["roles"].keys() == set(ROLES),
        "Unknown scope",
    )
    gait = cfg["gait"]
    require(
        gait.keys()
        == {"lateral_response", "height_response", "weight_response", "muscle_response"}
        and len(gait["lateral_response"]) == 2,
        "Gait controls",
    )
    require(
        all(
            type(v) in (int, float) and 0 <= v <= 1
            for v in [
                *gait["lateral_response"],
                gait["height_response"],
                gait["weight_response"],
                gait["muscle_response"],
            ]
        ),
        "Gait gain",
    )
    require(
        cfg["by_profile"].keys() <= {"height_cm", "gender", "weight", "muscle"},
        "Unknown body parameter",
    )
    for layer in [cfg["shared"], *cfg["by_profile"].values(), *cfg["roles"].values()]:
        for clip, edits in layer.items():
            require(
                clip in catalog and edits and edits.keys() <= core,
                "Unknown clip or bone " + clip,
            )
            for bone, rows in edits.items():
                require(
                    all(
                        len(row) == 4 and all(type(x) in (int, float) for x in row)
                        for row in rows
                    ),
                    "Expected [phase, X, Y, Z] " + bone,
                )
                a = np.array(rows, float)
                require(
                    len(rows) >= 2
                    and a[0, 0] == 0
                    and a[-1, 0] == 1
                    and np.all(np.diff(a[:, 0]) > 0)
                    and np.isfinite(a).all(),
                    "Bad phase curve " + bone,
                )
    return cfg


def edit(data, times, changes, gain=1.0):
    for bone, rows in changes.items():
        knots, *angles = np.asarray(rows, float).T
        xyz = np.column_stack(
            [np.interp(times.astype(float) / times[-1], knots, col) for col in angles]
        )
        key = bone, "rotation"
        data[key] = (
            Rotation.from_quat(data[key])
            * Rotation.from_euler("xyz", xyz * gain, degrees=True)
        ).as_quat()


def apply_profile(data, times, name, base, target, curves):
    # Fixed composition order keeps reordering JSON properties harmless.
    for field in ("height_cm", "gender", "weight", "muscle"):
        delta = target[field] - base[field]
        if delta and name in curves.get(field, {}):
            edit(data, times, curves[field][name], delta)


def gait_scale(base, target, width_ratio, gait):
    # Editable artistic response, independent of bone length and native clip time.
    lo, hi = gait["lateral_response"]
    lateral = 1 + (width_ratio - 1) * (lo + (hi - lo) * target["gender"])
    vertical = (
        1
        + gait["height_response"] * (target["height_cm"] / base["height_cm"] - 1)
        - gait["weight_response"] * (target["weight"] - base["weight"])
        + gait["muscle_response"] * (target["muscle"] - base["muscle"])
    )
    require(lateral > 0 and vertical > 0, "Invalid gait scale")
    return np.array([lateral, vertical, 1.0])


def sole_proxy(rig, data):
    # Compare the lower ankle/toe relative to its own bind height, without
    # forcing a moving foot to ground level or suppressing airborne phases.
    root = Rotation.from_quat(data["Root", "rotation"])
    hip = root * Rotation.from_quat(data["Hips", "rotation"])
    heights = []
    for side in ("Left", "Right"):
        pos = root.apply(data[HIPS])
        parent = hip
        for part in ("UpperLeg", "LowerLeg", "Foot", "Toes"):
            n = side + part
            pos = pos + parent.apply(data.get((n, "translation"), rig.offset(n)))
            if part in ("Foot", "Toes"):
                heights.append(pos[:, 1] - rig.bind_height[n])
            parent = parent * Rotation.from_quat(data[n, "rotation"])
    return np.minimum.reduce(heights)


def transfer(name, times, original, source, target, scale, changes):
    data = original.copy()
    for (bone, kind), values in original.items():
        if kind == "translation":
            data[bone, kind] = target.offset(bone) + (values - source.offset(bone))
    if name in GAITS:
        # Only modulate the cyclic excursion around the authored centre.
        for key in (ROOT, HIPS):
            if key in data:
                center = data[key].mean(axis=0)
                data[key] = center + (data[key] - center) * scale
    edit(data, times, changes)
    if name in GAITS:
        # Correct for different segment lengths at the same gait phase. Compare
        # identical rotations, so intentional pose edits keep their effect.
        reference = data.copy()
        for (bone, kind), values in data.items():
            if kind == "translation":
                reference[bone, kind] = (
                    values - target.offset(bone) + source.offset(bone)
                )
        dy = sole_proxy(source, reference) - sole_proxy(target, data)
        correction = np.zeros_like(data[HIPS])
        correction[:, 1] = dy
        data[HIPS] += (
            Rotation.from_quat(data["Root", "rotation"]).inv().apply(correction)
        )
    return {k: np.asarray(v, dtype="<f4") for k, v in data.items()}
