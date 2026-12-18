"""Cross-check GLB rotation activity without assuming it is motion capture."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np

from human_deformation import read


FINGER = re.compile(r"(?:Left|Right)?(?:Hand)?(?:Index|Middle|Ring|Little|Thumb|Finger|Pinky)(?:Proximal|Intermediate|Distal|PIP|DIP|IP|[0-9]+)?(?:[._][LR])?", re.I)

def excursion(values):
    q = np.array(values, dtype=float, copy=True).reshape(-1, 4)
    lengths = np.linalg.norm(q, axis=1)
    if not len(q) or not np.isfinite(q).all() or abs(lengths - 1).max() > 0.001:
        raise ValueError("Invalid quaternion channel")
    q /= lengths[:, None]
    cosine = min(abs(part @ q.T).min() for part in np.array_split(q, 1 + len(q) // 256))
    return round(float(np.degrees(2 * np.arccos(np.clip(cosine, 0, 1)))), 4)


def measure(path):
    raw, doc, array = read(path)
    ids = doc["skins"][0]["joints"]
    joints = {i: doc["nodes"][i]["name"] for i in ids}
    if len(set(joints.values())) != len(ids):
        raise ValueError("Ambiguous joint names")
    clips = {}
    for clip in doc["animations"]:
        name = clip["name"]
        if name in clips:
            raise ValueError(f"Duplicate clip {name}")
        spans = {}
        digest = hashlib.sha256()
        for channel in clip["channels"]:
            target = channel["target"]
            bone = joints.get(target["node"])
            if not bone or target["path"] == "weights":
                continue
            sampler = clip["samplers"][channel["sampler"]]
            values = array(sampler["output"])
            times = array(sampler["input"]).ravel()
            if sampler.get("interpolation", "LINEAR") != "LINEAR" or len(times) != len(values):
                raise ValueError(f"Unsupported sampling in {name}")
            if not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
                raise ValueError(f"Invalid times in {name}")
            digest.update(json.dumps([bone, target["path"]]).encode())
            digest.update(times.tobytes())
            digest.update(values.tobytes())
            if target["path"] == "rotation":
                spans[bone] = excursion(values)
        clips[name] = {"rotation_span_deg": spans, "track_hash": digest.hexdigest()}
    return hashlib.sha256(raw).hexdigest(), list(joints.values()), clips


def audit(main, lod, mapping):
    first, bones, clips = measure(main)
    second, other, tracks = measure(lod)
    if not clips or bones != other or clips != tracks or set(clips) != set(mapping):
        raise ValueError("Inconsistent skeleton, animation tracks or source rows")
    for name, row in clips.items():
        source = mapping[name]
        row["source"] = source
        fields = ("file", "source_fps", "start0", "end0", "sha256", "match", "regions")
        row["missing_evidence"] = [k for k in fields if source.get(k) in (None, "", {})]
        moving = [k for k, value in row["rotation_span_deg"].items() if value > 0.01]
        row["active_finger_bones"] = [
            k for k in moving if FINGER.fullmatch(k)
        ]
        row["without_active_rotation"] = sorted(set(bones) - set(moving))
    return {"main": first, "lod1": second, "joints": bones, "clips": clips,
            "finger_motion_clips": sum(bool(v["active_finger_bones"]) for v in clips.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("main", "lod", "mapping", "report"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    data = audit(args.main, args.lod, json.loads(args.mapping.read_bytes()))
    args.report.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    print(len(data["clips"]), len(data["joints"]), data["finger_motion_clips"])
