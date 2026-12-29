"""Package a separate 802 descendant. Preserve original names and clocks."""

import os

os.environ.setdefault("AGC_ROOM", "803")
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import base64
import copy
import json
import sys
import struct
from collections import defaultdict
from pathlib import Path
from motion797_stage import (
    ENTRY,
    FITTING,
    REV,
    PORT,
    STAGE,
    META,
    OUT,
    URL,
    ROOT,
    m,
    read,
    write,
    group,
    channel_data,
    edit_track,
    dumps,
    once,
    mount,
    np,
)

HOME = ROOT.parent / "motion803"


class Before:
    STAGE = FITTING / "motion802"
    URL = "http://127.0.0.1:19614"
    META = STAGE / "802.json"


def banner(src):
    # A two-sided forked field sewn to the existing upper shaft, with piping
    # and a centered lozenge. Keep the original head and grip coordinates.
    def decode(k, dtype):
        return np.frombuffer(base64.b64decode(src[k]), dtype).reshape(-1, 3).tolist()

    p, c, i = decode("position", "<f4"), decode("color", "<f4"), decode("index", "<u2")

    def point(u, v):
        z = 0.014 + u * (0.47 - 0.145 * (1 - abs(v * 2 - 1)))
        return [0.047 * np.sin(7 * u + v * 1.7) * u, 0.56 + 0.39 * v - 0.083 * u, z]

    def tri(a, b, d, color):
        i.append([len(p), len(p) + 1, len(p) + 2])
        p.extend([point(*v) for v in (a, b, d)])
        c.extend([color] * 3)

    gold = [0.93, 0.54, 0.137]
    for a in range(24):
        for b in range(16):
            u, v = a / 24, b / 16
            z = abs((a + 0.5) / 24 - 0.41) + 0.84 * abs((b + 0.5) / 16 - 0.5)
            color = (
                gold
                if a in (0, 23) or b in (0, 15) or 0.16 < z < 0.24
                else [0.5, 0.028, 0.069]
                if z > 0.16
                else [0.97, 0.82, 0.5]
            )
            for k, j in [
                ((u, v), (u + 1 / 24, v)),
                ((u + 1 / 24, v + 1 / 16), (u, v + 1 / 16)),
            ]:
                tri(k, j, (u + 1 / 24, v + 1 / 16) if k == (u, v) else (u, v), color)
    assert len(p) < 65536
    return {
        key: base64.b64encode(np.asarray(data, dtype).tobytes()).decode()
        for key, data, dtype in (
            ("position", p, "<f4"),
            ("color", c, "<f4"),
            ("index", i, "<u2"),
        )
    }


def menu803(js, rows):
    i = js.index("const combat794=") + len("const combat794=")
    data, j = json.JSONDecoder().raw_decode(js, i)
    for r in rows:
        k = r["clip"]
        data[k] = {
            key: r[key]
            for key in (
                "label",
                "family",
                "camera",
                "mode",
                "adventure",
                "direction",
                "baseClip",
                "variant",
            )
            if key in r
        }
        if r.get("mode") == "roll":
            data[k]["direction"] = "side" if r.get("adventure") else "forward"
    for verb, label in [("front", "直拳"), ("dash", "衝刺拳"), ("sweep", "勾拳")]:
        data["chr_atk_unarmed_fist_" + verb] = dict(
            family="unarmed", camera=0, label="徒手・" + label
        )
    stems = {
        k[8:-5]: dict(
            family=v["family"],
            label=v["label"]
            .split("・")[0]
            .split(" · ")[0]
            .replace("持武行走", "")
            .replace("持武走路", "")
            .replace("走路", "")
            .strip(),
        )
        for k, v in data.items()
        if k.startswith("chr_adv_") and k.endswith("_walk")
    }
    assert len(stems) == 40, stems
    for stem in stems:
        for action in (
            "adv_{}_walk",
            "adv_{}_run",
            "def_{}_guard",
            "def_{}_block",
            "hit_{}_front",
        ):
            assert "chr_" + action.format(stem) in data, (action, stem)
    for k, row in data.items():
        base = row.get("baseClip", k)
        if row["family"] == "dual":
            stem = "dual"
        elif base in ("chr_atk_dash", "chr_atk_melee_front", "chr_atk_melee_sweep"):
            stem = "axe_hammer_2h"
        elif base in ("chr_atk_melee_burst", "chr_atk_axe_hammer_2h_dash"):
            stem = "axe_2h"
        else:
            stem = next(
                (
                    s
                    for s in sorted(stems, key=len, reverse=True)
                    if base[8:].startswith(s + "_")
                ),
                None,
            )
        assert stem in stems, (k, stem)
        row["stem"] = stem
    js = js[:i] + dumps(data) + js[j:]
    i = js.index("for(const [type,label] of Object.entries({heavy:")
    j = js.index("const rollPairs802=", i)
    picker = Path(__file__).with_name("motion803_picker.js").read_text("utf-8-sig")
    js = (
        js[:i]
        + once(picker, "WEAPONS803", dumps(stems))
        + "\n window.armed803={resolve:variant803,menu:combat794};\n "
        + js[j:]
    )
    changes = [
        ("c.name===action794.value", "c.name===variant803(action794.value)"),
        ("heading794,action794,", "heading794,weapon803,action794,"),
        (
            "[action794,left794,right794,main794]",
            "[weapon803,action794,left794,right794,main794]",
        ),
        (
            "action794.value=row?k:'';",
            "if(row)filter803(row.stem);action794.value=row?(row.baseClip||k):'';",
        ),
        (
            "box.onchange=()=>{\n     for(const v of views){",
            "box.onchange=()=>{\n     if(action794.value&&variant803(action794.value)!==views[0]?.clip?.name){action794.onchange();return}\n     for(const v of views){",
        ),
        ("!/^chr_(atk|adv)_sword_1h_/", "!/^chr_(atk|adv|def|hit)_sword_1h_/"),
        (
            "const startup=url.get('gait');",
            "const raw803=url.get('gait');const startup=raw803?window.armed803.resolve('chr_'+raw803).slice(4):raw803;",
        ),
        (
            "const climbStart=",
            "const climbStart=!!window.armed803.menu['chr_'+startup]||",
        ),
        ("if(/^(atk|adv)_/.test(startup))", "if(/^(atk|adv|hit|def)_/.test(startup))"),
        (
            "spear|staff|scythe|flurry|roll|spin|jump|dash|dual_cross",
            "spear|banner|staff|scythe|flurry|roll|spin|jump|dash|dual_cross",
        ),
        ("雨森 802 武器動作", f"雨森 {REV} 武器動作"),
    ]
    for old, new in changes:
        js = once(js, old, new)
    js = js.replace("802 · 雨森 武器動作與落地重擊", f"{REV} · 雨森 持武移動與防禦")
    write(OUT / "menu.json", dict(types=stems, actions=data))
    return js


def tune(js):
    # Synchronous interpolation consumes the operands immediately. No retained
    # references, substep changes or time-dependent worker shortcuts.
    js = once(
        js,
        "const combat794=",
        "const p803=new THREE.Vector3(),q803=new THREE.Quaternion();\n const combat794=",
    )
    for old, new in [
        ("new THREE.Vector3().fromArray(b),u", "p803.fromArray(b),u"),
        ("new THREE.Quaternion().fromArray(b,3),u", "q803.fromArray(b,3),u"),
    ]:
        assert js.count(old) == 29
        js = js.replace(old, new)
    # Resolve the same local Three.js library while the model is loading.
    # Each isolated worker still executes the original source and checks its mount.
    js = once(
        js,
        "new Blob([workerSource415[key]??workerSource415.silk]",
        """new Blob(['importScripts('+JSON.stringify(new URL('/vendor/three.min.js',location.href).href)+');\\n',workerSource415[key]??workerSource415.silk]""",
    )
    return js


def compress(doc, binary, first, view, offset, clips):
    # Identical arrays in different takes may share a read-only glTF accessor.
    entries = doc["accessors"][first:]
    views = doc["bufferViews"][view:]
    assert len(entries) == len(views)
    del doc["accessors"][first:]
    del doc["bufferViews"][view:]
    cache, remap = {}, {}
    pos = offset
    for j, (a, v) in enumerate(zip(entries, views)):
        assert a["bufferView"] == view + j
        idx = v["byteOffset"]
        value = bytes(binary[idx : idx + v["byteLength"]])
        key = (a["type"], a["count"], value)
        if key not in cache:
            cache[key] = len(doc["accessors"])
            a["bufferView"] = len(doc["bufferViews"])
            v["byteOffset"] = pos
            doc["accessors"].append(a)
            doc["bufferViews"].append(v)
            binary[pos : pos + len(value)] = value
            pos += len(value)
        remap[first + j] = cache[key]
    for clip in clips:
        for s in clip["samplers"]:
            for k in ("input", "output"):
                s[k] = remap[s[k]]
    delta = len(binary) - pos
    del binary[pos:]
    return delta


def build(test=False):
    assert REV >= 803 and not STAGE.exists()
    meta = read(Before.META)
    m.room.verify(Before.STAGE, True, meta, Before.URL, ENTRY)
    assert meta["inputs"][m.MODEL].startswith("b5c0cbb4") and meta["inputs"][
        "studio.js"
    ].startswith("d02e1056")
    OUT.mkdir(exist_ok=True)
    raw, d, a = m.read(Before.STAGE / m.MODEL)
    js = (Before.STAGE / "studio.js").read_text("utf8")
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    clips = {c["name"]: c for c in d["animations"]}
    base, added, revised = set(clips), [], []
    rows = [
        r
        for name in ("heavy", "dual", "shield", "support")
        for r in read(HOME / name / "trial.json")
    ]
    groups = defaultdict(list)
    assert len(rows) == len(set(r["clip"] for r in rows))
    start, view, offset = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    for r in rows:
        k = r["clip"]
        groups[r["camera"]].append(r)
        if k in base:
            revised.append(k)
        else:
            clips[k] = dict(copy.deepcopy(clips[r["template"]]), name=k)
            d["animations"].append(clips[k])
            added.append(k)
    for tag, items in groups.items():
        if tag:
            i, j, g = group(js, tag)
            original = g["tracks"].copy()
        for r in items:
            k = r["clip"]
            p = HOME / r["folder"] / r["file"]
            assert m.digest(p) == r["source"], k
            q = dict(np.load(p))
            channel_data(q, d, binary, clips[k], r)
            clips[k]["extras"].update(
                study=str(REV),
                locomotion=r.get("mode"),
                adventure=r.get("adventure", False),
            )
            if r.get("mode") == "roll":
                clips[k]["extras"]["rollDirection"] = (
                    "side" if r.get("adventure") else "forward"
                )
            if tag:
                t = copy.deepcopy(original[r["template"]])
                g["tracks"][k] = (
                    mount(t, q, dict(r, events=[]))
                    if r["family"] == "mobile"
                    else edit_track(r, t, q, js)
                )
                g["labels"][k] = r["label"]
        if tag:
            js = js[:i] + dumps(g) + js[j:]
    saved = compress(d, binary, start, view, offset, [clips[r["clip"]] for r in rows])
    initial = json.JSONDecoder().raw_decode(js.split("const combat794=")[1])[0]
    initial.update({r["clip"]: r for r in rows})
    for tag in [516, 529]:
        i, j, g = group(js, tag)
        g["parts"]["banner"] = banner(g["parts"]["spear"])
        for k, t in list(g["tracks"].items()):
            if "_spear_2h_" not in k:
                continue
            if k not in initial:
                initial[k] = dict(
                    label="長槍・" + ("突刺" if k.endswith("_front") else "投擲")
                )
            name = k.replace("spear_2h", "banner_2h")
            assert name not in clips and t["held"] == "spear"
            c = dict(copy.deepcopy(clips[k]), name=name)
            c.setdefault("extras", {}).update(study=str(REV), source=k)
            d["animations"].append(c)
            clips[name] = c
            added.append(name)
            g["tracks"][name] = dict(t, held="banner")
            label = initial[k]["label"].replace("長槍", "軍旗").replace("矛", "軍旗")
            g["labels"][name] = label
            if (
                not any(r["clip"] == k for r in rows)
                and k
                not in json.JSONDecoder().raw_decode(js.split("const combat794=")[1])[0]
            ):
                rows.append(
                    dict(
                        clip=k,
                        label=initial[k]["label"],
                        camera=tag,
                        held="spear",
                        family="heavy",
                        retained=True,
                    )
                )
            extras = c["extras"]
            rows.append(
                dict(
                    clip=name,
                    template=k,
                    label=label,
                    camera=tag,
                    held="banner",
                    family="heavy",
                    alias=True,
                    frames=round(
                        d["accessors"][c["samplers"][0]["input"]]["max"][0] * 30
                    ),
                    adventure=k.startswith("chr_adv"),
                    mode=initial[k].get("mode"),
                    events=extras.get("events30", []),
                    event=extras.get("eventFrame30", 0),
                )
            )
        js = js[:i] + dumps(g) + js[j:]
    js = tune(menu803(js, rows))
    print(
        len(clips),
        len(rows),
        len(added),
        len(revised),
        len(js),
        len(binary),
        "saved",
        saved,
        flush=True,
    )
    if test:
        return
    m.assemble(
        Before,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        m.encode(d, binary),
        js.encode("utf8"),
        added,
        replacements=revised,
    )
    write(OUT / "trial.json", rows)
    write(
        OUT / "plan.json",
        dict(
            added=added,
            revised=revised,
            saved=saved,
            total=len(clips),
            baseline=meta["inputs"],
        ),
    )


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        m.room.serve(STAGE, read(META), ENTRY)
    elif "--verify" in sys.argv:
        m.room.verify(STAGE, True, read(META), URL, ENTRY)
    else:
        build("--check" in sys.argv)
