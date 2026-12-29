"""Build the Amemori social room from the pinned 810F and Drive Studio HTML."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

os.environ["ROOM810"] = "810f"
import motion810_stage as base
from motion810_stage import read, write, once, digest, control

HERE = Path(__file__).resolve().parent
STAGE = base.STAGE.with_name("motion811")
OUT = base.HOME.with_name("motion811")
META = STAGE / "811.json"
PORT = 19641
URL = f"http://127.0.0.1:{PORT}"
ENTRY = base.ENTRY.split("&gait=")[0] + "&gait=idle&social=1"
ROLE = "chr_protagonist_amemori_sumiha"
SOURCE = Path("G:/我的雲端硬碟/project/cosmos_chimera_forge/characters_live2d") / ROLE / (ROLE + "_live2d_studio_v16_8.html")
PIN = "f6dca29963e3eb8fb8814e17b2c77033da174bab24ae889b1666d49791048e19"


def catalog():
    # The adjacent JSON and embedded inputSchema predate the HTML hand list.
    if digest(SOURCE) != PIN:
        raise ValueError("Reconcile changed Studio source before importing it")
    html = SOURCE.read_text("utf8")
    rig = json.JSONDecoder().raw_decode(html.split("const RIG = ")[1])[0]
    assert rig["characterId"] == ROLE and rig["version"] == "v16.8"

    def block(name):
        return html.split("const " + name + " = ", 1)[1].split(";", 1)[0]

    def labels(name):
        return dict(re.findall(r'(\w+):\s*\{ zh: "([^"]+)"', block(name)))

    def icons(name):
        section = html.split("function get" + name + "IconSvg(id)", 1)[1].split("};")[0]
        return dict(re.findall(r"(\w+):\s*'([^']+)'", section))

    faces, poses = labels("FACE_EXPRESSION_LABELS"), labels("BODY_POSE_LABELS")
    states = {r["id"]: dict(label=r["nameZh"], face=faces[r["id"]], pose=poses[r["id"]],
                            expr={k.removeprefix("Param"): v for k, v in r["expr"].items()})
              for r in rig["emotionStates"]}
    actions = {r["id"]: dict(label=r["nameZh"], seconds=r["dur"], description=r["desc"])
               for r in rig["composableMotions"]}
    hands = dict(re.findall(r'id: "(\w+)",\s*label: "([^"]+)"', block("HAND_LAYER_PRESETS")))
    gestures = {k: json.loads(v)["label"].split(" (")[0]
                for k, v in re.findall(r'(\w+): (\{.*?\})', block("HAND_REGISTRY"))
                if json.loads(v)["selectable"]}
    pairs = [list(pair) for pair in re.findall(r'data-hr="(\w+)" data-hl="(\w+)">([^<]+)', html)]
    mouths = dict(re.findall(r'id: "(\w+)",\s*code: "([^"]+)"', html.split("const LIPSYNC_VISEMES = [")[1].split("];")[0]))
    breaths = {k: [label, float(period), float(amp)] for k, label, period, amp in
               re.findall(r'id: "(\w+)",\s*label: "([^"]+)", period: ([\d.]+),\s*amp: ([\d.]+)', block("BREATH_MODES"))}
    assert list(map(len, (states, actions, hands, pairs, mouths, breaths))) == [20, 16, 20, 5, 10, 3]
    art = {k: icons(k) for k in ["Face", "Action", "Hand", "Body"]}
    assert set(states) == set(art["Face"]) and set(actions) == set(art["Action"])
    assert set(poses) == set(art["Body"]) and all(r in hands and l in hands for r, l, _ in pairs)
    return dict(source=PIN, version=rig["version"], states=states, actions=actions, hands=hands,
                gestures=gestures, pairs=pairs, mouths=mouths, breaths=breaths, art=art, poses=poses)


def prepare():
    base.verify()
    pins = read(base.META)
    assert pins["inputs"]["studio.js"].startswith("2f01f5cd")
    assert pins["inputs"]["amemori_sumiha.glb"].startswith("1539d3a3")
    snapshot = catalog()
    OUT.mkdir(exist_ok=True)
    STAGE.mkdir()
    for key in pins["inputs"] | pins["generated"]:
        (STAGE / key).hardlink_to(base.STAGE / key)
    base.m.room.verify(STAGE, False, pins, base.URL, base.ENTRY)
    write(STAGE / "stage.json", dict(port=PORT))
    write(OUT / "baseline.json", pins)
    print("Matched unmodified 810F")
    write(OUT / "catalog.json", snapshot)


def build():
    pins = read(base.META)
    assert pins == read(OUT / "baseline.json")
    base.m.room.verify(base.STAGE, False, pins, base.URL, base.ENTRY)
    data = read(OUT / "catalog.json")
    assert data == catalog()
    if META.exists():
        raise FileExistsError("Use a new sibling for a further revision")
    player = (base.STAGE / "studio.js").read_text("utf8")
    if player.count("810F · 雨森 武器攻防") != 2:
        raise ValueError("Unexpected version labels in control")
    player = player.replace("810F · 雨森 武器攻防", "811 · 雨森 表情與社交")
    player = once(player, "else if(!sampleStride427(v,t))v.mixer.setTime(clipTime(v,t));",
                  "else if(!sampleStride427(v,t))v.mixer.setTime(window.social811.lockIdle(v)?0:clipTime(v,t));")
    player = once(player, "  const runWeight=v.gait427", """  if(role==='amemori_sumiha')window.social811.sample(v,t,save);
  const runWeight=v.gait427""")
    player = once(player, "      if (!view) return draw(scene,...args);", """      if (!view) return draw(scene,...args);
      window.social811.draw(view,clock);""")
    player = once(player, "free806(v);dispose28(v);", "window.social811.dispose(v);free806(v);dispose28(v);")
    player += "\n;window.social811=(()=>{\nconst library=" + json.dumps(data, ensure_ascii=False) + ";\n"
    for name in ["face", "pose", "social"]:
        player += (HERE / f"motion811_{name}.js").read_text("utf8") + "\n"
    player += "})();\n"
    room = (base.STAGE / "room.js").read_text("utf8")
    room = once(room, " const start=window.openRoom;", """ document.addEventListener('DOMContentLoaded',()=>window.social811.mount({outfitPanel,motionPanel,activate,stopSequence,setPaused,aim}));
 const start=window.openRoom;""")
    room = once(room, "  if(!selectingStep)stopSequence();", "  window.social811?.leave();\n  if(!selectingStep)stopSequence();")
    runner = once((base.STAGE / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/")
    for key, value in [("studio.js", player), ("room.js", room), ("verify.cjs", runner)]:
        # Never write through a hard link into the control.
        tmp = STAGE / ("new-" + key)
        tmp.write_bytes(value.encode())
        subprocess.run(["node", "--check", tmp], check=True)
        tmp.replace(STAGE / key)
        pins["generated" if key == "room.js" else "inputs"][key] = digest(STAGE / key)
    write(META, pins)
    base.m.room.verify(STAGE, False, pins, URL, ENTRY)
    print(URL, pins["inputs"]["studio.js"])


if __name__ == "__main__":
    if "--prepare" in sys.argv:
        prepare()
        sys.exit()
    with patch.multiple(control.base, STAGE=STAGE, URL=URL, META=META, ENTRY=ENTRY):
        if "--serve" in sys.argv:
            base.m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
        elif "--verify" in sys.argv:
            control.base.verify()
            base.m.room.verify(base.STAGE, False, read(base.META), base.URL, base.ENTRY)
            assert catalog() == read(OUT / "catalog.json")
            print("Verified Amemori 811, the 810F control and Studio v16.8", URL)
        else:
            build()
