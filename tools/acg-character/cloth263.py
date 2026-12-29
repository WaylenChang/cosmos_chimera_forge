"""Recover projected gauge with a constrained director on the unit sphere."""
from cloth262 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth263'


def material(code):
    code=change(code,'limit,original,finish=false){','limit,original,finish=false,exact263=false){')
    code=change(code,'  const bound=Math.cos(limit);','''  const guards263=exact263?Array.from({length:31},()=>({axis:new V(),level:0})):null;
  const bound=Math.cos(limit);''')
    a=code.index('   for(const step of (finish?')
    b=code.index('    if(v.dot(original[first][i])',a)
    c=code.index('   if(changed){x.copy(best);',b)
    extra=Path(__file__).with_name('director263.js').read_text()
    code=code[:a]+extra+'   function evaluate263(){\n'+code[b:c].replace('<bound)continue;','<bound)return;')+'   if(exact263)improve263();\n   else '+code[a:b].lstrip()+'    evaluate263();\n   }\n'+code[c:]
    return change(code,'  if(resolve196(true))copy185(dirs172,lining206);\n }\n function settle210()',"""  if(resolve196(true)){copy185(dirs172,lining206);return;}
  copy185(saved206,dirs172);
  shell210(draw154,dirs172,thickness172,inward171,2,2,0.84,lining206,true,true);
  if(resolve196(true))copy185(dirs172,saved206);
 }
 function settle210()""")


def stage():
    assert digest(base/'studio.js')=='0b1fb938d3eddd1e55366a8ef6050f62ff4248d80fb27cec416ca5f5b23073fc'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19062,19063)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
