"""Assemble the two panel reactions once on the sewn shoulder line."""
from cloth261 import base as source,room as base,ROOT,digest,publish,wasm97,hold
from probe214 import change
from check236 import check
from tempfile import TemporaryDirectory
from pathlib import Path
import json,sys,shutil
room=ROOT/'rain82cloth262'


def material(code):
    return change(code,"""  for(let f=0;f<2;f++)for(let i=0;i<N-W;i++){
    draw154[f][i].add(pull166[f][i]);
    if(i<W)draw154[1-f][i].copy(draw154[f][i]);
  }""","""  // One shared degree of freedom with the mass of both adjacent sheets.
  // A common correction must have the same displacement as on a single sheet.
  for(let i=0;i<W;i++){
   push166.lerpVectors(pull166[0][i],pull166[1][i],.5);
   draw154[0][i].add(push166);
   draw154[1][i].copy(draw154[0][i]);
  }
  for(let f=0;f<2;f++)for(let i=W;i<N-W;i++)draw154[f][i].add(pull166[f][i]);""")


def trial(folder,tag):
    path=source/tag/'result.json'
    n=len(json.loads(path.read_bytes())['results'])
    check(folder,source,tag,n,diagnostic=True,output=tag+'.json')
    data=json.loads((folder/(tag+'.json')).read_bytes())['samples']
    for s in data:
        rows=s['timings205']
        print('audit',s['motion'],sum(s['after']),*[round(max(r[key] for r in rows),3) for key in ('old','now','residual')],*[sum(r['after'][key] for r in rows) for key in ('thin','reversed','opposed')],flush=True)


def stage():
    assert digest(base/'studio.js')=='fcb63f5b2620c77eaf376e11cbf3e490d229336932cb162c86a1ff66e21b1582'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19061,19062)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
