"""Preserve rotated attachment rings and accept only lower-error strain projections."""
from cloth230 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
import shutil,sys

room=ROOT/'rain82cloth231'


def material(code):
    code=change(code,'i,rest:new V(),x:new V(),fixed:group.top','i,rest:new V(),x:new V(),best:new V(),fixed:group.top')
    code=change(code,'''   if(q.fixed)q.x.copy(q.rest);
   else q.x.fromBufferAttribute(p,i).applyMatrix4(frame.forward);''','''   // The attachment ring follows its rotated material frame.
   q.x.fromBufferAttribute(p,i).applyMatrix4(frame.forward);
   q.best.copy(q.x);''')
    code=change(code,'''  for(const e of edges)e.len=e.x.rest.distanceTo(e.y.rest);
  for(let pass=0;pass<12;pass++){''','''  let initialPeak=0,initialEnergy=0;
  for(const e of edges){
   e.len=e.x.rest.distanceTo(e.y.rest);
   const error=Math.abs(e.x.x.distanceTo(e.y.x)-e.len);
   initialPeak=Math.max(initialPeak,error);
   initialEnergy+=error*error;
  }
  if(initialPeak<.00001)return;
  let bestPeak=initialPeak;
  for(let pass=0;pass<16;pass++){''')
    return change(code,'''   if(peak<.00001)break;
  }
  for(let i=0;i<p.count;i++){
   u.copy(vertices[refs[i]].x).applyMatrix4(ids[i].inverse);''','''   if(pass%4===3||peak<.00001){
    let energy=0,worst=0;
    for(const e of edges){
     const diff=e.x.x.distanceTo(e.y.x)-e.len;
     energy+=diff*diff;worst=Math.max(worst,Math.abs(diff));
    }
    if(worst<bestPeak&&energy<initialEnergy){
     for(const q of vertices)q.best.copy(q.x);
     bestPeak=worst;
    }
    if(peak<.00001)break;
   }
  }
  if(bestPeak===initialPeak)return;
  for(let i=0;i<p.count;i++){
   u.copy(vertices[refs[i]].best).applyMatrix4(ids[i].inverse);''')


def stage():
    if digest(base/'studio.js')!='e7e7495c4f8e13603987ef9e441a495283e5ef34c1e078f3045ab127031d4d2e':
        raise ValueError('230 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19030,19031)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
