"""Use the moving leg surface for contact without imposing leg elevation on the hem."""
from cloth296 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth297'


def material(code):
    code=change(code,'const poses=[],limbs=[],hands=[];', 'const limbs=[],hands=[];')
    code=change(code,'hands.length=poses.length=limbs.length=0;', 'hands.length=limbs.length=0;')
    a=code.index('   const k=sign===1?2:8;',code.index('function support73('))
    b=code.index('   if(!arm){',a)
    code=code[:a]+code[b:]
    a=code.index('   if(!arm){\n    // Swing the hem up along the raised thigh')
    b=code.index('   const u=arm?',a)
    return code[:a]+code[b:]


def stage():
    assert digest(base/'studio.js')=='e32819431bcd4345cd4680d16a70a5d837bc14055b185bc66101fa470d3f12d6'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19096,19097)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
