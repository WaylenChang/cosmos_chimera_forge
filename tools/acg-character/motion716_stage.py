"""Mount 428 two-hand and shield designs with their own synchronized object paths."""

from hashlib import sha256
from importlib import import_module
import json
import struct
import sys
import numpy as np
import motion715_stage as prev
from motion715_stage import base
import motion714_screen as screen
from motion656_stage import patch
from motion623_stage import extra
from motion626_parts import rigid, matrix
from motion430_stage import ENTRY, MODEL, room, require, encode
from motion429_preview import capture
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion670_parity import compare
from human_deformation import read
import motion569_digits as digits

OUT = prev.OUT.with_name("motion716")
STAGE = prev.STAGE.with_name("motion716")
META = STAGE / "716.json"
PORT = 19528
URL = f"http://127.0.0.1:{PORT}"
GUARD = "chr_atk_sword_shield_guard_sweep"


def sources():
    src = {k: (n, file) for n, k, file, _ in screen.items()}
    src[GUARD] = (710, OUT.parent / f"motion710/body/{GUARD}_101.npz")
    return src


def weapon(n, file):
    return file.with_name(file.stem + "_prop.npz") if n == 495 else file


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def build(parent=prev, target=None):
    prev = parent
    root = target.OUT if target else OUT
    dst = target.STAGE if target else STAGE
    meta_path = target.META if target else META
    port = target.PORT if target else PORT

    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, True, meta, prev.URL, ENTRY)
    root.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = {}
    src = target.sources() if target else sources()
    require(len(src) == (3 if target else 18), "set")
    names = json.loads((OUT.parent / "motion429/rig.json").read_bytes())["core"]
    for k, (n, file) in src.items():
        if n != 710:
            test_folder = file.parent.parent if target else screen.OUT
            proof = json.loads((test_folder / (k + ".json")).read_bytes())
            require(
                proof["sha256"] == digest(file)
                and not proof["body"]
                and not proof["equipment"],
                k + " collision",
            )
        with np.load(file) as q:
            row = patch(
                d,
                a,
                binary,
                k,
                {key: q[key].astype("<f4") for key in [*names, "hip", "time"]},
            )
        trial[k] = dict(
            row, design=n, source=digest(file), prop=digest(weapon(n, file))
        )
    js = (prev.STAGE / "studio.js").read_text(encoding="utf8")
    label = "716 · 雙手兵器與劍盾" if target else "715 · 弓與長矛"
    require(js.count(label) == 2, "owner")
    js = js.replace(label, "723 · 兵器命中點" if target else "716 · 雙手兵器與劍盾")
    tags = base()

    def sync(k, t):
        if k not in src:
            return
        n, file = src[k]
        require("held" not in trial[k], k + " duplicate")
        trial[k]["held"] = t["held"]
        with np.load(weapon(n, file)) as q:
            if n == 710:
                for name in ("mount", "left_mount"):
                    require(np.array_equal(q[name].T.ravel(), t[name]), k + " mount")
            else:
                pose = rigid(q["origin"], q["rotation"])["pose"]
                require(len(pose) == len(t["pose"]), k + " clock")
                t["pose"] = pose

    for tag in sorted({tags[k] for k in src}):
        js = extra(js, str(627 if tag == 632 else tag), sync)
    require(all("held" in row for row in trial.values()), "weapon")
    assemble(
        prev,
        dst,
        root,
        meta_path,
        port,
        meta,
        encode(d, binary),
        js.encode(),
        [],
        replacements=list(src),
        compact=True,
    )
    (root / "trial.json").write_text(json.dumps(list(trial.values()), indent=2))


def preview(target=None):
    root = target.OUT if target else OUT
    folder = target.STAGE if target else STAGE
    meta_path = target.META if target else META
    _, d, a = read(folder / MODEL)
    parts = skin_mesh(d, a)
    dst = root / "audit.json"
    report = json.loads(dst.read_bytes()) if dst.exists() else {}
    tags = base()
    src = target.sources() if target else sources()
    for row in json.loads((root / "trial.json").read_bytes()):
        k = row["clip"]
        n, file = src[k]
        gear = weapon(n, file)
        require(digest(file) == row["source"] and digest(gear) == row["prop"], k)
        path = root / "views" / (k + ".json")
        if not path.exists():
            camera = import_module(f"motion{tags[k]}_stage").camera
            capture(k, root=root, stage=folder, manifest=meta_path, transform=camera)
        if (
            k in report
            and report[k].get("receipt") == digest(path)
            and report[k]["trial"] == row
        ):
            continue
        frames = json.loads(path.read_bytes())["frames"]
        c = next(c for c in d["animations"] if c["name"] == k)
        err = compare(d, a, c, frames)
        peak = max(x.max() for x in err.values())
        require(len(err) == 53 and peak < 0.01, k + " room " + str(peak))
        held = row["held"]
        delta = {}
        for name, prefix in (
            [(held, ""), ("shield", "left_")] if n == 710 else [(held, "")]
        ):
            m = matrix(frames, name)
            with np.load(gear) as q:
                step = 8 if n == 495 else 4
                pos = q[prefix + "origin"][:-1:step]
                rot = q[prefix + "rotation"][:-1:step]
            delta[name] = float(
                max(abs(m[:, :3, 3] - pos).max(), abs(m[:, :3, :3] - rot).max())
            )
            require(delta[name] < 1e-4, k + " pose " + str(delta))
        skin = analyze(d, a, parts, path)
        digits.OUT = root
        digits.confirm(root.name[6:], k)
        report[k] = dict(
            peak_deg=float(peak),
            tool_delta=delta,
            skin=skin,
            trial=row,
            receipt=digest(path),
        )
        dst.write_text(json.dumps(report, indent=2))
        print(k, peak, delta, flush=True)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview()
    else:
        build()
