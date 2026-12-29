"""Package a verified 793 sibling. Never edit an existing stage, its assets or the release."""

import sys
import json
import struct
import copy
import os
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion745_stage as m
from motion430_stage import ENTRY as BASE_ENTRY
from motion794_mobile import HOME, group, adjust


class Prev:
    STAGE = HOME.parent / "astraArt18/fitting/motion793"
    META = STAGE / "793.json"
    URL = "http://127.0.0.1:19605"


REV = int(os.environ.get("MOTION794_BUILD", "796"))
OUT = HOME / ("room" + str(REV))
STAGE = Prev.STAGE.with_name("motion" + str(REV))
META = STAGE / f"{REV}.json"
PORT = 19606 + REV - 794
URL = f"http://127.0.0.1:{PORT}"
ENTRY = BASE_ENTRY + "&gait=atk_sword_2h_front"


def read(path):
    return json.loads(path.read_bytes())


def dumps(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def write(path, x):
    path.write_text(
        json.dumps(x, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf8"
    )


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError((old[:72], text.count(old)))
    return text.replace(old, new)


def channel_data(q, d, binary, c, row):
    n = row["frames"]
    u = q["time"]
    assert len(u) == n * 4 + 1 and np.allclose(u, np.arange(4 * n + 1) / 120)
    clock = m.append(d, binary, u)
    d["accessors"][clock].update(
        type="SCALAR", min=[0.0], max=[float(np.float32(n / 30))]
    )
    c["extras"] = dict(
        study=str(REV),
        events30=row["events"],
        source=row["template"],
        family=row["family"],
    )
    if row["events"]:
        c["extras"].update(eventFrame30=row["event"], eventSeconds=row["event"] / 30)
    assert (
        len(c["channels"])
        == len(c["samplers"])
        == len({x["sampler"] for x in c["channels"]})
        == 54
    )
    for ch in c["channels"]:
        tar = ch["target"]
        b = d["nodes"][tar["node"]]["name"]
        if tar["path"] == "translation":
            assert b == "Hips"
            b = "hip"
        else:
            assert tar["path"] == "rotation"
        v = q[b].astype("<f4")
        assert np.isfinite(v).all() and len(v) == len(u)
        slot = m.append(d, binary, v if b == "hip" else m.continuous(v))
        if b == "hip":
            d["accessors"][slot].update(
                type="VEC3", min=v.min(0).tolist(), max=v.max(0).tolist()
            )
        c["samplers"][ch["sampler"]].update(
            input=clock, output=slot, interpolation="LINEAR"
        )


def edit_track(row, t, q, js):
    if row["family"] == "mobile":
        return adjust(
            t, row["camera"], row["clip"], q["idx"], q["offset"], row["event"] * 4
        )
    assert t["held"] == row["held"], row
    if "pose" in t:
        section = js.split(f"function apply{row['camera']}(v){{")[1].split("\n }")[0]
        rate = 240 if ".time*240" in section else 120
        assert f".time*{rate}" in section
        n = row["frames"] * (rate // 30) + 1
        p = m.sample(q["time"], q["origin"], n)
        r = m.sample(q["time"], R.from_matrix(q["rotation"]).as_quat(), n, True)
        t["pose"] = np.c_[p, m.continuous(r)].tolist()
    for f in ["mount", "left_mount"]:
        if f in t:
            t[f] = q[f].reshape(4, 4).T.flatten().tolist()
    return t


def install(js, rows):
    ui = Path(__file__).with_name("motion794_controls.js").read_text("utf8")
    menu = {r["clip"]: {k: r[k] for k in ("label", "family", "camera")} for r in rows}
    for key, obj in [
        ("COMBAT794", menu),
        ("PAIRED794", read(HOME / "dual/parts.json")),
        ("SHIELD794", read(HOME / "shield/parts.json")),
    ]:
        ui = once(ui, key, dumps(obj))
    js = once(
        js,
        "propsBox.append(title,prop,message);",
        "propsBox.append(title,prop,message);\n" + ui,
    )
    js = once(
        js,
        "$('wardrobeTools').append(wardrobe,propsBox);",
        "$('wardrobeTools').append(wardrobe,propsBox);\n  queueMicrotask(()=>($('roomPanel0')||$('motions').parentElement).prepend(strip794));\n  for(const [k,r] of Object.entries(combat794))motionTranslations.set(k,r.label);",
    )
    js = once(
        js,
        "fit(view,time);\n   const meta=asset?.model?.userData;",
        "fit(view,time);\n   update794(view);\n   const meta=asset?.model?.userData;",
    )
    js = once(
        js,
        "const m=props613.parts[k],g=",
        "const m=paired794[(k==='left'?left794:right794).value][k],g=",
    )
    for tag in (548, 560, 587):
        i = js.index(f"function apply{tag}(v){{")
        j = js.index("\n }", i)
        body = js[i:j]
        body = once(
            body,
            "const m=(",
            "const m=(k==='sword'&&combat794[key]&&main794.value!=='sword'?shield794[main794.value]:(",
        )
        body = once(
            body, "),g=new THREE.BufferGeometry();", ")),g=new THREE.BufferGeometry();"
        )
        js = js[:i] + body + js[j:]
    orient = "yaw=0;pitch=0;zoom=1.04;"
    assert js.count(orient) == 2
    js = js.replace(
        orient,
        "if(startup?.startsWith('atk_')){yaw=0.74;pitch=0.025;zoom=/spear|whirlwind|staff|scythe/.test(startup)?.56:.74}else{"
        + orient
        + "}",
        1,
    )
    return js


def build():
    OUT.mkdir(exist_ok=True)
    meta = read(Prev.META)
    assert meta["inputs"]["studio.js"].startswith("84caaaf8") and meta["inputs"][
        m.MODEL
    ].startswith("c7d8e2eb")
    m.room.verify(
        Prev.STAGE, True, meta, Prev.URL, BASE_ENTRY + "&gait=atk_sword_2h_whirlwind"
    )
    for name in ["studio.js", m.MODEL]:
        assert m.digest(HOME / "baseline" / name) == meta["inputs"][name]
    raw, d, a = m.read(HOME / "baseline" / m.MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    js = (HOME / "baseline/studio.js").read_text("utf8")
    assert js.count("793 · 雨森 重擊與旋風斬") == 2
    js = js.replace("793 · 雨森 重擊與旋風斬", f"{REV} · 雨森 武器連段與空中攻擊")
    index = {c["name"]: c for c in d["animations"]}
    added = []
    replaced = []
    rows = []
    byTag = defaultdict(list)
    for family in ("heavy", "dual", "shield", "mobile"):
        source_dir = "heavy/v3" if family == "heavy" else family
        for row in read(HOME / source_dir / "trial.json"):
            row["folder"] = source_dir
            k = row["clip"]
            row.update(family=family, trial=True)
            row.setdefault("events", [row["event"]])
            assert all(0 < e < row["frames"] for e in row["events"])
            assert k not in added + replaced
            if k in index:
                replaced.append(k)
            else:
                added.append(k)
                c = copy.deepcopy(index[row["template"]])
                c["name"] = k
                d["animations"].append(c)
                index[k] = c
            byTag[row["camera"]].append(row)
            rows.append(row)
    for tag, subset in byTag.items():
        i, j, g = group(js, tag)
        template = copy.deepcopy(g["tracks"])
        for row in subset:
            k = row["clip"]
            row["file"] = (
                (
                    "fixed_"
                    if row["family"] == "mobile"
                    and (row["camera"] == 446 or "harpoon" in k)
                    else ""
                )
                + k
                + ".npz"
            )
            file = HOME / row["folder"] / row["file"]
            digest = m.digest(file)
            assert digest == row.get("source", digest), k
            row.update(source=digest)
            q = dict(np.load(file, allow_pickle=False))
            channel_data(q, d, binary, index[k], row)
            g["tracks"][k] = edit_track(
                row, copy.deepcopy(template[row["template"]]), q, js
            )
            g["labels"][k] = row["label"]
        js = js[:i] + dumps(g) + js[j:]
        if tag != 446:
            old = list(template)
            if tag == 499:
                old.insert(2, old.pop(old.index("chr_atk_sword_2h_whirlwind")))
            sel = json.dumps(old) + ".includes(view.clip?.name)"
            assert js.count(sel) == 2, (tag, js.count(sel))
            js = js.replace(sel, f"Object.hasOwn(props{tag}.tracks,view.clip?.name)")
    js = once(
        js,
        "const climbStart=",
        "const climbStart=" + dumps([k[4:] for k in added]) + ".includes(startup)||",
    )
    js = install(js, rows)
    print("Building", len(added), "new and", len(replaced), "replaced", flush=True)
    m.assemble(
        Prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        m.encode(d, binary),
        js.encode("utf8"),
        added,
        replacements=replaced,
    )
    write(OUT / "trial.json", rows)
    write(
        OUT / "plan.json",
        dict(
            added=added,
            replaced=replaced,
            retained=len(index) - len(rows),
            catalog=len(index),
        ),
    )


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        m.room.serve(STAGE, read(META), ENTRY)
    elif "--verify" in sys.argv:
        m.room.verify(STAGE, True, read(META), URL, ENTRY)
    else:
        build()
