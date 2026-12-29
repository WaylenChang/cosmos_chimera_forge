"""Build a separate equipped-motion room, keeping 796 and its mounted data read-only."""

import copy
import sys
import os
import json
import struct
from collections import defaultdict
import numpy as np
from motion794_stage import (
    m,
    channel_data,
    edit_track,
    once,
    dumps,
    read,
    write,
    group,
    BASE_ENTRY,
)
from motion797_travel import ROOT, PLAN, mount
from motion797_perf import optimize, FITTING


class Prev:
    STAGE = FITTING / "motion796"
    URL = "http://127.0.0.1:19608"
    META = STAGE / "796.json"


REV = int(os.environ.get("AGC_ROOM", "800"))
STAGE = FITTING / ("motion" + str(REV))
PORT = 19609 + REV - 797
URL = "http://127.0.0.1:" + str(PORT)
META = STAGE / (str(REV) + ".json")
OUT = ROOT / ("room" + str(REV))
ENTRY = BASE_ENTRY + "&gait=atk_sword_2h_whirlwind"


def menu(js, rows):
    allrows = {r["clip"]: r for r in PLAN + rows}
    data = {
        k: dict(
            label=r["label"],
            family=r["family"],
            camera=r["camera"],
            mode=r.get("mode"),
            adventure=r.get("adventure", False),
        )
        for k, r in allrows.items()
    }
    i = js.index("const combat794=") + len("const combat794=")
    _, j = json.JSONDecoder().raw_decode(js, i)
    js = js[:i] + dumps(data) + js[j:]
    js = once(js, "雨森 794 武器動作", f"雨森 {REV} 武器動作")
    js = once(
        js,
        "if(row.family!==type)continue;",
        "if(row.family!==type||row.adventure)continue;",
    )
    js = once(
        js,
        "action794.onchange=()=>{",
        """for(const [mode,name] of Object.entries({jump:'跳躍',run:'奔跑',roll:'翻滾'})){
   const group=document.createElement('optgroup'); group.label='持武冒險 · '+name;
   for(const [key,row] of Object.entries(combat794)){
    if(row.adventure&&row.mode===mode)group.append(new Option(row.label,key));
   }
   action794.append(group);
 }
 action794.onchange=()=>{""",
    )
    js = once(
        js,
        "if(startup?.startsWith('atk_')){yaw=0.74;pitch=0.025;zoom=/spear|whirlwind|staff|scythe/.test(startup)?.56:.74}",
        "if(/^(atk|adv)_/.test(startup)){yaw=/dual_cross|flurry/.test(startup)?0:.62;pitch=.035;zoom=/whirlwind/.test(startup)?.42:/spear|staff|scythe|flurry|roll|spin|jump|dash|dual_cross/.test(startup)?.49:.68}",
    )
    title = "796 · 雨森 武器連段與空中攻擊"
    assert js.count(title) == 2
    return js.replace(title, f"{REV} · 雨森 旋風斬與持武冒險")


def build(test=False):
    OUT.mkdir(exist_ok=True)
    meta = read(Prev.META)
    assert meta["inputs"]["studio.js"].startswith("adac86c1") and meta["inputs"][
        m.MODEL
    ].startswith("b55bf895")
    m.room.verify(
        Prev.STAGE, True, meta, Prev.URL, BASE_ENTRY + "&gait=atk_sword_2h_front"
    )
    for k in ["studio.js", m.MODEL]:
        assert m.digest(ROOT / "baseline" / k) == meta["inputs"][k]
    js = (ROOT / "baseline/studio.js").read_text("utf8")
    if test:
        m.assemble(
            Prev,
            STAGE,
            OUT,
            META,
            PORT,
            meta,
            (ROOT / "baseline" / m.MODEL).read_bytes(),
            optimize(js).encode(),
            [],
        )
        return
    raw, d, a = m.read(ROOT / "baseline" / m.MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    index = {c["name"]: c for c in d["animations"]}
    changes = []
    names = []
    rows = []
    tags = defaultdict(list)
    movement = "stride2" if REV >= 800 else "travel"
    for folder in ["heavy/variant_k", "dual", "shield", movement]:
        for r in read(ROOT / folder / "trial.json"):
            k = r["clip"]
            assert k not in changes + names
            source_dir = folder
            if REV >= 800 and k == "chr_atk_dual_cross":
                source_dir = "dual/wide/impact"
                (r,) = read(ROOT / source_dir / "trial.json")
                assert r["clip"] == k
                assert m.digest(ROOT / source_dir / (k + ".npz")).startswith("638f9aec")
            r.update(folder=source_dir, file=k + ".npz")
            if folder != movement:
                r.update(family=folder.split("/")[0])
            r.setdefault("events", [r["event"]] if r.get("event") else [])
            r.setdefault("event", 0)
            if k in index:
                changes.append(k)
            else:
                names.append(k)
                index[k] = copy.deepcopy(index[r["template"]])
                index[k]["name"] = k
                d["animations"].append(index[k])
            rows.append(r)
            tags[r["camera"]].append(r)
    start = len(d["accessors"])
    firstview = len(d["bufferViews"])
    original_size = len(binary)
    print("Preparing", len(names), len(changes), flush=True)
    for tag, subset in tags.items():
        i, j, g = group(js, tag)
        original = copy.deepcopy(g["tracks"])
        for r in subset:
            k = r["clip"]
            p = ROOT / r["folder"] / r["file"]
            r.setdefault("source", m.digest(p))
            assert r["source"] == m.digest(p), p
            q = dict(np.load(p))
            channel_data(q, d, binary, index[k], r)
            index[k]["extras"].update(
                study=str(REV),
                locomotion=r.get("mode"),
                adventure=r.get("adventure", False),
            )
            t = copy.deepcopy(original[r["template"]])
            g["tracks"][k] = (
                mount(t, q, r) if r["folder"] == movement else edit_track(r, t, q, js)
            )
            g["labels"][k] = r["label"]
        js = js[:i] + dumps(g) + js[j:]
    js = once(
        js,
        "const climbStart=",
        "const climbStart=" + dumps([k[4:] for k in names]) + ".includes(startup)||",
    )
    js = optimize(menu(js, rows))
    if REV >= 800:
        from motion799 import pipeline

        js = pipeline(js)
    # Share identical samples across the carriers without losing any channel.
    cache = {}
    remap = {}
    views = d["bufferViews"][firstview:]
    acc = d["accessors"][start:]
    del d["bufferViews"][firstview:]
    del d["accessors"][start:]
    size = original_size
    for i, x in enumerate(acc):
        v = views[x["bufferView"] - firstview]
        z = v["byteOffset"]
        data = bytes(binary[z : z + v["byteLength"]])
        value = (x["type"], x["count"], data)
        if value not in cache:
            cache[value] = len(d["accessors"])
            x["bufferView"] = len(d["bufferViews"])
            d["accessors"].append(x)
            v["byteOffset"] = size
            d["bufferViews"].append(v)
            binary[size : size + len(data)] = data
            size += len(data)
        remap[i + start] = cache[value]
    del binary[size:]
    for k in names + changes:
        for s in index[k]["samplers"]:
            for key in ("input", "output"):
                s[key] = remap[s[key]]
    del cache
    print("Packaging", len(js), len(binary), flush=True)
    m.assemble(
        Prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        m.encode(d, binary),
        js.encode("utf8"),
        names,
        replacements=changes,
    )
    write(OUT / "trial.json", rows)
    write(OUT / "plan.json", dict(added=names, revised=changes, total=len(index)))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        m.room.serve(STAGE, read(META), ENTRY)
    elif "--verify" in sys.argv:
        m.room.verify(STAGE, True, read(META), URL, ENTRY)
    else:
        build("--engine" in sys.argv)
