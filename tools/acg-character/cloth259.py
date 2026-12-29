"""Minimize discrete bending energy before each fine membrane projection."""
from cloth258 import room as base,ROOT,digest,publish,wasm97,change,hold
import sys,shutil
room=ROOT/'rain82cloth259'


def material(code):
    marker=' function turn163(grid,amount){'
    code=change(code,marker,""" const lower259=new V(),upper259=new V(),change259=new V();
 // Negative gradient of 1 - dot(t0,t1). Both force and torque sum to zero
 // before applying the support reactions. Reproject yarn lengths afterwards.
 function bend259(grid,reverse){
  for(const face of grid)for(let c=1;c<W;c++)for(let k=2;k<39;k++){
   const r=reverse?40-k:k,i=r*W+c;
   const a=face[i-W],b=face[i],d=face[i+W];
   const l=lower259.subVectors(b,a).length(),h=upper259.subVectors(d,b).length();
   if(Math.min(l,h)<1e-6)continue;
   lower259.divideScalar(l);upper259.divideScalar(h);
   const cosine=lower259.dot(upper259);
   const scale=.095*l*l*h*h/(l*l+h*h);
   change259.copy(lower259).multiplyScalar(cosine).sub(upper259).multiplyScalar(scale/l);
   a.add(change259);b.sub(change259);
   change259.copy(upper259).multiplyScalar(-cosine).add(lower259).multiplyScalar(scale/h);
   d.add(change259);b.sub(change259);
  }
 }
"""+marker)
    return change(code,'turn163(draw154,.20);weave(true);','turn163(draw154,.20);bend259(draw154,k%2);weave(true);')


def stage():
    assert digest(base/'studio.js')=='640031c9747635bca07254596230e72aa75d8163454e590e56dcc6283dfa15a4'
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19058,19059)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    else:stage()
