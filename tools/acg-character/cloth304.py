"""Transport the previous row correction without reversing the next warp."""
from cloth303 import room as base,ROOT,digest,publish,wasm97,hold,change
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth304'


def material(code):
    code=change(code,Path(__file__).with_name('contact303.js').read_text(),Path(__file__).with_name('contact304.js').read_text())
    marker='    pos[z]=s.world[i];prev[z]=s.world[i-s.width];pitch[z]=s.length[i];'
    return change(code,marker,'''    // Neighbouring rows can move more than one pitch under compression.
    // Use the pre-strain tangent to guide the subsequent link.
    if(row>1&&s.start301)project296(s.world,s.start301,i,s.width,s.length[i],d,shift[z]);
'''+marker)


def stage():
    assert digest(base/'studio.js')=='eb1cad41c1d56972ff3207d9b5fa2f155bba58e3110d6b7cf76de9fd8b8e2fe6'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19103,19104)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
