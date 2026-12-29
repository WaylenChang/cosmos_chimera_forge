"""Compare mounted travel and original glove coverage at a fixed matched pose."""

import json
import motion522_stage as room
from motion429_preview import capture
from motion429_rig import require

OUT = room.OUT.with_name("motion526")
KEY = room.hammer.HAMMER
CODE = """
 const checks526=[];
 function test526(){
   const slot=$('wardrobeSlot'),style=$('wardrobeStyle');
   const originalSlot=slot.value;
   function choose(el,value){
      el.value=value;
      if(el.value!==value)throw Error(el.id+' '+value);
      el.dispatchEvent(new Event('change',{bubbles:true}));
   }
   const start=asset.outfit.get('hands');
   try{
    choose(slot,'hands');
    for(const [step,choice] of ['original','alternate','off','original','alternate','original'].entries()){
       choose(style,choice);
       fixed.render();
       let active=0;
       v.clone.traverseVisible(m=>{if(m.isMesh&&m.geometry.leatherSource517)active++});
       const h=v.kit510.hammer;
       const m=v.clone.matrixWorld.clone().invert().multiply(h.matrixWorld);
       checks526.push({choice,active,cache:v.leather517.size,t:clock,at:m.toArray()});
       draw(step)
    }
   }finally{
      choose(style,start);
      choose(slot,originalSlot)
   }
 }
"""


def detail(js):
    js = room.detail(js, room.hammer, KEY, 8)
    a = js.index(" const picks=")
    b = js.index(" const sheet=", a)
    return (
        (js[:a] + " const picks=new Set([0,1,2,3,4,5]);" + js[b:])
        .replace(" for(let j=0;j<n;j++){", CODE + " for(let j=0;j<n;j++){")
        .replace("if(picks.has(j))draw(j);", "if(j===8)test526();")
        .replace("return {clip,frames", "return {clip,frames,checks526")
    )


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
    dest = OUT / "views" / (KEY + ".json")
    if not dest.exists():
        capture(KEY, root=OUT, stage=room.STAGE, manifest=room.META, transform=detail)
    data = json.loads(dest.read_bytes())
    rows = data["checks526"]
    print([(e["choice"], e["active"], e["cache"]) for e in rows])
    require(
        len(rows) == 6
        and all(
            e["active"] == (0 if e["choice"] == "off" else 12)
            and e["cache"] == (12 if i == 0 else 24)
            and e["at"] == rows[0]["at"]
            and abs(e["t"] - 8 / 30) < 1e-6
            for i, e in enumerate(rows)
        ),
        "remount",
    )
    ref = json.loads((room.OUT / room.OUT.name / "views" / dest.name).read_bytes())
    require(data["frames"] == ref["frames"], "recovery")
    (OUT / "summary.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
