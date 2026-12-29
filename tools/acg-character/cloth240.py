"""Apply the same common-axis bending constraints to both joined edges."""
from cloth239 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from cloth238 import room as assets
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth240'


def material(code):
    code=change(code,'function score(c){\n   let cost=0;',"""const priorFaces=new Uint8Array(depth*8);
  function score(c,record=false){
   let cost=0,index=0;""")
    code=change(code,'if(area<1e-12){cost+=10;return}',"""if(area<1e-12){
     if(record)priorFaces[index]=7;
     index++;cost+=10;return;
    }""")
    marker='    const compression=Math.max(0,.6-gap),fold=Math.max(0,.3-jacobian);'
    code=change(code,marker,"""    // Test the incident triangles independently before committing a twist.
    const flags=(gap<.5?1:0)|(gap<0?2:0)|(jacobian<0?4:0);
    if(record)priorFaces[index]=flags;
    else if(flags&~priorFaces[index])cost=Infinity;
    index++;
"""+marker)
    return change(code,'const prior=score(c);','const prior=score(c,true);')


def stage():
    if digest(base/'studio.js')!='ff2b72002c9bfd33b884c6da1d2c58f0817fc69657e00db9f9e1327fe9d604dc':
        raise ValueError('239 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(assets/name,room/name)
    publish(assets,room,material((base/'studio.js').read_text(encoding='utf8')),19038,19040)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
