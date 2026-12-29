"""Refine only the unresolved state and keep the original contact solution available."""
from cloth284 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from cloth199 import embed_kernel
import sys
room=ROOT/'rain82cloth285'


def material(folder):
    k=(base/'weave.c').read_text()
    k=change(k,'static void solve182(void){','static void solve182(int refine){')
    k=change(k,'for(int it=0;it<72;it++){','for(int it=0;it<(refine?72:24);it++){')
    k=change(k,'hem189(pressureOnly);for(side=0;side<2;side++)solve182();','hem189(pressureOnly&1);for(side=0;side<2;side++)solve182(pressureOnly&2);')
    code=(base/'studio.js').read_text(encoding='utf8')
    code=change(code,'api.coupled182(recover?0:1)','api.coupled182((recover?0:1)|(refine?2:0))')
    code=change(code,'return (balance=false,refresh=false,recover=false)=>','return (balance=false,refresh=false,recover=false,refine=false)=>')
    code=change(code,"weave('coupled',false,recover206);","weave('coupled',false,recover206,extra285);")
    code=change(code,' function rim208(){',""" let extra285=false;
 const original285=rest.map(face=>face.map(()=>new V()));
 const field285=rest.map(face=>face.map(()=>new V()));
 function refine285(){
  const before=strain201(0);
  if(before.load<=.04||resolve196(true))return;
  copy185(original285,draw154);copy185(field285,dirs172);
  copy185(draw154,surface206);
  extra285=true;
  try{select206()}finally{extra285=false}
  const after=strain201(0);
  if(after.load<before.load&&after.energy<before.energy&&bounded215(after,before,.00008)&&
     after.residual<=Math.max(.000081,before.residual)&&!resolve196(true))return;
  copy185(draw154,original285);copy185(dirs172,field285);
 }
 function rim208(){""")
    code=change(code,'select206();rim208();','select206();refine285();rim208();')
    return embed_kernel(base,folder,code,k,strip_debug=True)


def stage():
    assert digest(base/'studio.js')=='27dfa218caeecc37872bf1eae5e32f8a6e4e5567000bcfbf4242f2e8caab95ef'
    room.mkdir(exist_ok=True)
    publish(base,room,material(room),19084,19085)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
