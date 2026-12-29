"""Bound hem recovery by the tension of the fully supported material."""
from cloth205 import room as base, ROOT, digest, wasm97, publish
from cloth199 import embed_kernel
from path206 import optimize
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
room=ROOT/'rain82cloth206'


def stage():
    if digest(base/'studio.js')!='9ecf917e0fecaacbf63bbb0f232b484ffdee5e7c676a186c9507a3cd9626846a':
        raise ValueError('205 player drift')
    code=optimize((base/'studio.js').read_text(encoding='utf8'))
    kernel=(base/'weave.c').read_text()
    def patch(text, changes):
        for old,new in changes:
            if text.count(old)!=1:
                raise ValueError(old)
            text=text.replace(old,new)
        return text
    kernel=patch(kernel,[
        ('void hem189(void)', 'void hem189(int pressureOnly)'),
        ('double rebound=.1*','double rebound=pressureOnly?0:.1*'),
        ('if(l<.0000001)continue;', 'if(l<(pressureOnly?.00001:.0000001))continue;'),
        ('void coupled182(void){hem189();','void coupled182(int pressureOnly){hem189(pressureOnly);'),
    ])
    marker=' function route185(){'
    code=patch(code,[
        ('(balance=false,refresh=false)=>','(balance=false,refresh=false,recover=false)=>'),
        ("'coupled'?api.coupled182:", "'coupled'?()=>api.coupled182(recover?0:1):"),
        ("weave('coupled');support172();","weave('coupled',false,recover206);support172();"),
        ('let load=0,energy=0;', 'let load=0,energy=0,hem=0,shortening=0;'),
        ('const excess=length-widths201[f][r];','''const excess=length-widths201[f][r];
    if(r===40){
     hem=Math.max(hem,Math.abs(excess));
     shortening=Math.max(shortening,-excess/widths201[f][r]);
    }'''),
        ('return {load,energy,peak,tension,hits,','return {load,energy,peak,tension,hem,shortening,hits,'),
        ('stick.load<.04)return;', 'stick.load<.04)return stick;'),
        ('copy185(dirs172,normal201);\n  }','copy185(dirs172,normal201);\n   return stick;\n  }\n  return slide;'),
        (marker,(here/'select206.js').read_text()+marker),
        ('trace163("surface");contact201();','trace163("surface");select206();'),
    ])
    room.mkdir(exist_ok=True)
    publish(base,room,embed_kernel(base,room,code,kernel),19006,19007)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
