"""Rebuild the twelve paired sets from 428 designs using observed 646 and 647 arm chains."""

import json
import struct
import sys
import numpy as np
from hashlib import sha256
import motion730_stage as prev
import motion743_props as guns
import motion612_stage as ranged
import motion613_stage as close
from motion656_stage import patch
from motion626_parts import matrix
from motion430_stage import ENTRY, MODEL, room, require, encode
from motion429_preview import capture
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion670_parity import compare
from human_deformation import read
import motion569_digits as digits

OUT = prev.OUT.with_name("motion744")
STAGE = prev.STAGE.with_name("motion744")
META = STAGE / "744.json"
PORT = 19556
URL = f"http://127.0.0.1:{PORT}"


def sources():
    return {
        k: (n, OUT.parent / f"motion{n}/body/{k}_{4 * count - 3}.npz")
        for n, study in [(731, close), (743, ranged)]
        for k, count in study.LENGTHS.items()
    }


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, True, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    names = json.loads((OUT.parent / "motion429/rig.json").read_bytes())["core"]
    js = (prev.STAGE / "studio.js").read_text(encoding="utf8")
    label = "730 · 翻滾支撐與長矛握姿"
    require(js.count(label) == 2, "owner")
    js = js.replace(label, "744 · 雙持近戰與槍械")
    pairs = {}
    for n, tag in [(731, 613), (743, 612)]:
        marker = f"const props{tag}="
        i = js.index(marker) + len(marker)
        group, z = json.JSONDecoder().raw_decode(js[i:])
        pairs[n] = group["tracks"]
        if n == 743:
            require(js.count("props612.parts[k]") == 1, "gear")
            group["parts"] = {
                mode: guns.encode(guns.weapon(mode).geometry()["gun"])
                for mode in guns.NAMES
            }
            for k, data in pairs[n].items():
                require(not data["set"], "unmatched accessory")
                data["profile"] = k.split("_")[-2]
                with np.load(sources()[k][1]) as q:
                    for idx in ("mount", "left_mount"):
                        data[idx] = q[idx].T.ravel().tolist()
            js = (
                js[:i] + json.dumps(group, separators=(",", ":")) + js[i + z :]
            ).replace("props612.parts[k]", "props612.parts[data.profile]")
    trial = []
    for k, (n, file) in sources().items():
        with np.load(file) as q:
            for name in ("mount", "left_mount"):
                require(
                    np.allclose(
                        q[name].T.ravel(), pairs[n][k][name], rtol=0, atol=1e-7
                    ),
                    k + " " + name,
                )
            row = patch(
                d,
                a,
                binary,
                k,
                {key: q[key].astype("<f4") for key in [*names, "hip", "time"]},
            )
        trial.append(
            dict(
                row,
                design=n,
                source=digest(file),
                observations=digest(
                    OUT.parent / f"motion{646 if n == 731 else 647}/observations.csv"
                ),
                supplement=digest(OUT.parent / "motion603/landmarks.json")
                if n == 743 and "_line_" not in k
                else None,
            )
        )
    require(len(trial) == 12, "paired set")
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        encode(d, binary),
        js.encode(),
        [],
        replacements=list(sources()),
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))


def check_target(k, n, q, frames):
    require(all(set(f["objects"]) == {"left", "right"} for f in frames), "hand pair")
    delta = {}
    for name, prefix in [("right", ""), ("left", "left_")]:
        m = matrix(frames, name)
        delta[name] = float(
            max(
                abs(m[:, :3, 3] - q[prefix + "origin"][:-1:4]).max(),
                abs(m[:, :3, :3] - q[prefix + "rotation"][:-1:4]).max(),
            )
        )
        require(delta[name] < 1e-5, k + " mount " + str(delta))
    active = "left" if k.endswith("_l") else "right"
    m = matrix(frames, active)
    if n == 731:
        tip = m[:, :3, 3] + m[:, :3, 1] * close.tools.geometry()[active][0][:, 1].max()
        i = {22: 9, 25: 11, 24: 10}[close.LENGTHS[k]]
        point = tip[i]
        expected = q["impact"]
        require(point[2] > 0.45, k + " front")
    else:
        tip = m[:, :3, 3] + m[:, :3, :3] @ guns.weapon(k.split("_")[-2]).MUZZLE
        i = {24: 11, 26: 12, 28: 14}[ranged.LENGTHS[k]]
        require(
            np.allclose(tip, q["muzzle"][:-1:4], atol=1e-5)
            and np.allclose(m[:, :3, 2], q["aim"][:-1:4], atol=1e-5)
            and m[i, 2, 2] > 0.5,
            k + " muzzle",
        )
        t = float(q["flight_time"])
        point = tip[i] + t * q["velocity"]
        if "_arc_" in k:
            point[1] -= 4.905 * t * t
        expected = q["target"]
    error = float(np.linalg.norm(point - expected) * 1000)
    require(error < 0.1 if n == 743 else error < 0.01, k + " event " + str(error))
    return dict(
        side=active,
        frame=i,
        tip=tip[i].tolist(),
        point=point.tolist(),
        error_mm=error,
        delta=delta,
    )


def preview():
    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    dst = OUT / "audit.json"
    report = json.loads(dst.read_bytes()) if dst.exists() else {}
    for row in json.loads((OUT / "trial.json").read_bytes()):
        k = row["clip"]
        n, file = sources()[k]
        require(row["source"] == digest(file), k + " body")
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            capture(
                k,
                root=OUT,
                stage=STAGE,
                manifest=META,
                transform=(close if n == 731 else ranged).camera,
            )
        if k in report and report[k]["receipt"] == digest(path):
            continue
        frames = json.loads(path.read_bytes())["frames"]
        c = next(c for c in d["animations"] if c["name"] == k)
        err = compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, k + " live playback")
        with np.load(file) as q:
            event = check_target(k, n, q, frames)
        report[k] = dict(
            peak_deg=float(peak),
            event=event,
            skin=analyze(d, a, parts, path),
            receipt=digest(path),
        )
        digits.OUT = OUT
        digits.confirm("744", k)
        dst.write_text(json.dumps(report, indent=2))
        from motion750_progress import publish

        publish()
        print(k, peak, event["error_mm"], flush=True)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        build()
