"""Smoke-test a deep link, automatic equipment and the existing manual selector."""

import json
from measure328 import run, read
from stage417 import ROOM


def edit(code, probe, out):
    script = """(async()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;fixed.stop();window.freeze=false;
 const v=views[0],select=$('studioProp'),samples=[];
 let now=1000;
 for(const mode of ['auto','off','CaptureCard','auto']){
  select.value=mode;
  select.dispatchEvent(new Event('change',{bubbles:true}));
  for(let i=0;i<4;i++){
   fixed.pump(now);while(fixed.due())fixed.pump(now);
   if(i===1)await new Promise(r=>setTimeout(r,350));
   fixed.render();now+=1000/30;
  }
  samples.push([mode,v.clip.name,v.studioProp?.name||'',v.gear417?.items.map(i=>i.name).join('+')||'',renderer.info.render.calls]);
 }
 return {summary:samples};
})()"""
    assert code.count(json.dumps(probe)) == 1
    return code.replace(json.dumps(probe), json.dumps(script)).replace(
        "climb_move", "atk_sword_shield_guard_front"
    )


if __name__ == "__main__":
    folder = run(True, True, ROOM, False, edit)
    samples = read(folder, "result")["summary"]
    assert all(row[1] == "chr_atk_sword_shield_guard_front" for row in samples)
    assert [row[2:4] for row in samples] == [
        ["", "Sword+Shield"],
        ["", ""],
        ["CaptureCard", ""],
        ["", "Sword+Shield"],
    ]
    assert samples[0][-1] == samples[-1][-1] > samples[1][-1]
    print(folder)
