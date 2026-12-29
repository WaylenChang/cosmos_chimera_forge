"""Stage Amemori repeat playback without rewriting 827B or shared controls."""

import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ["ROOM827"] = "827b"
import motion827_stage as parent
from motion827_stage import HERE, control, digest, m, read, write

TAG = os.environ.get("ROOM828", "828c")
PORT = {f"828{x}": 19745 + i for i, x in enumerate("abcdef")}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = parent.STAGE.with_name("motion" + TAG)
META = STAGE / "828.json"
ENTRY = parent.ENTRY.split("&gait=")[0] + "&gait=atk_sword_2h_sweep_r"
OUT = parent.HOME.with_name("motion828") / TAG


def once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(before[:120])
    return text.replace(before, after)


def player(js):
    title = "827B · 雨森 弓步橫掃"
    assert js.count(title) == 2
    js = js.replace(title, TAG.upper() + " · 雨森 戰鬥循環")
    js = once(
        js,
        "const routes815=",
        (HERE / "motion828_loop.js").read_text("utf8") + "\nconst routes815=",
    )
    js = once(js, "window.armed803={resolve:", "window.armed803={place828,resolve:")
    js = once(
        js,
        "function placeStudio806(view,meta,time){",
        """function place828(view,time){
 const meta=asset.model.userData;
 if(!manage806(view,meta,time))placeStudio806(view,meta,time);
}
function placeStudio806(view,meta,time){""",
    )
    js = once(
        js,
        "   view.sequenceProp?.(view);",
        """   view.sequenceProp?.(view);
   view.repeat828?.place();""",
    )
    js = once(
        js,
        "  if(v.exchange805)sampleTransfer805(v,t);",
        """  restore828(v);
  if(v.exchange805)sampleTransfer805(v,t);
  else if(!v.sequenceMix&&!v.gait427&&sample828(v,t,action)){}
""".rstrip(),
    )
    js = once(
        js,
        "if(!current.sequenceMix&&(!active",
        "if(!current.sequenceMix&&!current.repeat828&&(!active",
    )
    js = once(
        js,
        "window.playback96={stats,stop,pump,",
        "window.playback96={stats,stop,pump,plan828,",
    )
    return js


def controls(ui):
    ui = once(
        ui,
        " if(fixed?.canSequence)fixed.nextSequenceKey=",
        """ // Only consecutive occurrences of the same resolved take need a return.
 function cycle828(view){
  if(!fixed?.plan828||!fixed.canSequence(view)||view.exchange805)return;
  if(sequenceIndex>=0){
   if(!hasNextStep())return;
   const entry=sequenceEntry((sequenceIndex+1)%queue.length);
   if(asset.actualClips.get(entry?.key)!==view.clip)return;
  }
  return fixed.plan828(view.clip);
 }
 if(fixed?.plan828)fixed.cycle828=cycle828;
 if(fixed?.canSequence)fixed.nextSequenceKey=""",
    )
    ui = once(
        ui,
        "let duration=view.exchange805?.duration??view.clip.duration;",
        "let duration=view.exchange805?.duration??cycle828(view)?.period??view.clip.duration;",
    )
    ui = once(
        ui,
        "const duration=view.exchange805?.duration??(",
        "const duration=view.exchange805?.duration??cycle828(view)?.period??(",
    )
    ui = once(
        ui,
        "const remaining=Math.max(0,t.base+t.duration-.000001-clock);",
        """// With repeat off, hold the authored finish. A return already in
  // progress may settle before stopping.
  const plan=sequenceIndex<0&&cycle828(views[0]);
  const stopAt=plan&&t.position<=plan.ticks/30?plan.ticks/30:t.duration;
  const remaining=Math.max(0,t.base+stopAt-.000001-clock);""",
    )
    ui = once(
        ui,
        "if(window.freeze&&t&&t.duration-t.position<.00001)clock=t.base;",
        """const plan=sequenceIndex<0&&cycle828(views[0]);
  if(window.freeze&&t&&(t.duration-t.position<.00001||
    plan&&loop.getAttribute('aria-pressed')!=='true'&&Math.abs(t.position-plan.ticks/30)<=1/30+.00001))
   clock=t.base;""",
    )
    return ui


def build():
    pins = read(parent.META)
    assert (
        pins["inputs"]["studio.js"]
        == "900cd139a296ab703a55378af6f047e6051cf8ed5f125f89a2c1c476378d8d42"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "c5fbd07cfceb666a78dc1d03b74bc3894360f1cd2319ead8ef71692c7a7b68bc"
    )
    assert (
        pins["generated"]["room.js"]
        == "e808ee9de411658163c6b8bbb75b17d6f41afc0e23264924adf8fbca47994bda"
    )
    with socket.socket() as s:
        assert not STAGE.exists() and s.connect_ex(("127.0.0.1", PORT)) != 0
    m.room.verify(parent.STAGE, False, pins, parent.URL, parent.ENTRY)
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", pins)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for name in pins["inputs"] | pins["generated"]:
            src = parent.STAGE / name
            target = dest / name
            if name in ("studio.js", "room.js", "verify.cjs"):
                text = src.read_text("utf8")
                if name == "studio.js":
                    text = player(text)
                elif name == "room.js":
                    text = controls(text)
                else:
                    text = once(text, parent.URL + "/", URL + "/")
                target.write_bytes(text.encode())
                subprocess.run(["node", "--check", target], check=True)
                pins["generated" if name == "room.js" else "inputs"][name] = digest(
                    target
                )
            else:
                target.hardlink_to(src)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL + ENTRY, pins["inputs"]["studio.js"], flush=True)


if __name__ == "__main__":
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        if "--serve" in sys.argv:
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
        elif "--verify" in sys.argv:
            control.base.verify()
            assert read(OUT / "baseline.json") == read(parent.META)
            m.room.verify(
                parent.STAGE, False, read(parent.META), parent.URL, parent.ENTRY
            )
            print("Verified", TAG, URL)
        else:
            build()
