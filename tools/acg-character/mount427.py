"""Check moving panel UVs, actual draw ownership and both palettes after remounts."""

import json
import stage427
from measure328 import run, read

PROBE = """
 const samples=[];
 let now=1000;
 for(const [key,value] of [['pack','original'],['pack','off'],['pack','original'],
  ['middle','off'],['middle','alternate'],['middle','original']]){
  asset.outfit.set(key,value);applyVisibility();
  for(let frame=0;frame<2;frame++){
   fixed.pump(now);
   while(fixed.due())fixed.pump(now);
   fixed.render();
   const v=views[0],owners=[];
   v.clone.traverseVisible(m=>{
    if(m.name==='Sleeve binding')throw Error('Independent strip');
    if(!m.isMesh||m.geometry.attributes.position.count!==4674)return;
    const g=m.geometry,im=m.material.map.image;
    const ctx=im.getContext('2d');
    if(!g.attributes.position.array.every(Number.isFinite)||g.attributes.uv.count!==4674||g.index.count!==9120*3)throw Error('Panel topology '+g.index.count);
    const read=x=>[...ctx.getImageData(x,im.height/2,1,1).data];
    owners.push({name:m.name,edge:read(im.width-1),inside:read(im.width*.45)});
   });
   if(owners.length!==(asset.outfit.get('middle')==='off'?0:4))throw Error('Unexpected sleeve count '+owners.length);
   samples.push({key,value,owners,calls:renderer.info.render.calls});
   now+=1000/30;
  }
 }
 return {summary:samples.map(x=>x.calls),samples};
})()"""


def capture():
    def edit(code, probe, out):
        src = probe[: probe.index(" const plan=")] + PROBE
        return code.replace(json.dumps(probe), json.dumps(src))

    folder = run(True, True, stage427.ROOM, False, edit)
    print(folder)
    data = read(folder, "result")["samples"]
    assert read(folder, "served")["studio.js"] == stage427.release.digest(
        stage427.ROOM / "studio.js"
    )
    for i in [0, 1, 2, 3, 4, 5, 10, 11]:
        assert data[i]["owners"] == data[0]["owners"]
    for a, b in zip(data[0]["owners"], data[8]["owners"], strict=True):
        assert (
            a["edge"] != a["inside"]
            and b["edge"] != b["inside"]
            and a["edge"] != b["edge"]
        )
    print(data[0]["owners"][0], data[8]["owners"][0])


if __name__ == "__main__":
    capture()
