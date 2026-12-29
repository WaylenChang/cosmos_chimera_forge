"""Build a local 428 sibling with the non-equipped gameplay candidates only."""

import csv
import json
import re
import shutil
import struct
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

import stage428 as control
from human_deformation import read
from motion429_rig import ROOM, OUT, SHA, require

DRIVE = ROOM.parent / "drive83"
EXP = OUT / "expansion"
STAGE = ROOM.with_name("motion429")
PORT = 19241
URL = f"http://127.0.0.1:{PORT}"
MODEL = "amemori_sumiha.glb"
ENTRY = control.release.ENTRY
PLAN = (
    Path(__file__).resolve().parents[2]
    / "docs/pipeline/characters/gameplay-motion-plan.md"
)
COVER = OUT.parent / "motion-study-20261226/coverage.csv"
MANIFEST = STAGE / "429.json"


def entries():
    batches = {}
    for line in PLAN.read_text(encoding="utf8").splitlines():
        if not re.match(r"^\| [SLMB][12](-alt)? \|", line):
            continue
        _, batch, n, names, _ = line.split("|")
        ids = re.findall(r"`([a-z0-9_]+)`", names)
        require(len(ids) == int(n), "plan count")
        for key in ids:
            name = "chr_" + key
            require(name not in batches, "duplicate " + name)
            batches[name] = batch.strip()
    with COVER.open(encoding="utf-8-sig") as file:
        catalog = {
            r["action_id"]: r for r in csv.DictReader(file) if r["action_id"] in batches
        }
    with (OUT / "queue.csv").open(encoding="utf-8-sig") as file:
        base = {r["clip"] for r in csv.DictReader(file)}
    require(
        len(batches) == len(catalog) == 55
        and len(base) == 158
        and not base.intersection(batches),
        "coverage",
    )
    library = {
        r["path"]: r for r in json.loads((DRIVE / "motions.json").read_bytes())["clips"]
    }
    for name, batch in batches.items():
        info = catalog[name]
        source = library[info["example_reference_path"]]
        allow = batch not in ("B2", "L1", "L2") and not name.startswith(
            "chr_coop_pass_drink_"
        )
        require(
            info["review_batch"] == batch
            and info["converted_track_sha256"] == source["key"],
            name + " source",
        )
        yield name, batch, source, allow


def normalized(rig):
    require(rig["target_sha256"] == SHA, "control")
    bones = rig["bones"]
    order = rig["core"]
    bind = {}
    for key in order:
        b = bones[key]
        m = np.array(b["bind_local"])
        bind[key] = bind.get(b["parent"], R.identity()) * R.from_matrix(m[:3, :3])
    hips = np.array(bones["Hips"]["origin_m"])
    result = {}
    inventory = []
    for name, batch, source, allow in entries():
        raw = (DRIVE / "tracks" / (source["key"] + ".bin")).read_bytes()
        require(sha256(raw).hexdigest() == source["key"], name)
        cols = source["bones"]
        require(
            len(set(cols)) == len(cols) and set(order) <= set(cols),
            name + " incomplete mapping",
        )
        data = (
            np.frombuffer(raw, "<f4")
            .reshape(source["frames"], 4 + 4 * len(cols))
            .astype(float)
        )
        times = data[:, 0]
        require(
            np.isfinite(data).all() and times[0] == 0 and np.all(np.diff(times) > 0),
            name + " grid",
        )
        meta = dict(
            clip=name,
            batch=batch,
            converted_sha256=source["key"],
            source_path=source["path"],
            keys=len(data),
            seconds=float(times[-1]),
            trial=allow,
            role="alternative" if batch == "M1-alt" else "primary",
        )
        inventory.append(meta)
        if not allow:
            continue
        # World bind deltas in drive83 already contain the donor rest-axis conversion.
        # Reconstruct recipient-local rotation while keeping recipient offsets untouched.
        positions = data[:, 1:4] * hips[1] + hips * [1, 0, 1]
        delta = {}
        local = {}
        world = {}
        xyz = {}
        for k in order:
            i = 4 + 4 * cols.index(k)
            q = data[:, i : i + 4]
            require(
                np.max(abs(np.linalg.norm(q, axis=1) - 1)) < 0.001, name + " rotation"
            )
            delta[k] = R.from_quat(q)
            goal = delta[k] * bind[k]
            parent = bones[k]["parent"]
            p = world.get(parent, R.identity())
            loc = p.inv() * goal
            values = loc.as_quat()
            for j in range(1, len(values)):
                if values[j] @ values[j - 1] < 0:
                    values[j] *= -1
            local[k] = values.astype("<f4")
            world[k] = p * R.from_quat(local[k])
            require(np.max((world[k] * goal.inv()).magnitude()) < 1e-5, k + " axis")
            offset = np.array(bones[k]["bind_local"])[:3, 3]
            if k == "Root":
                xyz[k] = np.tile(offset, (len(times), 1))
            else:
                xyz[k] = xyz[parent] + p.apply(positions if k == "Hips" else offset)
                if k != "Hips":
                    lengths = np.linalg.norm(xyz[k] - xyz[parent], axis=1)
                    require(
                        np.max(abs(lengths - bones[k]["length_m"])) < 1e-6,
                        k + " stretch",
                    )
        f = delta["Hips"].apply([0, 0, 1])
        yaw = np.unwrap(np.arctan2(f[:, 0], f[:, 2]))
        meta["hip_yaw_delta_deg"] = round(float(np.degrees(yaw[-1] - yaw[0])), 2)
        meta["hips_vertical_range_m"] = round(float(np.ptp(xyz["Hips"][:, 1])), 4)
        meta["body_step_deg"] = round(
            float(
                max(
                    np.degrees((v[1:] * v[:-1].inv()).magnitude()).max()
                    for k, v in world.items()
                    if k in order[:7] or k.endswith(("Leg", "Arm", "Foot", "Hand"))
                )
            ),
            2,
        )
        result[name] = (times.astype("<f4"), positions.astype("<f4"), local)
    require(len(result) == 37, "equipped route drift")
    return result, inventory


def append_glb(doc, raw, clips, *, expected_count=158, study="429 preview only"):
    n = struct.unpack_from("<I", raw, 12)[0]
    buf = bytearray(raw[28 + n :])
    require(
        len(buf) == doc["buffers"][0]["byteLength"]
        and len(doc["animations"]) == expected_count,
        "source GLB",
    )
    skin = doc["skins"][0]
    nodes = {doc["nodes"][i]["name"]: i for i in skin["joints"]}

    def accessor(values, kind):
        view = dict(buffer=0, byteOffset=len(buf), byteLength=values.nbytes)
        buf.extend(values.tobytes())
        a = dict(
            bufferView=len(doc["bufferViews"]),
            componentType=5126,
            count=len(values),
            type=kind,
        )
        if kind == "SCALAR":
            a.update(min=[0], max=[float(values[-1])])
        doc["bufferViews"].append(view)
        doc["accessors"].append(a)
        return len(doc["accessors"]) - 1

    require(
        set(clips).isdisjoint(c["name"] for c in doc["animations"]), "duplicate clip"
    )
    for name, (t, hips, local) in clips.items():
        time = accessor(t, "SCALAR")
        channels = []
        samplers = []
        for key, prop, values in [("Hips", "translation", hips)] + [
            (k, "rotation", v) for k, v in local.items()
        ]:
            channels.append(
                dict(sampler=len(samplers), target=dict(node=nodes[key], path=prop))
            )
            samplers.append(
                dict(
                    input=time,
                    output=accessor(
                        values, "VEC3" if prop == "translation" else "VEC4"
                    ),
                    interpolation="LINEAR",
                )
            )
        doc["animations"].append(
            dict(
                name=name,
                channels=channels,
                samplers=samplers,
                extras={"study": study},
            )
        )
    doc["buffers"][0]["byteLength"] = len(buf)
    data = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    data += b" " * (-len(data) % 4)
    return (
        struct.pack(
            "<4sIII4s", b"glTF", 2, 28 + len(data) + len(buf), len(data), b"JSON"
        )
        + data
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )


def validate(path, clips):
    old, g, _ = read(ROOM / MODEL)
    new, h, arr = read(path)
    n = struct.unpack_from("<I", old, 12)[0]
    m = struct.unpack_from("<I", new, 12)[0]
    require(
        new[28 + m : 28 + m + len(old) - 28 - n] == old[28 + n :], "old buffer changed"
    )
    for k, x in g.items():
        if k in ("animations", "accessors", "bufferViews"):
            require(h[k][: len(x)] == x, k)
        elif k != "buffers":
            require(x == h[k], k)
    require(len(h["animations"]) == 195, "candidate count")
    for a, (name, (t, hips, local)) in zip(
        h["animations"][158:], clips.items(), strict=True
    ):
        require(a["name"] == name and len(a["channels"]) == 54, name)
        for ch in a["channels"]:
            samp = a["samplers"][ch["sampler"]]
            target = ch["target"]
            key = h["nodes"][target["node"]]["name"]
            expect = hips if target["path"] == "translation" else local[key]
            require(
                np.array_equal(arr(samp["input"]).ravel(), t)
                and np.array_equal(arr(samp["output"]), expect),
                name + " reopen",
            )


def build():
    base = control.check()
    require(base["inputs"][MODEL] == SHA, "model changed")
    rig = json.loads((OUT / "rig.json").read_bytes())
    clips, rows = normalized(rig)
    raw, doc, _ = read(ROOM / MODEL)
    glb = append_glb(doc, raw, clips)

    def populate(d):
        for k in base["inputs"]:
            if k == MODEL:
                (d / k).write_bytes(glb)
            elif k in ("studio.js", "verify.cjs"):
                s = (ROOM / k).read_bytes()
                if k == "studio.js":
                    s = s.replace(
                        "試衣 428".encode(), "試衣 429 · 動作候選".encode()
                    ).replace("428 · 肩袖貼合".encode(), "429 · 動作候選".encode())
                    old = b"const climbStart=['climb_idle'"
                    require(s.count(old) == 1, "startup")
                    s = s.replace(
                        old,
                        b"const climbStart="
                        + json.dumps([k[4:] for k in clips]).encode()
                        + b".includes(startup)||['climb_idle'",
                    )
                else:
                    s = s.replace(b":19240/", b":19241/").replace(
                        b"actualClips.size===159", b"actualClips.size===196"
                    )
                (d / k).write_bytes(s)
            else:
                shutil.copyfile(ROOM / k, d / k)
        (d / "stage.json").write_text(json.dumps(dict(port=PORT)))
        meta = dict(
            inputs={k: control.release.digest(d / k) for k in base["inputs"]},
            generated={},
        )
        (d / "429.json").write_text(json.dumps(meta, indent=2))

    def confirm(d):
        validate(d / MODEL, clips)
        require((d / MODEL).read_bytes() == glb, "existing trial differs")
        control.release.amemori_room.verify(
            d, False, json.loads((d / "429.json").read_bytes()), URL, ENTRY
        )

    control.release.amemori_room.stage(STAGE, populate, confirm)
    EXP.mkdir(parents=True, exist_ok=True)
    (EXP / "trial.json").write_text(json.dumps(rows, indent=2))
    print(URL + ENTRY, control.release.digest(STAGE / MODEL))
    print(
        [(r["clip"], r.get("hip_yaw_delta_deg")) for r in rows if "turn" in r["clip"]]
    )


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(MANIFEST.read_bytes())
        control.release.amemori_room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            control.release.amemori_room.serve(STAGE, m, ENTRY)
        print("Verified 429", URL + ENTRY, m["inputs"][MODEL])
    else:
        build()
