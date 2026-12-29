"""Assemble a pinned 800 sibling with new attack tracks, mounts and labels."""

import os
import sys

os.environ.setdefault("AGC_ROOM", "802")
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import copy
import json
import struct
from collections import defaultdict
from motion797_stage import (
    m,
    ENTRY,
    FITTING,
    REV,
    PORT,
    STAGE,
    META,
    OUT,
    URL,
    ROOT,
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
from motion801_base import HOME, CONTROL, profile
from motion801_plant import plant
from motion801_perf import optimize


class Before:
    STAGE = FITTING / "motion800"
    URL = "http://127.0.0.1:19612"
    META = STAGE / "800.json"


def rows801():
    rows = []
    for name, count in [("heavy", 35), ("dual", 14), ("shield", 24), ("base", 27)]:
        batch = read(HOME / name / "trial.json")
        if name == "base":
            batch = [r for r in batch if r["family"] == "mobile"]
        assert len(batch) == count
        for r in batch:
            assert r["folder"] == name
            if r.get("mode") == "roll":
                assert not r["adventure"] and r["event"] == 46
                r["direction"] = "forward"
            rows.append(r)
    assert len(set(r["clip"] for r in rows)) == len(rows)
    return rows


def ui(s, rows):
    i = s.index("const combat794=") + len("const combat794=")
    menu, j = json.JSONDecoder().raw_decode(s, i)
    for k, r in menu.items():
        if r.get("adventure") and r.get("mode") == "roll":
            r.update(label=r["label"].replace("翻滾", "側翻閃避"), direction="side")
    for r in rows:
        menu[r["clip"]] = {
            k: r[k]
            for k in ("label", "family", "camera", "mode", "adventure", "direction")
            if k in r
        }
    assert len([r for r in menu.values() if r.get("direction") == "forward"]) == 38
    s = s[:i] + dumps(menu) + s[j:]
    i = s.index("const cuts452=") + len("const cuts452=")
    cuts, j = json.JSONDecoder().raw_decode(s, i)
    s = s[:i] + dumps({"chr_perfect_block": cuts["chr_perfect_block"]}) + s[j:]
    i = s.index("function apply548(v){")
    j = s.index("\n }", i)
    kit = once(
        s[i:j],
        "const obj=kit.shield;",
        "const obj=kit.shield;obj.visible=!/^chr_(atk|adv)_sword_1h_/.test(key);",
    )
    s = s[:i] + kit + s[j:]
    s = once(s, "main794=picker794('main','盾搭配'", "main794=picker794('main','主手'")
    s = s.replace("800 · 雨森 旋風斬與持武冒險", f"{REV} · 雨森 武器動作與落地重擊")
    s = s.replace("雨森 800 武器動作", f"雨森 {REV} 武器動作")
    # A roll always starts a new preview, never a strike out of the previous side dodge.
    s = once(
        s,
        "action794.onchange=()=>{",
        """const rollPairs802=new Map();
 for(const [key,row] of Object.entries(combat794)){
   if(row.mode!=='roll')continue;
   const id=key.slice(8);
   if(!rollPairs802.has(id))rollPairs802.set(id,{});
   const entry=rollPairs802.get(id);
   if(row.direction==='forward'&&!row.adventure)entry.forward=key;
   else if(row.direction==='side'&&row.adventure)entry.side=key;
   else throw Error('Invalid armed roll '+key);
 }
 function rollChoice802(id,dir,attack){
   const pair=rollPairs802.get(id);
   if(!pair||(attack&&dir!=='forward'))return null;
   return attack?pair.forward??null:dir==='side'?pair.side??null:null;
 }
 action794.onchange=()=>{
   const k=action794.value,r=combat794[k];
   if(r?.mode==='roll'&&rollChoice802(k.slice(8),r.direction,!r.adventure)!==k)throw Error('Invalid roll branch');""",
    )
    assert "空中迴轉亂舞" not in s
    return s


def build():
    assert REV >= 802
    if STAGE.exists():
        raise FileExistsError(
            "Preserve the mounted room and receipts. Choose a fresh AGC_ROOM."
        )
    OUT.mkdir(exist_ok=True)
    files = OUT / "poses"
    files.mkdir(exist_ok=True)
    meta = read(Before.META)
    m.room.verify(Before.STAGE, True, meta, Before.URL, ENTRY)
    for key, pin in [(m.MODEL, "9814074e"), ("studio.js", "ad33d7ca")]:
        assert m.digest(CONTROL / key) == meta["inputs"][key] and meta["inputs"][
            key
        ].startswith(pin)
    raw, doc, arr = m.read(CONTROL / m.MODEL)
    b = profile(doc, arr)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    clips = {c["name"]: c for c in doc["animations"]}
    rows = rows801()
    s = (CONTROL / "studio.js").read_text("utf8")
    source = (ROOT / "baseline/studio.js").read_text("utf8")
    assert m.digest(ROOT / "baseline/studio.js").startswith("adac86c1")
    groups = defaultdict(list)
    for r in rows:
        groups[r["camera"]].append(r)
    seen = {}
    for tag, items in groups.items():
        i, j, g = group(s, tag)
        tracks = copy.deepcopy(g["tracks"])
        donor = (
            group(source, tag)[2]["tracks"]
            if any(r["family"] == "mobile" for r in items)
            else None
        )
        for r in items:
            k = r["clip"]
            c = clips[k]
            p = HOME / r["folder"] / r["file"]
            assert m.digest(p) == r["source"], k
            q = dict(np.load(p))
            if r.get("mode") and not r.get("adventure"):
                plant(q, r["mode"], b)
            channel_data(q, doc, binary, c, r)
            c["extras"].update(
                study=str(REV),
                locomotion=r.get("mode"),
                adventure=r.get("adventure", False),
            )
            if r.get("direction"):
                c["extras"]["rollDirection"] = r["direction"]
            if r["family"] == "mobile":
                track = mount(copy.deepcopy(donor[r["template"]]), q, r)
            else:
                track = edit_track(r, copy.deepcopy(tracks[r["template"]]), q, s)
            g["tracks"][k] = track
            g["labels"][k] = r["label"]
            f = files / (k + ".npz")
            np.savez(f, **q)
            r.update(packed=m.digest(f))
            seen[k] = tag
        s = s[:i] + dumps(g) + s[j:]
    s = ui(optimize(s), rows)
    result = m.encode(doc, binary)
    print("Packing", len(seen), len(result), len(s), flush=True)
    m.assemble(
        Before,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        result,
        s.encode("utf8"),
        [],
        replacements=list(seen),
    )
    write(OUT / "trial.json", rows)
    write(OUT / "origins.json", dict(source=meta["inputs"], updated=seen))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        m.room.serve(STAGE, read(META), ENTRY)
    elif "--verify" in sys.argv:
        m.room.verify(STAGE, True, read(META), URL, ENTRY)
    else:
        build()
