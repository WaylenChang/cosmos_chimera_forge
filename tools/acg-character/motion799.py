"""Single owner for a deferred current frame. Reuse 798 trajectories and collision kernels."""

from motion797_stage import (
    m,
    ENTRY,
    FITTING,
    STAGE,
    META,
    OUT,
    REV,
    PORT,
    read,
    once,
    write,
)


class Before:
    STAGE = FITTING / "motion798"
    META = STAGE / "798.json"
    URL = "http://127.0.0.1:19610"


def pipeline(js):
    # A pending frame cannot be overwritten, displaced by user input, or painted early.
    js = once(
        js,
        "const live415=window.live415={};",
        """const live415=window.live415={};
let scheduled799=false, pending799=null;
function commit799(){
 const f=pending799;
 if(!f)return;
 pending799=null;
 f();
}
for(const k of ['pointerdown','keydown','beforeinput','click','input','change','visibilitychange','resize','pagehide'])
 window.addEventListener(k,commit799,true);
""",
    )
    js = once(
        js,
        "  for(const join of sleeves)join();\n  view.join103?.();\n  window.phase105('sleeves415');\n  lower();\n  window.phase105('skirt415');",
        """  const finish=()=>{
   for(const join of sleeves)join();
   view.join103?.();
   window.phase105('sleeves415');
   lower();
   window.phase105('skirt415');
  };
  if(!scheduled799||!view.defer96)finish();
  else{
   if(pending799)throw Error('Unconsumed garment step');
   pending799=finish;
  }""",
    )
    js = once(
        js, "function release26(view){", "function release26(view){\n commit799();"
    )
    js = once(
        js,
        "function sample(v,t){\n  window.phase105();",
        "function sample(v,t){\n  commit799();\n  window.phase105();",
    )
    js = once(
        js,
        "function present(v){\n  const {width,height,left,bottom}",
        "function present(v){\n  commit799();\n  const {width,height,left,bottom}",
    )
    js = once(
        js,
        "  pump(now);\n  if(document.hidden",
        "  scheduled799=true;\n  try{pump(now)}finally{scheduled799=false}\n  if(document.hidden",
    )
    js = once(
        js,
        "function stop(){\n  token104++;",
        "function stop(){\n  commit799();\n  token104++;",
    )
    return js


def build():
    assert REV >= 799
    OUT.mkdir(exist_ok=True)
    meta = read(Before.META)
    assert meta["inputs"]["studio.js"].startswith("138161d9")
    assert meta["inputs"][m.MODEL].startswith("a245e8cf")
    base = Before.STAGE
    m.room.verify(base, True, meta, Before.URL, ENTRY)
    js = pipeline((base / "studio.js").read_text("utf8"))
    js = js.replace("798 · 雨森", f"{REV} · 雨森").replace(
        "雨森 798 武器動作", f"雨森 {REV} 武器動作"
    )
    m.assemble(
        Before,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        (base / m.MODEL).read_bytes(),
        js.encode(),
        [],
    )
    for f in ("trial.json", "plan.json"):
        write(OUT / f, read(OUT.parent / "room798" / f))


if __name__ == "__main__":
    build()
