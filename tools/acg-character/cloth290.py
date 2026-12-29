"""Deform the complete ring before reconstructing the lining and trim."""
from cloth289 import room as base,ROOT,digest,publish,wasm97,hold,change,here
import shutil,sys
room=ROOT/'rain82cloth290'


def material(code):
    code=change(code,(here/'weft289.js').read_text(),(here/'waist290.js').read_text())
    code=change(code,' const finishTrim=stitchTrim(surfaces,trim);',' ring290(surfaces);\n const finishTrim=stitchTrim(surfaces,trim);')
    return change(code,'   weft289(world,pattern,width,24);','''  }
  cloth290(surfaces,32);
  for(const surface of surfaces){
   if(surface.tube)continue;
   const {t,n,width,p,refs,world,move,gap,lining,guide,innerCut}=surface;''')


def stage():
    assert digest(base/'studio.js')=='b382345d401984642dcba9295322572d05b0c0b073c5c0e3aafac1c631488046'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19089,19090)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
