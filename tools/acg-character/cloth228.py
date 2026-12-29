"""Let narrow textile assemblies use the same fixed-step fabric system as the skirt and sleeves."""
from cloth227 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth228'


def material(code):
    marker='function mount85(view,state){'
    code=change(code,marker,Path(__file__).with_name('hanging228.js').read_text()+marker)
    code=change(code,'{key,length,bob:bob85(rate,limit),q:', '{key,length,rate,limit,q:')
    code=change(code,'group.tail={bob:bob85(rate*1.35,limit*.36),q:', 'group.tail={q:')
    code=change(code,' for(const a of groups.values())if(!a.root||!a.ring.length)throw Error(\'Missing support \'+a.key);', ''' for(const a of groups.values()){
  if(!a.root||!a.ring.length)throw Error('Missing support '+a.key);
  if(a.tail)a.fabric=hanging228(a);
  else a.bob=bob85(a.rate,a.limit);
 }''')
    start=code.index('    bob.step(u.copy(origin).addScaledVector(axis,length),axis,interval);')
    end=code.index('\n   }\n  },\n  hair(p)',start)
    return code[:start]+'''    if(a.fabric)a.fabric.advance(axis,interval);
    else{
     bob.step(u.copy(origin).addScaledVector(axis,length),axis,interval);
     q.setFromUnitVectors(axis,w.copy(axis).addScaledVector(bob.x,1/length).normalize());
    }'''+code[end:]


def stage():
    if digest(base/'studio.js')!='46175f60daecd116840237b0469e0f029218a779e73e6d3d45eca5bd1d1f3168':
        raise ValueError('227 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19027,19028)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
