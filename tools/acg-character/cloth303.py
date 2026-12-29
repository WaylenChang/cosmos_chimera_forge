"""Keep yarn and gauge invariant while sliding along the skinned thigh."""
from cloth301 import room as base,ROOT,digest,publish,wasm97,hold,change
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth303'


def material(code):
    helper=Path(__file__).with_name('contact303.js').read_text()
    code=change(code,'  update(){for(const [i,v] of points)read(i,v);refit(root)},','  correct303,\n  update(){for(const [i,v] of points)read(i,v);refit(root)},')
    mark=' return {\n  correct303,'
    code=change(code,mark,helper+mark)
    return change(code,'''   // Keep every sewn ring together during the line search.
   active=active.filter(s=>contacts.has(s.part));''','''   // Contact rotates entire yarns on each affected ring. Only reduce
   // tension if the rotated shell still intersects the moving support.
   active=active.filter(s=>contacts.has(s.part));
   thigh.correct303(active);
   contacts.clear();
   for(const s of active)if(thigh.intersects(s))contacts.add(s.part);
   if(!contacts.size)break;
   active=active.filter(s=>contacts.has(s.part));''')


def stage():
    assert digest(base/'studio.js')=='4cc20d00e0446aa722f1e3d8c51f7271d3cc44114e8ab9485f395ba003ccbff4'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19101,19103)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
