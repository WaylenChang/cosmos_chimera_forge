"""Build the fixed-clock handoff in a separate copy of the verified 804 player."""
import argparse
import json
import shutil
import socket
import subprocess
from pathlib import Path
from urllib.request import urlopen
import amemori_room as room
from verify_fit63 import BASE, digest, require

CONTROL = BASE / "motion804"
DEST = BASE / "motion805"
PORT = 19617
URL = f"http://127.0.0.1:{PORT}"
ENTRY = ("/character-skill-demo.html?character=chr_protagonist_amemori_sumiha"
         "&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_walk")
META = DEST / "805.json"
HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def equipment(code):
    def catalog(key):
        offset = code.index(key) + len(key)
        return json.JSONDecoder().raw_decode(code, offset)[0]

    types = catalog("const types803=")
    clips = {name: row["stem"] for name, row in catalog("const combat794=").items()}
    # Earlier clips retain their authored mounts even when the legacy IDs
    # predate the weapon picker (the sword guard includes its shield).
    for stem in types:
        clips.setdefault("chr_atk_" + stem, stem)
        for action in ("idle", "block"):
            clips.setdefault(f"chr_wpn_{stem}_{action}", stem)
    for stem, aliases in {
        "sword_shield_guard": "block crouch_block block_hit guard_break perfect_block shield_break wpn_sword_1h_idle wpn_sword_1h_block",
        "axe_2h": "wpn_axe_hammer_2h_block",
        "staff_2h": "atk_staff_2h_arc atk_staff_2h_line atk_staff_2h_cone",
        "scythe": "atk_scythe_reap", "banner_2h": "sup_war_banner_plant",
        "bow_line": "wpn_bow_idle bow_notch bow_2h_draw bow_aim_idle bow_2h_release",
        "boomerang_throw": "atk_boomerang_catch", "blowgun_shot": "wpn_blowgun_idle",
        "cannon_2h_line": "wpn_cannon_2h_idle",
    }.items():
        clips.update({"chr_" + k: stem for k in aliases.split()})
    profiles = {}
    for stem, row in types.items():
        if stem == "unarmed":
            continue
        key, title = stem, row["label"]
        if stem.startswith("bow_"):
            key, title = "bow", "弓"
            grip = "assist", "back", 28
        elif stem.startswith("ranged_") and stem.endswith(("_l", "_r")):
            key = "dual_" + stem[:-2]
            title = title.replace("左", "").replace("右", "")
            grip = "belt", "belt", 25
        elif row["family"] == "heavy":
            grip = "back", "assist", 30
        elif stem in ("dual", "sickle_chain_throw"):
            grip = "belt", "belt", 25
        elif stem in ("sword_shield_guard", "axe_1h"):
            grip = "belt", "shield", 25
        elif stem in ("sword_1h", "dagger_wand_1h", "dagger_wand_1h_ranged", "revolver_1h_line",
                      "sling_whirl", "boomerang_throw"):
            grip = "belt", "assist", 21
        else:
            grip = "sling", "assist", 26
        profiles[stem] = dict(id=key, title=title, right=grip[0], left=grip[1], frames=grip[2])
    clips["chr_reload_2h"] = "reload_2h"
    profiles["reload_2h"] = dict(id="reload_2h", title="發射器", right="sling", left="assist", frames=26)
    return {"profiles": profiles, "clips": {name: stem for name, stem in clips.items() if stem != "unarmed"}}


def player(code):
    from motion805_gestures import frames

    def patch(old, new):
        nonlocal code
        require(code.count(old) == 1, old)
        code = code.replace(old, new)

    engine = (HERE / "motion805_exchange.js").read_text("utf8")
    for key, value in [("GESTURES805", frames(CONTROL / "amemori_sumiha.glb")), ("EQUIPMENT805", equipment(code))]:
        engine = engine.replace(key, json.dumps(value, ensure_ascii=False, separators=(",", ":")))
    anchor = "function sequenceSample804(v,t){"
    patch(anchor, engine + "\n" + anchor)
    patch("if(v.sequenceStart!==undefined)sequenceSample804(v,t);",
          "if(v.exchange805)sampleTransfer805(v,t);\n  else if(v.sequenceStart!==undefined)sequenceSample804(v,t);")
    patch("beginStep804(current,key,t);", """if(typeof key==='object')transfer805(current,key,t);
   else{
    if(current.exchange805)finish805(current,true);
    beginStep804(current,key,t);
   }""")
    patch("window.playback96.sequenceSelected(prev,next,key);",
          "window.playback96.sequenceSelected(v.beforeStow805||prev,next,key);delete v.beforeStow805;")
    patch(" v.sequenceProp=sequenceProp804;\n v.sequenceStart=t;",
          " v.sequenceProp=prev.name.startsWith('transfer_sheathe/')?enterBare805:sequenceProp804;\n v.sequenceStart=t;")
    patch("canSequence:supported,", """canSequence:supported,route805,equipment805,
  cancel805(v){
   if(!v?.exchange805)return;
   const held=v.exchange805.owner.time;
   finish805(v);
   v.sequenceStart=clock-held;
  },""")
    patch("雨森 804 武器動作", "雨森 805 武器動作")
    patch("?'804 · 雨森 武器與連播'", "?'805 · 雨森 跨武器連播'")
    patch("?'試衣 804 · 雨森 武器與連播'", "?'試衣 805 · 雨森 跨武器連播'")
    return code


def build():
    pins = read(CONTROL / "804.json")
    require(pins["inputs"]["studio.js"].startswith("86456087") and
            pins["inputs"]["amemori_sumiha.glb"].startswith("b1a55f5f"), "804 control changed")
    room.verify(CONTROL, False, pins, "", "")
    with socket.socket() as check:
        require(check.connect_ex(("127.0.0.1", PORT)) != 0, "805 already running")
    DEST.mkdir(exist_ok=True)
    prior = read(META) if META.exists() else pins
    for name, expected in prior["inputs"].items():
        path = DEST / name
        if not path.exists():
            shutil.copyfile(CONTROL / name, path)
        require(digest(path) == expected, f"Unexpected changes in {name}")
    code = player((CONTROL / "studio.js").read_text("utf8"))
    runner = (CONTROL / "verify.cjs").read_text("utf8").replace("127.0.0.1:19616", f"127.0.0.1:{PORT}")
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    (DEST / "studio.js").write_bytes(code.encode())
    (DEST / "verify.cjs").write_bytes(runner.encode())
    (DEST / "stage.json").write_text(json.dumps({"port": PORT}))
    for name in ["studio.js", "verify.cjs"]:
        pins["inputs"][name] = digest(DEST / name)
    META.write_text(json.dumps(pins, indent=2))
    room.verify(DEST, False, pins, URL, ENTRY)
    print("805", pins["inputs"]["studio.js"])


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--serve", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.serve or args.verify:
        pins = read(META)
        room.verify(DEST, args.verify, pins, URL, ENTRY)
        if args.serve:
            room.serve(DEST, pins, ENTRY)
        else:
            for name in ["room.js", "room.css"]:
                data = (HERE.parent / "character-room" / name).read_text("utf8")
                for token in ["motion39", "第 39 輪", "references(k)},39)"]:
                    data = data.replace(token, token.replace("39", '"40b"' if token.startswith("references") else "40b"))
                with urlopen(URL + "/" + name, timeout=10) as response:
                    require(response.read().decode().replace("\r\n", "\n") == data, name)
            print("Verified 805 room, player and models")
    else:
        build()


if __name__ == "__main__":
    main()
