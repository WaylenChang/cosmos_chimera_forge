"""Repair reversed lining faces inside the remaining yarn length budget."""
from cloth294 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth295'


def material(code):
    code=change(code,' function orient291(s){',''' function orient291(s,repair=false){
  const w=s.width,residual=new Float64Array(w),weft=new Float64Array(s.lining.length/w);
  if(repair)for(let i=w;i<s.lining.length;i++)
   residual[i%w]+=s.lining[i].distanceTo(s.lining[i-w])-s.innerCut[i].distanceTo(s.innerCut[i-w]);
  if(repair)for(let i=1;i<s.lining.length;i++)if(i%w)
   weft[Math.floor(i/w)]+=s.lining[i].distanceTo(s.lining[i-1])-s.innerCut[i].distanceTo(s.innerCut[i-1]);
  const peak=a=>Math.max(...a.map(Math.abs));
  const warpBound=peak(residual),weftBound=peak(weft);''')
    code=change(code,'     if(z<.65)target.addScaledVector(axis,.65-z);','''     if(repair){
      if(z<0)target.addScaledVector(axis,.1-z);
     }else if(z<.65)target.addScaledVector(axis,.65-z);''')
    code=change(code,'   for(const step of [.15,.35,.65,1]){','''   // Bound both yarn directions by their panel's peak distortion.
   const up=i<w?i:i-w,down=i+w<x.length?i+w:i;
   const left=i%w?i-1:i,right=i%w<w-1?i+1:i;
   const span=(a,b)=>y[i].distanceTo(y[a])+y[i].distanceTo(y[b]);
   const prior=repair?span(up,down):0;
   const widthError=repair?span(left,right)-q[i].distanceTo(q[left])-q[i].distanceTo(q[right]):0;
   let delta=0,crossDelta=0;
   for(const step of [.15,.35,.65,1]){''')
    code=change(code,'    if(y[i].dot(s.guide[i])<limit)continue;', '    if(repair?y[i].dot(ray)<.5:y[i].dot(s.guide[i])<limit)continue;')
    code=change(code,'    if(next<cost){cost=next;best.copy(y[i])}', '''    if(next>=cost)continue;
    if(repair){
     const diff=span(up,down)-prior;
     if(Math.abs(residual[i%w]+diff)>warpBound)continue;
     const across=span(left,right)-q[i].distanceTo(q[left])-q[i].distanceTo(q[right])-widthError;
     if(Math.abs(weft[Math.floor(i/w)]+across)>weftBound)continue;
     crossDelta=across;
     delta=diff;
    }
    cost=next;best.copy(y[i]);''')
    code=change(code,'   y[i].copy(best);\n  }\n }','   y[i].copy(best);\n   if(repair){residual[i%w]+=delta;weft[Math.floor(i/w)]+=crossDelta;}\n  }\n }')
    return change(code,'   inner292(surface,6);','   inner292(surface,6);\n   orient291(surface,true);')


def stage():
    assert digest(base/'studio.js')=='261e703366afa68b540da708c6b3f3d8155f279376b15e3e973e8612ffc83473'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19094,19095)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
