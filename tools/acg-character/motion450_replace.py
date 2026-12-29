"""Replace whole actions and validate serialized poses while preserving the public IDs."""

from pathlib import Path
import struct
import json
import numpy as np
from human_deformation import read
from motion429_expand import append_glb
from motion430_stage import encode, require

NAMES = json.loads(
    (
        Path(__file__).resolve().parents[2] / "Art/_incoming/motion429/rig.json"
    ).read_bytes()
)["core"]


def tracks(poses, *, substeps=1):
    require(
        type(substeps) is int and substeps in (1, 2, 4, 8),
        "invalid temporal subdivision",
    )
    result = {}
    for k, x in poses.items():
        block = [x["time"], x["hip"]] + [x[key] for key in NAMES]
        require(all(np.isfinite(v).all() for v in block), k + " finite")
        t, hip, *qs = [np.ascontiguousarray(v, dtype="<f4") for v in block]
        n = len(t)
        require(
            t.shape == (n,)
            and n >= 2
            and hip.shape == (n, 3)
            and abs(t * (30 * substeps) - np.arange(n)).max() < 1e-4,
            k + " time",
        )
        require(
            len(qs) == 53
            and all(
                v.shape == (n, 4) and np.max(abs(np.linalg.norm(v, axis=1) - 1)) < 1e-5
                for v in qs
            ),
            k + " rotations",
        )
        result[k] = (t, hip, dict(zip(NAMES, qs)))
    return result


def replace(path, clips, study, *, substeps=1):
    require(
        type(substeps) is int and substeps in (1, 2, 4, 8),
        "invalid temporal subdivision",
    )
    # Only ID, duration and time grid are read from displaced clips.
    raw, d, a = read(path)
    old = d["animations"]
    order = [c["name"] for c in old]
    require(
        len(order) == len(set(order)) and set(clips).issubset(order) and clips,
        "no exact replacement route",
    )
    for c in old:
        if c["name"] in clips:
            t = clips[c["name"]][0]
            for s in c["samplers"]:
                grid = a(s["input"]).ravel()
                # A dense sibling replacement must match every stored timestamp.
                # Only a 30 Hz source can be subdivided to a finer grid.
                stride = 1 if len(grid) == len(t) else substeps
                require(
                    (len(grid) - 1) * stride + 1 == len(t)
                    and abs(grid - t[::stride]).max() < 1e-6
                    and np.allclose(np.diff(t), 1 / (30 * substeps), atol=1.0e-6),
                    c["name"] + " changed time grid",
                )
    d["animations"] = [c for c in old if c["name"] not in clips]
    glb = append_glb(d, raw, clips, expected_count=len(old) - len(clips), study=study)
    table = {c["name"]: c for c in d["animations"]}
    d["animations"] = [table[k] for k in order]
    return encode(d, glb[28 + struct.unpack_from("<I", glb, 12)[0] :])


def verify(path, source, clips):
    previous, b, _ = read(source)
    current, d, a = read(path)

    def chunk(raw):
        return raw[28 + struct.unpack_from("<I", raw, 12)[0] :]

    require(chunk(current).startswith(chunk(previous)), "unexpected source mutation")
    for key, value in b.items():
        if key not in ("animations", "accessors", "bufferViews", "buffers"):
            require(d[key] == value, "changed " + key)
        if key in ("accessors", "bufferViews"):
            require(d[key][: len(value)] == value, "changed " + key)
    require(len(d["animations"]) == len(b["animations"]), "catalog count")
    for old, c in zip(b["animations"], d["animations"]):
        k = c["name"]
        require(k == old["name"], "order")
        if k not in clips:
            require(c == old, "changed " + k)
            continue
        t, hip, q = clips[k]
        pending = {(key, "rotation"): v for key, v in q.items()}
        pending["Hips", "translation"] = hip
        for ch in c["channels"]:
            s = c["samplers"][ch["sampler"]]
            target = ch["target"]
            key = d["nodes"][target["node"]]["name"], target["path"]
            require(
                np.array_equal(a(s["input"]).ravel(), t)
                and np.array_equal(a(s["output"]), pending.pop(key)),
                k + " output",
            )
        require(not pending and len(c["channels"]) == 54, k + " missing channels")
    print(
        "Verified catalog, retained source buffers and complete replacements:",
        list(clips),
    )
