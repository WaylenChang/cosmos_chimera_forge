"""Replay the exact waist projection on the measured outer and inner walls."""
from join290 import room,read,inspect_data,np
from report289 import metrics,json
from pathlib import Path
import subprocess
here=Path(__file__).parent

def test(folder=room,steps=(32,80,160),gain=1,block=False,inner=0):
    data=read(folder,'chr_run')
    js="""
const fs=require('fs'),THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const data=JSON.parse(fs.readFileSync(0)),res=[];
const vec=a=>a.map(p=>new V(...p));
for(const passes of STEPS)for(const sample of data.results){
 const pieces=Object.entries(data.cuts).map(([name,item])=>{
  const {width,rest,indices,part}=item,n=rest.length/2;
  const pattern=vec(rest.slice(0,n)),innerCut=vec(rest.slice(n)),world=vec(sample.walls[name].slice(0,n)),lining=vec(sample.walls[name].slice(n));
  const guide=lining.map((p,i)=>p.clone().sub(world[i]).normalize()),gap=pattern.map((v,i)=>v.distanceTo(innerCut[i]));
  const length=pattern.map((p,i)=>i<width?0:p.distanceTo(pattern[i-width]));
  return {name,width,n,pattern,innerCut,world,lining,guide,gap,length,part,t:{geo:{index:{array:indices}}}};
 });
 ring290(pieces);cloth290(pieces,passes);
 const walls={};
 for(const s of pieces){
  const {world,lining,guide,innerCut,width,gap}=s;
  lining.forEach((p,i)=>p.copy(world[i]).addScaledVector(guide[i],gap[i]));
  lining289(world,lining,guide,innerCut,width,gap);orient291(s);
  walls[s.name]=world.concat(lining).map(p=>p.toArray());
 }
 res.push({passes,j:sample.j,walls});
}
console.log(JSON.stringify(res));
""".replace('STEPS',json.dumps(steps))
    js+=''.join((here/f).read_text() for f in ['waist290.js','lining289.js','orient291.js'])
    js=js.replace('step.copy(force).multiplyScalar(',f'step.copy(force).multiplyScalar({gain}*(').replace('?.72:.48);','?.72:.48));')
    if block:js=js.replace('ring290(pieces);cloth290(pieces,passes);','ring290(pieces);cloth290(pieces,passes);').replace('  for(let r=1;r<Math.max(...panels', '  precondition291(panels,passes);passes=8;for(let r=1;r<Math.max(...panels')+(here/'strip291.js').read_text()
    if inner:js=js.replace('orient291(s);',f'orient291(s);inner292(s,{inner});')+(here/'inner292.js').read_text()
    run=subprocess.run(['node','-e',js],input=json.dumps(data).encode(),stdout=subprocess.PIPE,check=True)
    for passes in steps:
        rows=[s for s in json.loads(run.stdout) if s['passes']==passes]
        measures=[]
        for s in rows:
            for name,info in data['cuts'].items():
                shape=(2,-1,info['width'],3)
                p=np.array(s['walls'][name]).reshape(shape)
                q=np.array(info['rest']).reshape(shape)
                measure=metrics(q,p)
                assert measure[0]<.001 and measure[4]<.001
                measures.append(measure)
        print(passes,np.max(np.abs(measures),axis=0).round(3))
        inspect_data({'results':rows,'cuts':data['cuts']},str(passes))

if __name__=='__main__':test()
