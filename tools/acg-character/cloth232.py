"""Bind the two-edge strap fit to the shared world-space cloth step."""
from cloth231 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth232'


def material(code):
    start=code.index('function cloth86(view){')
    end=code.index('// Two material spans',start)
    code=code[:start]+Path(__file__).with_name('webbing232.js').read_text()+code[end:]
    marker='    contact95(nodes,profile,leather,pad,chart,surface);'
    code=change(code,marker,marker+'\n    if(rain&&!pad)view.cloth86.fit(p.getX(0),profile,p,frame);')
    code=change(code,'view.cloth86.rail(r.c.x,j,pad)','view.cloth86.rail(p.getX(0),j,pad)')
    code=change(code,'if(rain)deferred97.push(complete97);else complete97();','if(rain)deferred97.push({pad,complete97});else complete97();')
    return change(code,'for(const complete of deferred97)complete();','for(const pad of [false,true])for(const job of deferred97)if(job.pad===pad)job.complete97();')


def stage():
    if digest(base/'studio.js')!='6b50eaedcd36b6d3a37e2d0a93cc45192dd975c601e4af3fc3f69c78f2c2f9f4':
        raise ValueError('231 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19031,19032)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
