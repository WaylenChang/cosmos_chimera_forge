"""Compare captured mounted bone trajectories against the exported local rotations."""

import csv
import io
import json
import ctypes
import sys
import hashlib
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from human_deformation import read
from motion429_rig import OUT, SHA, ROOM, SIDES, DIGITS, require
from motion429_review import FIRST
from watch407 import write


def mixer_grid(name, frames, duration):
    # The 428 player deliberately remaps the three throw release times.
    t = np.arange(frames) / 30
    markers = {
        "chr_throw_card": (12, 6, 1.34),
        "chr_throw_bead": (15, 5.5, 1.28),
        "chr_throw_cube": (18, 14, 1.34),
    }
    if name not in markers:
        return t
    cut, source, speed = markers[name]
    cut /= 30
    source /= 30
    u = t / cut
    k = (speed * cut / source - 1) / 3
    before = source * u * (1 - k + k * u**3)
    span = duration - cut
    u = (t - cut) / span
    remaining = duration - source
    return np.where(
        t <= cut,
        before,
        source + remaining * u + (speed * span - remaining) * u * (1 - u) ** 2,
    )


def metrics(directory, initial=False, subset=None):
    manifest = json.loads((directory / "manifest.json").read_bytes())
    names = (
        subset if subset is not None else FIRST if initial else list(manifest["events"])
    )
    raw, doc, arr = read(ROOM / "amemori_sumiha.glb")
    rig = json.loads((OUT / "rig.json").read_bytes())
    require(
        hashlib.sha256(raw).hexdigest()
        == SHA
        == rig["target_sha256"]
        == manifest["inputs"]["amemori_sumiha.glb"],
        "GLB drift",
    )
    animations = {a["name"]: a for a in doc["animations"]}
    require(
        len(animations) == 158 and set(animations) == set(manifest["events"]),
        "catalog drift",
    )
    hands = {
        s + d + link
        for s in SIDES
        for d in DIGITS
        for link in ("Proximal", "Intermediate", "Distal")
    }
    rows = []
    seen = set()
    for name in names:
        result = json.loads((directory / (name + ".json")).read_bytes())
        require(result["clip"] == name and result["receipt"] not in seen, name)
        seen.add(result["receipt"])
        receipt = directory / "control" / result["receipt"]
        served = json.loads((receipt / "served.json").read_bytes())
        require(
            served
            == {
                "studio.js": manifest["inputs"]["studio.js"],
                "amemori_sumiha-astra_fit.glb": SHA,
            },
            "wrong player or model",
        )
        mount = json.loads((receipt / "mount.json").read_bytes())
        require(
            mount["role"] == "amemori_sumiha"
            and mount["layer"] == "dressed"
            and all(
                mount["outfit"][k] == "original"
                for k in [
                    "pack",
                    "middle",
                    "bottoms",
                    "hat",
                    "footwear",
                    "hands",
                    "ear",
                ]
            ),
            "outfit changed",
        )
        steps = result["frames"]
        ts = np.array([r["time"] for r in steps])
        require(
            len(ts) == result["n"]
            and np.max(abs(ts - mixer_grid(name, len(ts), result["duration"]))) < 1e-5
            and np.max(
                abs(np.array([r["clock"] for r in steps]) - np.arange(len(ts)) / 30)
            )
            < 1e-5,
            name + " mixer clock",
        )
        require(
            all(set(r["joints"]) == set(rig["core"]) for r in steps),
            "core keys missing",
        )
        live = {b: np.array([r["joints"][b] for r in steps]) for b in rig["core"]}
        require(np.isfinite(np.array(list(live.values()))).all(), "nonfinite joints")
        clip = animations[name]
        local = {}
        for ch in clip["channels"]:
            target = ch["target"]
            key = doc["nodes"][target["node"]]["name"]
            if key not in live or target["path"] != "rotation":
                continue
            samp = clip["samplers"][ch["sampler"]]
            t = arr(samp["input"]).ravel().astype(float)
            require(
                samp.get("interpolation", "LINEAR") == "LINEAR"
                and key not in local
                and abs(float(t[-1]) - result["duration"]) < 1e-4
                and t[0] == 0,
                name + " unsupported grid",
            )
            local[key] = Slerp(t, Rotation.from_quat(arr(samp["output"])))(ts)
        for side in SIDES:

            def rot(b):
                return Rotation.from_quat(live[side + b][:, 3:])

            row = dict(
                clip=name,
                side=side,
                steps=len(ts),
                low_contrast=len(result["low_contrast"]),
            )
            for b in ["LowerArm", "Hand"]:
                q = rot(b)
                step = np.degrees((q[1:] * q[:-1].inv()).magnitude())
                row[b + "_peak_step_deg"] = round(float(step.max()), 3)
                row[b + "_peak_frame"] = int(np.argmax(step)) + 1
                row[b + "_vs_glb_max_deg"] = round(
                    float(np.degrees((q * local[side + b].inv()).magnitude()).max()), 4
                )
            for d in DIGITS:
                keys = [k for k in hands if k.startswith(side + d)]
                require(
                    len(keys) == 3 and set(keys) <= local.keys(),
                    name + " incomplete digits",
                )
                row[d + "_vs_glb_max_deg"] = round(
                    float(
                        max(
                            np.degrees(
                                (rot(k[len(side) :]) * local[k].inv()).magnitude()
                            ).max()
                            for k in keys
                        )
                    ),
                    4,
                )
            rows.append(row)
    return rows


def save(directory, initial):
    rows = metrics(directory, initial)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path = "first9.csv" if initial else "mounted.csv"
    write(directory, path, buf.getvalue())
    print(path, len(rows))
    for r in rows:
        if initial:
            print(
                r["clip"],
                r["side"],
                r["Hand_peak_step_deg"],
                r["Hand_vs_glb_max_deg"],
                r["Index_vs_glb_max_deg"],
            )


if __name__ == "__main__":
    folder = OUT / sys.argv[1]

    if "--after" in sys.argv:
        from watch407 import alarm

        try:
            ids = json.loads((folder / "pids.json").read_bytes())
            require(ids["script"] == "motion429_review.py", "unexpected capture job")
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.restype = ctypes.c_void_p
            handle = kernel.OpenProcess(0x100000, False, ids["worker"])
            if handle:
                try:
                    write(
                        folder,
                        "analysis.txt",
                        "Waiting for capture worker exit. No browser actions.",
                    )
                    require(
                        kernel.WaitForSingleObject(
                            ctypes.c_void_p(handle), ctypes.c_ulong(0xFFFFFFFF)
                        )
                        == 0,
                        "wait failed",
                    )
                finally:
                    kernel.CloseHandle(ctypes.c_void_p(handle))
            require(
                json.loads((folder / "progress.json").read_bytes())["done"],
                "incomplete capture",
            )
            write(folder, "analysis.txt", "Comparing all mounted hands.")
            save(folder, False)
            write(
                folder,
                "analysis.txt",
                "Complete. See mounted.csv for 316 per-hand records.",
            )
        except Exception as error:
            write(folder, "analysis.txt", str(error))
            if str(error) != "incomplete capture":
                alarm(folder, "Mounted comparison failed. " + str(error))
            raise
    else:
        save(folder, "--initial" in sys.argv)
