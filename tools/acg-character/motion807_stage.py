"""Build an isolated 806 descendant with independent movement and reaction tracks."""

import os

os.environ["AGC_ROOM"] = "807"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import copy
import json
import sys
import socket
import struct
import tempfile
import subprocess
from collections import defaultdict
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

from motion806_stage import (
    ENTRY,
    HERE,
    DEST as CONTROL,
    URL as BEFORE,
    META as PREVIOUS,
)
from motion803_stage import (
    m,
    read,
    write,
    group,
    np,
    compress,
    once,
    dumps,
    mount,
    channel_data,
    edit_track,
    STAGE,
    META,
    PORT,
    URL,
    OUT,
)
from motion805_stage import equipment
from motion807_support import HOME, profile, additions, FINAL
from motion807_perf import optimize
from motion528_pack import prune
from verify_fit63 import require, digest


if FINAL:
    STAGE = STAGE.with_name("motion807b")
    META = STAGE / "807.json"
    OUT = OUT.with_name("room807b")
    PORT = 19621
    URL = f"http://127.0.0.1:{PORT}"


if os.environ.get("AMEMORI807_C") == "1":
    assert FINAL
    STAGE = STAGE.with_name("motion807c")
    META = STAGE / "807.json"
    OUT = OUT.with_name("room807c")
    PORT = 19622
    URL = f"http://127.0.0.1:{PORT}"


class Before:
    STAGE, URL, META = CONTROL, BEFORE, PREVIOUS


def catalog(code, name):
    start = code.index("const " + name + "=") + len(name) + 7
    obj, end = json.JSONDecoder().raw_decode(code, start)
    return start, end, obj


def player(code, rows, menu, types):
    for r in rows:
        k = r["clip"]
        if k not in menu:
            menu[k] = dict(menu[r.get("parent", r["template"])])
        menu[k].update(
            {
                a: r[a]
                for a in (
                    "label",
                    "mode",
                    "variant",
                    "baseClip",
                    "adventure",
                    "stem",
                    "camera",
                )
                if a in r
            }
        )
    expected = [
        (kind, action)
        for kind, modes in (
            ("adv", ("walk", "run")),
            ("def", ("guard", "block", "parry")),
            ("hit", ("front", "side")),
        )
        for action in modes
    ]
    for stem in types:
        for kind, mode in expected:
            k = f"chr_{kind}_{stem}_{mode}"
            assert menu[k]["stem"] == stem and not menu[k].get("baseClip"), k
    assert len(types) == 40
    i, j, _ = catalog(code, "combat794")
    code = code[:i] + dumps(menu) + code[j:]
    i, j, old = catalog(code, "data805")
    kits = equipment(code)
    assert all(kits["clips"][k] == v for k, v in old["clips"].items())
    code = code[:i] + dumps(kits) + code[j:]
    code = once(code, "雨森 806 武器動作", "雨森 807 武器動作")
    assert code.count("806 · 雨森 武器掛載") == 2
    code = code.replace("806 · 雨森 武器掛載", "807 · 雨森 武器攻防")
    write(OUT / "menu.json", dict(types=types, actions=menu))
    if FINAL:
        # The length family includes short wands. Only blades share the sprint.
        code = once(
            code,
            "const pair=[left794.value,right794.value];",
            """const pair=[left794.value,right794.value];
  if(row.mode==='run'&&((row.family==='dual'&&pair.includes('wand'))||
      (row.family==='shield'&&main794.value==='wand')))return base;""",
        )
        code = code.replace("807 · 雨森 武器攻防", "807B · 雨森 武器攻防")
    return optimize(code)


def controls():
    js = (HERE.parent / "character-room/room.js").read_text("utf8")
    return once(
        js,
        " const presets={",
        """ const presets={
  '大劍拖行與衝斬':'adv_sword_2h_walk adv_sword_2h_run atk_sword_2h_dash atk_sword_2h_front',
  '重錘換握':'adv_axe_hammer_2h_walk adv_axe_hammer_2h_run atk_axe_hammer_2h_sweep atk_axe_hammer_2h_front',
  '大斧換握':'adv_axe_2h_walk atk_axe_2h_dash atk_axe_2h_front',
  '長槍衝刺':'adv_spear_2h_run atk_spear_2h_dash def_spear_2h_parry hit_spear_2h_side',
  '雙持連斬':'adv_dual_run atk_dash_r atk_dash_l atk_dual_flurry',
  '單手劍盾連斬':'atk_sword_shield_guard_dash atk_sword_shield_guard_jump atk_sword_shield_guard_roll',
  '短刃衝刺':'adv_dagger_wand_1h_walk adv_dagger_wand_1h_run atk_dagger_wand_1h_dash',
  '徒手攻防':'adv_unarmed_run def_unarmed_guard def_unarmed_block def_unarmed_parry hit_unarmed_front hit_unarmed_side',
  '劍盾攻防':'adv_sword_shield_guard_walk def_sword_shield_guard_parry hit_sword_shield_guard_side def_sword_shield_guard_block',
  '雙持攻防':'adv_dual_walk def_dual_parry hit_dual_side def_dual_block',""",
    )


def build(check=False):
    pins = read(PREVIOUS)
    assert pins["inputs"][m.MODEL].startswith("b1a55f5f") and pins["inputs"][
        "studio.js"
    ].startswith("a546dfce")
    m.room.verify(CONTROL, True, pins, BEFORE, ENTRY)
    assert PORT == (19621 if FINAL else 19619)
    with socket.socket() as s:
        require(
            s.connect_ex(("127.0.0.1", PORT)) != 0 and not STAGE.exists(),
            "807 already staged",
        )
    OUT.mkdir(exist_ok=True)
    raw, d, a = m.read(CONTROL / m.MODEL)
    js = (CONTROL / "studio.js").read_text("utf8")
    _, _, menu = catalog(js, "combat794")
    _, _, types = catalog(js, "types803")
    clips = {c["name"]: c for c in d["animations"]}
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    rows = []
    for folder in ("heavy", "dual", "shield", "supportB" if FINAL else "support"):
        for r in read(HOME / folder / "trial.json"):
            k = r["clip"]
            ref = menu[k]
            assert r["camera"] == ref["camera"] and r["family"] == ref["family"], k
            assert r["folder"] == folder
            r.update(stem=ref["stem"], template=k)
            if folder == "heavy" and k.startswith("chr_atk_") and k.endswith("_dash"):
                action = "衝刺突刺" if r["held"] == "spear" else "衝刺橫掃"
                r["label"] = (
                    types[r["stem"]]["label"]
                    + "・"
                    + action
                    + ("（相容）" if k == "chr_atk_axe_hammer_2h_dash" else "")
                )
            rows.append(r)
    revised = [r["clip"] for r in rows]
    for r in rows:
        path = HOME / r["folder"] / r["file"]
        require(digest(path) == r["source"], str(path))
    extra = additions(rows, profile(d, a), types)
    added = [r["clip"] for r in extra]
    for r in extra:
        k = r["clip"]
        assert k not in clips
        clips[k] = dict(copy.deepcopy(clips[r["template"]]), name=k)
        d["animations"].append(clips[k])
    rows += extra
    print("Revisions", len(revised), "additions", len(added), flush=True)
    assert len({r["clip"] for r in rows}) == len(rows)
    by_camera = defaultdict(list)
    for r in rows:
        by_camera[r["camera"]].append(r)
    counts = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    for tag, items in by_camera.items():
        if tag:
            i, j, g = group(js, tag)
            tracks = g["tracks"].copy()
        for r in items:
            k = r["clip"]
            path = HOME / r["folder"] / r["file"]
            require(digest(path) == r["source"], str(path))
            q = dict(np.load(path))
            orig = clips[k].get("extras", {})
            channel_data(q, d, binary, clips[k], r)
            ext = clips[k]["extras"]
            if "rollDirection" in orig:
                ext["rollDirection"] = orig["rollDirection"]
            ext.update(
                study="807",
                locomotion=r.get("mode"),
                adventure=r.get("adventure", False),
            )
            if "speed" in r:
                ext["strideSpeedMps"] = r["speed"]
            if tag:
                t = copy.deepcopy(tracks[r["template"]])
                g["tracks"][k] = (
                    mount(t, q, dict(r, events=[]))
                    if r["family"] == "mobile"
                    else edit_track(r, t, q, js)
                )
                g["labels"][k] = r["label"]
        if tag:
            js = js[:i] + dumps(g) + js[j:]
    saved = compress(d, binary, *counts, [clips[r["clip"]] for r in rows])
    js = player(js, rows, menu, types)
    print("Packed", len(clips), len(binary), len(js), saved, flush=True)
    if check:
        return
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        m.assemble(
            Before,
            dest,
            OUT,
            dest / META.name,
            PORT,
            pins,
            m.encode(d, binary),
            js.encode(),
            added,
            replacements=revised,
        )
        glb = dest / m.MODEL
        clean = prune(glb.read_bytes(), OUT / "prune.json", count=len(clips))
        glb.write_bytes(clean)
        ui = dest / "room.js"
        ui.write_bytes(controls().encode())
        subprocess.run(["node", "--check", str(ui)], check=True)
        manifest = read(dest / META.name)
        manifest["inputs"][m.MODEL] = digest(glb)
        manifest["generated"]["room.js"] = digest(ui)
        write(dest / META.name, manifest)
        m.room.verify(dest, False, manifest, URL, ENTRY)
        dest.rename(STAGE)
    write(OUT / "trial.json", rows)
    write(
        OUT / "plan.json",
        dict(revised=revised, added=added, total=len(clips), control=pins["inputs"]),
    )
    print(URL, manifest["inputs"]["studio.js"], manifest["inputs"][m.MODEL])


def serve():
    factory = m.room.room

    @contextmanager
    def private_controls(dest):
        with factory(dest) as server:
            server.room_overrides["/room.js"] = dest / "room.js"
            yield server

    with patch.object(m.room, "room", private_controls):
        m.room.serve(STAGE, read(META), ENTRY)


def verify():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    data = (STAGE / "room.js").read_text("utf8")
    for token in ["motion39", "第 39 輪", "references(k)},39)"]:
        data = data.replace(
            token,
            token.replace("39", '"40b"' if token.startswith("references") else "40b"),
        )
    with urlopen(URL + "/room.js", timeout=10) as response:
        require(response.read().decode().replace("\r\n", "\n") == data, "807 room")
    print("Verified 807 player, controls and models")


if __name__ == "__main__":
    if "--serve" in sys.argv:
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build("--check" in sys.argv)
