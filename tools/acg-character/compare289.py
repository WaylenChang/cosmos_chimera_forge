"""Compare both walls, including exact surface intersections against the hidden thighs."""
from report289 import *
from cloth289 import room as study
from collections import Counter


def read(folder,clip):
    d=folder/'lower289'/clip
    data=json.loads(gzip.decompress((d/'walls.json.gz').read_bytes()))
    assert data['served']['studio.js']==digest(folder/'studio.js')
    return data


def summarize(folder,clip='chr_run',baseline=room):
    a,b=read(baseline,clip),read(folder,clip)
    assert a['cuts']==b['cuts'] and a['summary']==b['summary']
    results=[]
    for s,t in zip(a['results'],b['results'],strict=True):
        assert s['j']==t['j']
        for name,info in b['cuts'].items():
            shape=(2,-1,info['width'],3)
            q=np.array(info['rest']).reshape(shape)
            p,r=[np.array(x['walls'][name]).reshape(shape) for x in (s,t)]
            before,after=[metrics(q,x) for x in (p,r)]
            assert np.isfinite(after).all() and after[0]<.001 and after[4]<.001
            old,new=[set(map(tuple,x['hits'][name])) for x in (s,t)]
            results.append(dict(j=s['j'],name=name,old=before,new=after,shift=1000*norm(p-r).max(),
                                hits=[len(old),len(new)],added=sorted(new-old),cleared=sorted(old-new)))
    for k in ['old','new']:
        vals=abs(np.array([x[k] for x in results]))
        print(k,'max',vals.max(axis=0).round(4),'mean',vals.mean(axis=0).round(4))
    for j in b['summary']:
        rows=[x for x in results if x['j']==j]
        print(j,'hits',np.sum([x['hits'] for x in rows],axis=0),'new',sum(len(x['added']) for x in rows),
              'peak mm',round(max(x['shift'] for x in rows),2),'worse',[(x['name'],x['hits']) for x in rows if x['hits'][1]>x['hits'][0]][:5])
    (folder/'lower289'/clip/'comparison.json').write_text(json.dumps(results,allow_nan=False))
    return results


if __name__=='__main__':summarize(study)
