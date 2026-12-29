"""Apply distributed thigh reactions before reducing ring tension."""
from cloth301 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth302'


def material(code):
    code=change(code,'  intersects(s){\n   const ix=s.t.geo.index.array;', '''  intersects(s,react=false){
   let hit=false;
   const ix=s.t.geo.index.array;''')
    code=change(code,'    if(best!==Infinity)return true;', '''    if(best===Infinity)continue;
    if(!react)return true;
    hit=true;
    // Spread a contact impulse into neighbouring free yarns, including
    // those across the two selvages. Leave the waistband attached.
    for(let h=i;h<i+3;h++){
     const w=s.width,k=ix[h]%s.n,col=k%w,row=Math.floor(k/w);
     const depth=origin.dot(normal)-point(ix[h]).dot(normal);
     const push=Math.max(.004,Math.min(.014,depth+.007));
     for(let dc=-Math.min(w,10);dc<=Math.min(w,10);dc++){
      const j=col+dc,target=j<0?s.prev:j>=w?s.next:s;
      if(!target||!target.reaction302)continue;
      for(let r=Math.max(1,row-4);r<=Math.min(row+4,target.n/w-1);r++){
       const weight=Math.max(0,1-(r-row)**2/25-dc*dc/121);
       if(!weight)continue;
       const id=r*w+(j+w)%w;
       target.reaction302[id].addScaledVector(normal,weight*push);
       target.weight302[id]+=weight;
      }
     }
    }''')
    code=change(code,'   return false;\n  }\n };\n}\nfunction skirtFinish(targets){','   return hit;\n  }\n };\n}\nfunction skirtFinish(targets){')
    code=change(code,'  for(const strength of [1,.35,.1,0]){','''  for(const s of active){
   s.reaction302??=vectors(s.n);
   s.weight302??=new Float64Array(s.n);
   s.weight302.fill(0);
   for(const v of s.reaction302)v.setScalar(0);
  }
  for(const [step,strength] of [1,1,.35,.1,0].entries()){''')
    code=change(code,'    for(let i=0;i<s.n;i++)s.world[i].copy(s.start301[i]);','''    for(let i=0;i<s.n;i++){
     s.world[i].copy(s.start301[i]);
     if(step===1&&s.weight302[i]>0)s.world[i].addScaledVector(s.reaction302[i],1/(s.weight302[i]+2));
    }''')
    code=change(code,'    if(strength&&thigh.intersects(surface))contacts.add(surface.part);','    if(strength&&thigh.intersects(surface,step===0))contacts.add(surface.part);')
    return code


def stage():
    assert digest(base/'studio.js')=='4cc20d00e0446aa722f1e3d8c51f7271d3cc44114e8ab9485f395ba003ccbff4'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19101,19102)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
