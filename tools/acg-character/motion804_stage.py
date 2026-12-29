"""Build the fixed-clock handoff in a separate copy of the verified 803 player."""
import argparse
import json
import shutil
import socket
import subprocess
from pathlib import Path
from urllib.request import urlopen
import amemori_room as room
from verify_fit63 import BASE, digest, require

CONTROL = BASE / "motion803"
DEST = BASE / "motion804"
PORT = 19616
URL = f"http://127.0.0.1:{PORT}"
ENTRY = ("/character-skill-demo.html?character=chr_protagonist_amemori_sumiha"
         "&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_walk")
META = DEST / "804.json"
HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def player(code):
    def patch(old, new):
        nonlocal code
        require(code.count(old) == 1, old)
        code = code.replace(old, new)

    engine = (HERE / "motion804_sequence.js").read_text("utf8")
    patch(" function sample(v,t){\n  commit799();", engine + "\n function sample(v,t){\n  commit799();")
    patch("  if(!sampleStride427(v,t))v.mixer.setTime(clipTime(v,t));",
          """  if(v.sequenceStart!==undefined)sequenceSample804(v,t);
  else if(!sampleStride427(v,t))v.mixer.setTime(clipTime(v,t));""")
    patch("  sample(current,sim.next());", """  const t=sim.next();
  const key=window.playback96.nextSequenceKey?.(current,t);
  if(key){
   commit799();
   beginStep804(current,key,t);
   clip=current.clip;
  }
  sample(current,t);""")
    patch(" window.playback96={stats,stop,pump,", " window.playback96={stats,stop,pump,canSequence:supported,")
    patch("if(v!==current||!supported(v)||!v.drawn", "if(v.sequenceStart!==undefined||v!==current||!supported(v)||!v.drawn")
    patch("(!view.gait427&&state.clip!==view.clip)", "(!view.gait427&&view.sequenceStart===undefined&&state.clip!==view.clip)")
    patch("(view.gait427||state.clip===view.clip)&&dt", "(view.gait427||view.sequenceStart!==undefined||state.clip===view.clip)&&dt")
    patch("poseProp(view,time);contactDigits(view,time)", "poseProp(view,time-(view.sequenceStart??0));contactDigits(view,time-(view.sequenceStart??0))")
    patch("   if(meta?.singleSurface)preserveKnees(view);",
          "   view.sequenceProp?.(view);\n   if(meta?.singleSurface)preserveKnees(view);")
    patch("雨森 803 武器動作", "雨森 804 武器動作")
    patch("?'803 · 雨森 持武移動與防禦'", "?'804 · 雨森 武器與連播'")
    patch("?'試衣 803 · 雨森 持武移動與防禦'", "?'試衣 804 · 雨森 武器與連播'")
    patch("yaw=/dual_cross|flurry/.test(startup)?0:.62;",
          "yaw=startup==='adv_sword_2h_walk'?-.96:/dual_cross|flurry/.test(startup)?0:.62;")
    # Reuse only when geometry, mounts and equipped family agree. Independent
    # secondary parts and legacy draw actions keep their own mount lifecycle.
    patch(" function clearGrip(view){", """ function compatible804(view,key,tracks){
   const last=view.gripClip,a=tracks[last],b=tracks[key];
   if(!a||!combat794[last]||!combat794[key]||combat794[last].stem!==combat794[key].stem)return false;
   return a.held===b.held&&a.profile===b.profile&&!a.flow&&!b.flow&&
    !Object.keys(a.set).length&&!Object.keys(b.set).length&&
    JSON.stringify(a.mount)===JSON.stringify(b.mount)&&JSON.stringify(a.left_mount)===JSON.stringify(b.left_mount);
 }
 function clearGrip(view){""")
    for tag in (499, 510, 516, 542, 546, 548, 560, 572, 587, 605, 609, 612, 613, 618, 619):
        patch(f"if(v.kit{tag}&&v.gripClip!==key)drop{tag}(v);",
              f"""if(v.kit{tag}&&v.gripClip!==key){{
     if(compatible804(v,key,props{tag}.tracks))v.gripClip=key;
     else drop{tag}(v);
   }}""")
    return code


def build():
    pins = read(CONTROL / "803.json")
    require(pins["inputs"]["studio.js"].startswith("c33fbee8") and
            pins["inputs"]["amemori_sumiha.glb"].startswith("b1a55f5f"), "803 control changed")
    room.verify(CONTROL, False, pins, "", "")
    with socket.socket() as check:
        require(check.connect_ex(("127.0.0.1", PORT)) != 0, "804 already running")
    DEST.mkdir(exist_ok=True)
    prior = read(META) if META.exists() else pins
    for name, expected in prior["inputs"].items():
        path = DEST / name
        if not path.exists():
            shutil.copyfile(CONTROL / name, path)
        require(digest(path) == expected, f"Unexpected changes in {name}")
    code = player((CONTROL / "studio.js").read_text("utf8"))
    runner = (CONTROL / "verify.cjs").read_text("utf8").replace("127.0.0.1:19615", f"127.0.0.1:{PORT}")
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    (DEST / "studio.js").write_bytes(code.encode())
    (DEST / "verify.cjs").write_bytes(runner.encode())
    (DEST / "stage.json").write_text(json.dumps({"port": PORT}))
    for name in ["studio.js", "verify.cjs"]:
        pins["inputs"][name] = digest(DEST / name)
    META.write_text(json.dumps(pins, indent=2))
    room.verify(DEST, False, pins, URL, ENTRY)
    print("804", pins["inputs"]["studio.js"])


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
            print("Verified 804 room, player and models")
    else:
        build()


if __name__ == "__main__":
    main()
