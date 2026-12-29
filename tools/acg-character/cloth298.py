"""Use the moving leg surface for contact without imposing leg elevation on the hem."""
from cloth297 import material as remove_lift
from cloth296 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth298'


def material(code):
    code=remove_lift(code)
    start=code.index('function support73(')
    a=code.index('   const before=offset.copy(q);',start)
    b=code.index('   const u=arm?',a)
    return code[:b]+'''   if(!arm){
    // Slide up the obstacle only where radial contact alone would
    // require more material than the path from the waistband provides.
    const r=Math.hypot(q.x,q.z),u=W*(.5+Math.atan2(q.x,q.z)/wrap);
    const a=Math.floor(u),s=u-a;
    const span=Math.max(0,1.071-y);
    if(r>.04&&span>.005&&q.y>limit&&q.y<1.07){
     const boundary=j=>(1-s)*field[at(a,j)]+s*field[at(a+1,j)];
     const deficit=h=>{
      const v=(h-limit)*100,j=Math.min(H-2,Math.floor(v)),t=v-j;
      const skin=(1-t)*boundary(j)+t*boundary(j+1);
      const reach=Math.sqrt(Math.max(0,span*span-(1.071-h)**2));
      return skin+gap-Math.max(r,.134+reach);
     };
     let h=q.y,d=deficit(h);
     while(d>0&&h<1.069){
      const hi=Math.min(1.069,h+.005),e=deficit(hi);
      h=e<=0?h+(hi-h)*d/(d-e):hi;
      d=e;
     }
     q.y+=(h-q.y)*smooth26(0,.087,span);
    }
   }
'''+code[b:]


def stage():
    assert digest(base/'studio.js')=='e32819431bcd4345cd4680d16a70a5d837bc14055b185bc66101fa470d3f12d6'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19096,19098)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
