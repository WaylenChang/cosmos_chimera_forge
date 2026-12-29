"""Build a local adapter for the pinned game revision, retaining the Forge control."""

from pathlib import Path
from hashlib import sha256
import json


def sync(folder):
    root = Path(__file__).resolve().parents[2] / "Art/_incoming/motion700"
    raw = (root / "branches.json").read_bytes()
    data = json.loads(raw)
    adapter = json.loads((folder / "adapter.json").read_bytes())
    clips = {c["clip"]: c for c in adapter["clips"]}
    rows = {k: {} for k in clips}
    if (
        sha256((folder / "Amemori-428-motions.glb").read_bytes()).hexdigest()
        != adapter["glb_sha256"]
    ):
        raise ValueError("GLB mismatch")
    for mode, entries in data["modes"].items():
        for action, loop, root_motion, frames, ms, hand, events in entries:
            key = "chr_" + action
            end = round(clips[key]["seconds"] * 30, 3)
            if (
                mode in rows[key]
                or frames - end not in (0, 1)
                or any(not 0 <= f <= end for _, f, _ in events)
            ):
                raise ValueError((key, mode, end, frames))
            rows[key][mode] = dict(
                mode=mode,
                loop=bool(loop),
                root_motion=bool(root_motion),
                frames=frames,
                duration_ms=ms,
                clock="inclusive keys" if frames > end else "full duration",
                events=" | ".join(f"{name}@{f}" for name, f, _ in events),
                hand=hand,
            )
    for key, c in clips.items():
        for branch in c["branches"]:
            if rows[key].get(branch["mode"]) != branch:
                raise ValueError((key, branch, rows[key]))
        c["branches"] = list(rows[key].values())
        c["bound"] = bool(rows[key])
    adapter["forge_contract_sha256"] = adapter.pop("contract_sha256")
    adapter["game_source"] = data["source"]
    adapter["game_blob"] = data["blob"]
    adapter["projection_sha256"] = sha256(raw).hexdigest()
    adapter["status"] += (
        " Game data snapshot only. Directional state selection and movement ownership require Unity testing."
    )
    dst = folder / "game-adapter.json"
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(adapter, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(dst)
    return data, rows
