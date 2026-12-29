"""Compare the contact projection against the measured unconstrained pose."""
from report292 import read,measure,np,geometry,join,json
from cloth301 import room,base
from pathlib import Path
import subprocess


def compare():
    d=read(base,'chr_interact_pickup')
    s=d['results'][1]
    r=subprocess.run(['node',Path(__file__).with_suffix('.cjs'),room,'output'],stdout=subprocess.PIPE,check=True)
    before=s['walls']
    after=json.loads(r.stdout)
    rotated=json.loads(subprocess.check_output([*r.args,'rotate']))
    peak=max(np.abs(np.array(after[k])-rotated[k]).max() for k in after)
    assert peak<1e-9,peak
    print('Rotation error in mm',peak*1000)
    for raw in [before,after]:
        s['walls']=raw
        print(np.round(measure(d,s)[:8],5))
        ref,frames=join(d,'Red skirt')
        print('Max spacing deviation',abs(frames[1]-ref).max())
    for k,info in d['cuts'].items():
        if info['part']!='Red skirt':continue
        a,b=(np.array(v[k]) for v in (before,after))
        delta=np.linalg.norm(b-a,axis=1).max()
        if delta>.0001:
            r1,r2=[geometry(info,v)[1] for v in (a,b)]
            print(k,round(1000*delta,3),sum(r2&~r1),sum(r1&~r2))

if __name__=='__main__':compare()
