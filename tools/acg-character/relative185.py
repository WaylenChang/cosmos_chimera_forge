"""Separate global actor motion from relative cloth movement at matched frames."""
import json
import numpy as np
from cloth185 import room,base
from review167 import load


def relative(d,folder="contactShots"):
    rows=load(d/folder,'result.json')['results']
    result={}
    for a,b in zip(rows,rows[1:]):
        name,i=a['motion'].rsplit('_',1)
        if b['motion']!=name+'_'+str(int(i)+1):continue
        for panel in range(4):
            def skin(row):
                points=dict((i,p) for i,*p in row['body'])
                return np.array([points[k] for k in row['upper'][panel//2]])
            x,y=skin(a),skin(b)
            u,_,vt=np.linalg.svd((x-x.mean(0)).T@(y-y.mean(0)))
            rotation=u@np.diag([1.,1.,np.linalg.det(u@vt)])@vt
            def transform(z):
                return (z-x.mean(0))@rotation+y.mean(0)
            cloth=lambda row:np.array(row['panels'][panel]['points'][:4674])
            travel=np.linalg.norm(transform(cloth(a))-cloth(b),axis=1)*1000
            result[b['motion']+'_'+str(panel)]=dict(peak=float(travel.max()),rms=float(np.sqrt((travel**2).mean())),index=int(travel.argmax()),skinRms=float(np.sqrt(np.mean(np.sum((transform(x)-y)**2,axis=1)))*1000))
    return result


def compare(old=base,new=room,folder="contactShots",expected=32):
    a,b=relative(old,folder),relative(new,folder)
    assert a.keys()==b.keys() and len(a)==expected
    for key in ['peak','rms']:
        print(key,'old/new',max((v[key],k) for k,v in a.items()),max((v[key],k) for k,v in b.items()))
        print('largest increases',sorted([(b[k][key]-a[k][key],k) for k in a],reverse=True)[:3])
    (new/folder/'movement.json').write_text(json.dumps({old.name:a,new.name:b},indent=2))


if __name__=='__main__':compare()
