"""Measure the feasibility of the mounted 155 silhouette with the original cut."""
from cloth217 import room,digest
from hold213 import read,control
import numpy as np
import json


def audit():
    mount=json.loads((room/'bowShots/served.json').read_bytes())
    assert mount['amemori_sumiha-astra_fit.glb']==digest(control/'amemori_sumiha.glb')
    source=json.loads((room/'bowShots/result.json').read_bytes())['results'][0]['source']
    rest=np.array([p[:2337*3] for p in source]).reshape(4,41,57,3)*1000
    def span(g):
        return np.linalg.norm(np.diff(g,axis=2),axis=3).sum(axis=2)
    ref=span(rest)
    result={}
    for f in (control,room):
        h=read(f)
        assert np.allclose(rest[:,:,-1],np.array(h['bind'])*1000)
        rows=[]
        for row in h['results']:
            if row['grid'] is None:continue
            p=1000*np.array(row['grid']).reshape(rest.shape)
            w=span(p)
            chord=np.linalg.norm(p[:,-1,-1]-p[:,-1,0],axis=-1)
            rows.append(dict(step=row['j'],hem=w[:,-1].tolist(),cut=ref[:,-1].tolist(),
                             chord=chord.tolist(),minimumExcess=np.maximum(0,chord-ref[:,-1]).tolist(),
                             error=(w-ref).tolist(),drop=(p[:,0,-1,1]-p[:,-1,-1,1]).tolist()))
        assert len(rows)==8
        result[f.name]=rows
        for key in ['cut','hem','chord','minimumExcess','drop']:
            print(f.name,key,np.round(rows[-1][key],1))
    (room/'widthBaseline.json').write_text(json.dumps(result,allow_nan=False))


if __name__=='__main__':
    audit()
