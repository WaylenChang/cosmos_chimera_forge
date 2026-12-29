"""Apply weft tension in the null space of the two adjacent warp constraints."""
from cloth265 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
from cloth262 import room as shoulder
from check236 import check
import sys,shutil
room=ROOT/'rain82cloth268'


def material(code):
    code=change(code,'function fold212(p,cut,u,g,sign,passes,paired=false){','function fold212(p,cut,u,g,sign,passes,paired=false,tension=false){')
    code=change(code,'   if(paired&&!stressed)continue;','   if(paired&&!stressed&&!tension)continue;')
    code=change(code,'   const width=x.distanceTo(p[left])+x.distanceTo(p[right]);',"""   const width=x.distanceTo(p[left])+x.distanceTo(p[right]);
   // Preserve the binding boundary. With both warp pitches fixed, the
   // interior point has a single free rotation about the warp chord.
   const cutL=cut[i].distanceTo(cut[left]),cutR=cut[i].distanceTo(cut[right]);
   const l0=x.distanceTo(p[left])-cutL,r0=x.distanceTo(p[right])-cutR;
   const local0=l0*l0+r0*r0;
   if(tension){
    if(left===i||right===i||Math.abs(error[row])<.00008)continue;
    if(Math.abs(l0)<.15*cutL&&Math.abs(r0)<.15*cutR)continue;
    cost+=1e6*(local0+error[row]*error[row]/(w-1));
   }""")
    code=change(code,'    const next=energy(i,false)+dw*dw*1e6;',"""    let next=energy(i,false)+dw*dw*1e6;
    if(tension){
     const l=p[i].distanceTo(p[left])-cutL,r=p[i].distanceTo(p[right])-cutR;
     const strain=l*l+r*r;
     if(strain>=local0||Math.abs(error[row]+dw)>=Math.abs(error[row]))continue;
     if(Math.max(Math.abs(l),Math.abs(r))>Math.max(Math.abs(l0),Math.abs(r0)))continue;
     next+=1e6*(strain+(error[row]+dw)**2/(w-1));
    }""")
    marker='  if(resolve196(true))copy185(draw154,saved206);\n }\n function settle210()'
    return change(code,marker,"""  if(resolve196(true))copy185(draw154,saved206);
  copy185(saved206,draw154);
  for(let f=0;f<2;f++)fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],3,true,true);
  if(resolve196(true))copy185(draw154,saved206);
 }
 function settle210()""")


def stage():
    assert digest(base/'studio.js')=='45a0db600b6d1e55c5b2f007396735053254a535d81e7abc060d8c073b767235'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19065,19068)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
