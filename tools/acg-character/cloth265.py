"""Relax local turns at fixed yarn pitches with a two-wall orientation guard."""
from cloth263 import material as director
from cloth262 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
import sys,shutil
room=ROOT/'rain82cloth265'


def material(code):
    code=change(code,'function fold212(p,cut,u,g,sign,passes){','function fold212(p,cut,u,g,sign,passes,paired=false){')
    code=change(code,'  function sharp(i){','''  let stressed=false;
  function sharp(i){''')
    code=change(code,'   let cost=0;local=0;','''   let cost=0;local=0;stressed=false;''')
    code=change(code,'    if(reference){\n     // Protect threshold crossings', '''    if(paired){
     if(gap<.5||jac<0)stressed=true;
     if(reference){
      reserve[k]=gap<0?gap:gap<.5?Math.min(.002,gap):Math.min(.501,gap);
      reserve[k+6]=Math.min(.002,jac);
     }else if(gap<reserve[k]-1e-10||jac<reserve[k+6]-1e-10)return Infinity;
     cost+=(gap<.5?.12:0)+(gap<0?1:0)+(jac<0?2:0);
    }else if(reference){
     // Protect threshold crossings''')
    code=change(code,'   if(!sharp(i))continue;\n   let cost=energy(i,true);','''   if(!paired&&!sharp(i))continue;
   let cost=energy(i,true);
   if(paired&&!stressed)continue;''')
    return change(code,'  if(resolve196(true))copy185(dirs172,saved206);','''  if(resolve196(true))copy185(dirs172,saved206);
  // A rotation about the neighboring warp chord preserves both yarn
  // pitches. Test the actual paired faces and the moving arm before use.
  copy185(saved206,draw154);
  for(let f=0;f<2;f++)fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],3,true);
  if(resolve196(true))copy185(draw154,saved206);''')


def stage():
    assert digest(base/'studio.js')=='0b1fb938d3eddd1e55366a8ef6050f62ff4248d80fb27cec416ca5f5b23073fc'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material(director((base/'studio.js').read_text(encoding='utf8'))),19062,19065)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
