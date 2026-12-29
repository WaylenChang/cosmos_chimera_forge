"""Allow sliding if the sticking solution leaves tension or unresolved contact."""
from cloth201 import room as base, ROOT, digest, wasm97, publish
from pathlib import Path
import shutil
import sys
here=Path(__file__).resolve().parent
room=ROOT/'rain82cloth202'


def player():
    if digest(base/'studio.js')!='a584080a331cfc1bbcd2c6ae2c16c5bcd36e673b1357557cd212751195eec86c':
        raise ValueError('201 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    block=(here/'contact201.js').read_text()
    if code.count(block)!=1:
        raise ValueError("Sticking contact changed")
    revised=block.replace("let load=0,energy=0,peak=0;","let load=0,energy=0;\n  const peak=[0,0];")
    revised=revised.replace("peak=Math.max(peak,Math.abs(excess));","peak[f]=Math.max(peak[f],Math.abs(excess));")
    revised=revised.replace("slide.peak<stick.peak","slide.peak.every((value,f)=>value<=stick.peak[f])")
    if "peak[f]=" not in revised or "slide.peak.every" not in revised:
        raise ValueError("Unexpected change")
    return code.replace(block,revised)


def stage():
    code=player()
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19002,19003)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
