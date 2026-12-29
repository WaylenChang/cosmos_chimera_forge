"""Reproduce mounted material inputs and compare potential solver changes in memory."""
from cloth307 import room
from report292 import read,measure,np,geometry,join,json,norm
from pathlib import Path
import subprocess


def compare(opts,clip='chr_interact_pickup',step=9,rotate=False):
    d=read(room,clip)
    sample=next(s for s in d['results'] if s['j']==step)
    source=sample['walls']
    p=subprocess.run(['node',Path(__file__).with_suffix('.cjs'),room,clip,str(step),'rotate' if rotate else 'normal'],input=json.dumps(opts).encode(),stdout=subprocess.PIPE,check=True)
    rows=[]
    for line in p.stdout.splitlines():
        r=json.loads(line)
        sample['walls']=r['walls']
        v=measure(d,sample)[:8]
        seams=[]
        for part in ('Red skirt','Over skirt'):
            ref,frames=join(d,part)
            frame=frames[d['summary'].index(step)]
            seams.append(float(frame[:,0].max()))
        print(r['opt'],round(r['peak']*1000,6),np.round([*v,*seams],4),r['hits'])
        rows.append(r)
    assert len(rows)==len(opts)
    return rows


if __name__=='__main__':compare([None])
