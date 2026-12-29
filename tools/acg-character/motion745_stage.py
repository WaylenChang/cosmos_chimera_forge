"""Fit new full-body designs and their prop paths together on native player clocks."""

import json
import struct
import sys
from importlib import import_module
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import motion744_stage as prev
from motion744_stage import digest
from motion715_stage import base
from motion743_props import encode as mesh
from motion626_parts import matrix
from motion430_stage import ENTRY, MODEL, room, require, encode, append, continuous
from motion429_preview import capture
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion670_parity import compare
from human_deformation import read
import motion569_digits as digits
import motion741_prop as blade

OUT = prev.OUT.with_name("motion745")
STAGE = prev.STAGE.with_name("motion745")
META = STAGE / "745.json"
PORT = 19557
URL = f"http://127.0.0.1:{PORT}"
TITLE = "745 · 長槍低肘與大鐮握距"
SOURCES = {
    p.stem: (740, p) for p in (OUT.parent / "motion740/E/body").glob("chr_*spear*.npz")
}
SOURCES[blade.REAP] = (741, OUT.parent / f"motion741/body/{blade.REAP}_133.npz")


def sample(u, x, n, rotation=False):
    if n == len(u):
        return x
    require(n == 2 * len(u) - 1, "expected 240Hz")
    t = np.empty(n)
    t[::2] = u
    t[1::2] = (t[::2][1:] + t[::2][:-1]) * 0.5
    if rotation:
        return Slerp(u, R.from_quat(x))(t).as_quat()
    return np.stack([np.interp(t, u, v) for v in x.T], 1)


def patch(d, a, binary, k, q):
    c = next(c for c in d["animations"] if c["name"] == k)
    changed = []
    u = q["time"].astype("<f4")
    clock = None
    for ch in c["channels"]:
        target = ch["target"]
        b = d["nodes"][target["node"]]["name"]
        if target["path"] == "translation":
            if b != "Hips":
                continue
            b = "hip"
        else:
            require(target["path"] == "rotation", b)
        require(
            sum(x["sampler"] == ch["sampler"] for x in c["channels"]) == 1
            and b not in changed,
            b,
        )
        s = c["samplers"][ch["sampler"]]
        t = a(s["input"]).ravel()
        old = a(s["output"])
        x = q[b]
        w = max(1, (len(u) - 1) // (len(t) - 1))
        v = max(1, (len(t) - 1) // (len(u) - 1))
        require(
            w in [1, 4]
            and v in [1, 2]
            and np.allclose(t[::v], u[::w], atol=1e-7, rtol=0),
            k + " grid",
        )
        if w == 1:
            err = (
                abs(old[::v] - x)
                if b == "hip"
                else np.minimum(
                    np.linalg.norm(old[::v] - x, axis=1),
                    np.linalg.norm(old[::v] + x, axis=1),
                )
            )
            if err.max() < 2e-7:
                continue
        if w > 1:
            if clock is None:
                exact = u.copy()
                exact[::w] = t
                clock = append(d, binary, exact)
                d["accessors"][clock].update(
                    type="SCALAR", min=[float(t[0])], max=[float(t[-1])]
                )
            s["input"] = clock
        seq = sample(u, x, max(len(t), len(u)), b != "hip").astype("<f4")
        s["output"] = append(d, binary, seq if b == "hip" else continuous(seq))
        if b == "hip":
            d["accessors"][s["output"]].update(
                type="VEC3", min=seq.min(0).tolist(), max=seq.max(0).tolist()
            )
        changed.append(b)
    require(changed, k + " no change")
    return changed


def build(study, parent, old, new, files, parts):
    meta = json.loads(parent.META.read_bytes())
    room.verify(parent.STAGE, True, meta, parent.URL, ENTRY)
    study.OUT.mkdir(exist_ok=True)
    raw, d, a = read(parent.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    js = (parent.STAGE / "studio.js").read_text(encoding="utf8")
    require(js.count(old) == 2, "label")
    js = js.replace(old, new)
    trial = []
    tags = base()
    tags.update(getattr(study,"CAMERAS",{}))
    for tag in sorted({tags[k] if tags[k] != 632 else 627 for k in files}):
        marker = f"const props{tag}="
        i = js.index(marker) + len(marker)
        group, z = json.JSONDecoder().raw_decode(js[i:])
        for name, data in parts.get(tag, {}).items():
            require(name in group["parts"] and len(data[0]) < 65536, name)
            group["parts"][name] = mesh(data)
        for k, t in group["tracks"].items():
            if k not in files:
                continue
            n, file = files[k]
            q = dict(np.load(file))
            updated = patch(d, a, binary, k, q)
            count = len(t["pose"])
            rot = sample(q["time"], R.from_matrix(q["rotation"]).as_quat(), count, True)
            loc = sample(q["time"], q["origin"], count)
            t["pose"] = np.column_stack([loc, continuous(rot)]).tolist()
            trial.append(
                dict(
                    clip=k,
                    trial=True,
                    design=n,
                    source=digest(file),
                    updated=updated,
                    held=t["held"],
                    samples=count,
                )
            )
        js = js[:i] + json.dumps(group, separators=(",", ":")) + js[i + z :]
    require(
        len(trial) == len(files) and {row["clip"] for row in trial} == set(files),
        "track ownership",
    )
    assemble(
        parent,
        study.STAGE,
        study.OUT,
        study.META,
        study.PORT,
        meta,
        encode(d, binary),
        js.encode(),
        [],
        replacements=list(files),
        compact=True,
    )
    (study.OUT / "trial.json").write_text(json.dumps(trial, indent=2))


def review_camera(row, tags):
    tag = row["camera"] if "camera" in row else tags[row["clip"]]
    transform = import_module(f"motion{tag}_stage").camera
    if row.get("addition") and tag == 609:

        def expanded(js):
            s = transform(js)
            event = row["event"]
            return s.replace(
                "[0,4,8,12,14,15,16,17,18,19,20,21,22,24,26,29,n-1]",
                f"[0,3,6,{event - 3},{event - 1},{event},{event + 1},{event + 2},{event + 4},{event + 7},{event + 9},n-3,n-1]",
            )

        return expanded
    return transform


def preview(study, files):
    _, d, a = read(study.STAGE / MODEL)
    parts = skin_mesh(d, a)
    dst = study.OUT / "audit.json"
    report = json.loads(dst.read_bytes()) if dst.exists() else {}
    tags = base()
    for row in json.loads((study.OUT / "trial.json").read_bytes()):
        k = row["clip"]
        n, file = files[k]
        require(row["source"] == digest(file), k + " body")
        path = study.OUT / "views" / (k + ".json")
        if not path.exists():
            capture(
                k,
                root=study.OUT,
                stage=study.STAGE,
                manifest=study.META,
                transform=review_camera(row, tags),
            )
        if k in report and report[k]["receipt"] == digest(path):
            continue
        frames = json.loads(path.read_bytes())["frames"]
        c = next(c for c in d["animations"] if c["name"] == k)
        err = compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, k + " live playback")
        require(
            all(set(f["objects"]) == {row["held"]} for f in frames), k + " ownership"
        )
        m = matrix(frames, row["held"])
        with np.load(file) as q:
            stride = (len(q["time"]) - 1) // len(m)
            delta = max(
                abs(m[:, :3, 3] - q["origin"][:-1:stride]).max(),
                abs(m[:, :3, :3] - q["rotation"][:-1:stride]).max(),
            )
            require(delta < 1e-5, k + " mount " + str(delta))
        report[k] = dict(
            peak_deg=float(peak),
            tool_delta=float(delta),
            skin=analyze(d, a, parts, path),
            receipt=digest(path),
        )
        digits.OUT = study.OUT
        digits.confirm(str(study.PORT - 18812), k)
        dst.write_text(json.dumps(report, indent=2))
        from motion750_progress import publish

        publish()
        print(k, peak, delta, flush=True)


if __name__ == "__main__":
    require(len(SOURCES) == 7, "spear family")
    module = sys.modules[__name__]
    if "--preview" in sys.argv:
        preview(module, SOURCES)
    else:
        build(
            module,
            prev,
            "744 · 雙持近戰與槍械",
            TITLE,
            SOURCES,
            {627: {"scythe": blade.geometry()}},
        )
