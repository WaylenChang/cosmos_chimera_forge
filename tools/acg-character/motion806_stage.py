"""Build the fixed-clock handoff in a separate copy of the verified 805 player."""
import argparse
import json
import shutil
import socket
import subprocess
from pathlib import Path
from urllib.request import urlopen
import amemori_room as room
from verify_fit63 import BASE, digest, require

CONTROL = BASE / "motion805"
DEST = BASE / "motion806"
PORT = 19618
URL = f"http://127.0.0.1:{PORT}"
ENTRY = ("/character-skill-demo.html?character=chr_protagonist_amemori_sumiha"
         "&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_walk")
META = DEST / "806.json"
HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def player(code):
    def patch(old, new):
        nonlocal code
        require(code.count(old) == 1, old)
        code = code.replace(old, new)

    # Both the normal room and the loadout use the same geometry factories,
    # grip matrices, hand options, animated props and weapon dispatch.
    start = code.index("   if(meta?.rainProfile==='amemori_sumiha'&&[\"chr_shield_break\"].includes(view.clip?.name)){break457(view)}")
    end = code.index("   if(view===views[0]&&meta?.rainProfile){", start)
    dispatch = code[start:end]
    carry = (HERE / "motion806_carry.js").read_text("utf8")
    patch(dispatch, "   if(!manage806(view,meta,time))placeStudio806(view,meta,time);\n")
    anchor = "function dispose28(view){"
    patch(anchor, carry + "\nfunction placeStudio806(view,meta,time){\n" + dispatch + "\n}\n" + anchor)
    patch("for(const v of views){dispose28(v);", "commit799();for(const v of views){free806(v);dispose28(v);")
    patch("   view.sequenceProp?.(view);", "   view.sequenceProp?.(view);\n   if(view.exchange805)drive806(view);")
    patch("function sample(v,t){\n  commit799();", "function sample(v,t){\n  commit799();\n  v.undo806?.(v);")
    patch("if(typeof key==='object')transfer805(current,key,t);",
          "current.undo806?.(current);\n   if(typeof key==='object')transfer805(current,key,t);")
    patch("  cancel805(v){", "  queued806:null,\n  cancel805(v){\n   v?.undo806?.(v);")
    # Retain the 805 queue, body mixer, finger curves and bare-hand correction.
    # Replace only the old transparency transfer and its cleanup.
    patch(code[code.index(" for(const [material,state] of e.materials)"):code.index(" e.bare?.stop();")], "")
    patch(code[code.index("function transferProps805(v){"):code.index("function sequenceSample804(v,t){")], "")
    patch("v.sequenceStart=t;v.sequenceProp=transferProps805;", "v.sequenceStart=t;v.sequenceProp=null;")
    patch("duration:tool.frames/30,\n  materials:new Map(),world:new Map(),opacity:0",
          "duration:(tool.frames+5)/30,carry:0")
    patch("e.opacity=ease805(.29,.59,u);", "e.carry=u;")
    # Sleep until the three existing mailboxes are ready instead of burning a
    # fourth core on Atomics.load during worker contention. Keep the synchronous
    # barriers on seeks, teardown and deterministic stepping.
    patch("const live415=window.live415={};", """const live415=window.live415={};
const mail806=new Map();
function ready806(){
 const jobs=[];
 for(const [flag,id] of mail806){
  if(Atomics.load(flag,0)!==id)continue;
  const ticket=Atomics.waitAsync(flag,0,id,10000);
  if(ticket.async)jobs.push(ticket.value);
 }
 return jobs.length?Promise.all(jobs):null;
}""")
    patch("  stats.sent++;\n  return ()=>{\n   const start=performance.now();",
          """  stats.sent++;
  if(scheduled799&&view.rack806?.kits.size)mail806.set(flag,id);
  return ()=>{
   mail806.delete(flag);
   const start=performance.now();""")
    signal = "Atomics.store(flag,0,-id);"
    require(code.count(signal) == 2, "mailbox publishers")
    code = code.replace(signal, signal + "Atomics.notify(flag,0);")
    patch(" draw=function(now){\n  const v=views[0];\n  if(!supported(v)){",
          """ let waiting806=null,presentedBetween806=false;
 function paint806(v){
  if(changed||invalid)present(v);
  if(timer===pending380&&!changed){
   timer=-1;wake104.port2.postMessage(++token104);
  }
 }
 draw=function(now){
  const v=views[0];
  if(!supported(v)){""")
    patch("""  updatePlayback?.();
  if(changed||invalid)present(v);
  if(timer===pending380&&!changed){
   timer=-1;wake104.port2.postMessage(++token104);
  }""", """  updatePlayback?.();
  const delivered=presentedBetween806;
  presentedBetween806=false;
  if(changed&&pending799&&mail806.size&&Atomics.waitAsync){
   const frameWork=pending799;
   if(frameWork===waiting806)return;
   const ready=ready806();
   if(ready){
    waiting806=frameWork;
    ready.then(()=>{
     if(waiting806===frameWork)waiting806=null;
     if(pending799!==frameWork||v!==current||v!==views[0]||document.hidden)return;
     paint806(v);presentedBetween806=true;
    });
    return;
   }
  }
  if(!delivered)paint806(v);""")
    patch("   stats.paints++;\n  }finally{", """   stats.paints++;
   // The next simulation may start before the browser's next animation
   // callback. Associate each render with its own completed solver tick.
   window.playback96.presented806={time:clock,steps:stats.steps,body:window.body103?.stats.body,
    debt:sim.debt,phase:v.exchange805?.kind||'play',clip:v.clip.name,stamp:performance.now()};
  }finally{""")
    patch("雨森 805 武器動作", "雨森 806 武器動作")
    patch("?'805 · 雨森 跨武器連播'", "?'806 · 雨森 武器掛載'")
    patch("?'試衣 805 · 雨森 跨武器連播'", "?'試衣 806 · 雨森 武器掛載'")
    return code


def build():
    pins = read(CONTROL / "805.json")
    require(pins["inputs"]["studio.js"].startswith("675b32aa") and
            pins["inputs"]["amemori_sumiha.glb"].startswith("b1a55f5f"), "805 control changed")
    room.verify(CONTROL, False, pins, "", "")
    with socket.socket() as check:
        require(check.connect_ex(("127.0.0.1", PORT)) != 0, "806 already running")
    DEST.mkdir(exist_ok=True)
    prior = read(META) if META.exists() else pins
    for name, expected in prior["inputs"].items():
        path = DEST / name
        if not path.exists():
            shutil.copyfile(CONTROL / name, path)
        require(digest(path) == expected, f"Unexpected changes in {name}")
    code = player((CONTROL / "studio.js").read_text("utf8"))
    runner = (CONTROL / "verify.cjs").read_text("utf8").replace("127.0.0.1:19617", f"127.0.0.1:{PORT}")
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    (DEST / "studio.js").write_bytes(code.encode())
    (DEST / "verify.cjs").write_bytes(runner.encode())
    (DEST / "stage.json").write_text(json.dumps({"port": PORT}))
    for name in ["studio.js", "verify.cjs"]:
        pins["inputs"][name] = digest(DEST / name)
    META.write_text(json.dumps(pins, indent=2))
    room.verify(DEST, False, pins, URL, ENTRY)
    print("806", pins["inputs"]["studio.js"])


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
            print("Verified 806 room, player and models")
    else:
        build()


if __name__ == "__main__":
    main()
