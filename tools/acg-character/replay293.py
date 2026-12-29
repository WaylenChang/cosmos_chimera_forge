"""Compare lining corrections independently on captured moving supports."""
from report292 import *
from pathlib import Path
import subprocess
here=Path(__file__).parent

def replay(clip,limit):
    data=read(room,clip)
    baseline=read(control,clip)
    js="""
const fs=require('fs'),THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const [data,base]=JSON.parse(fs.readFileSync(0));
const from=p=>p.map(x=>new V(...x)),out=[];
for(let j=0;j<data.results.length;j++){
 const s=data.results[j],walls={};
 for(const [name,info] of Object.entries(data.cuts)){
  const {width,rest,indices}=info,n=rest.length/2;
  const world=from(s.walls[name].slice(0,n)),pattern=from(rest.slice(0,n)),innerCut=from(rest.slice(n));
  const guideWall=from(base.results[j].walls[name]);
  const gap=pattern.map((p,i)=>p.distanceTo(innerCut[i]));
  const guide=world.map((p,i)=>guideWall[i+n].clone().sub(guideWall[i]).normalize());
  const lining=world.map((p,i)=>p.clone().addScaledVector(guide[i],gap[i]));
  const surface={world,pattern,innerCut,lining,width,guide,gap,t:{geo:{index:{array:indices}}}};
  lining289(world,lining,guide,innerCut,width,gap);
  orient291(surface);
  inner292(surface,6);
  walls[name]=world.concat(lining).map(x=>x.toArray());
 }
 out.push({j:s.j,walls,hits:s.hits});
}
console.log(JSON.stringify(out));
"""
    js+=''.join((here/name).read_text() for name in ['lining289.js','orient291.js','inner292.js'])
    js=js.replace('if(y[i].dot(s.guide[i])<.65)','if(y[i].dot(s.guide[i])<'+str(limit)+')')
    if limit=='release':js=js.replace('<release)', '<(fan.some(f=>f.mask&2)?.30:.65))')
    run=subprocess.run(['node','-e',js],input=json.dumps([data,baseline]).encode(),stdout=subprocess.PIPE,check=True)
    rows=json.loads(run.stdout)
    vals=np.array([measure(data,s) for s in rows])
    print(clip,limit,np.round([*vals[:,:6].max(axis=0),*vals[:,6:8].sum(axis=0)],4))
    return rows

if __name__=='__main__':
    for clip in clips:
        for limit in [.65,.30,0]:replay(clip,limit)
