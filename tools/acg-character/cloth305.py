"""Couple bending, warp length, diagonal shear and weft strain across rows."""
from cloth304 import room as base,ROOT,digest,publish,wasm97,hold,change
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth305'


def material(code):
    marker=' function cloth290(pieces,passes){'
    code=change(code,marker,Path(__file__).with_name('relax305.js').read_text()+marker)
    marker='   cloth290(active,48);'
    code=change(code,marker,marker+'\n   relax305(active,12);')
    marker='    if(strength&&thigh.intersects(surface))contacts.add(surface.part);'
    return change(code,marker,'''    // Re-evaluate the inner wall in the current material frame.
    surface.frame305??=vectors(n);
    for(let i=0;i<n;i++)surface.frame305[i].subVectors(lining[i],world[i]).normalize();
    lining289(world,lining,surface.frame305,innerCut,width,gap);
    surface.guide=surface.frame305;
    orient291(surface);
    inner292(surface,6);
    orient291(surface,true);
    surface.guide=guide;
'''+marker)


def stage():
    assert digest(base/'studio.js')=='1809fd82881b084eb70c66d50184c3601f4792c2be0028a06eb72353d4e163e6'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19104,19105)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
