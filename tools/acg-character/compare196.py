"""Separate geometric contact changes from the following displacement sample."""
from cloth195 import room as base
from cloth196 import room
from review192 import series,differences,load
from paired166 import paired
import json


def check(key):
    paired(base/key,room/key)
    records=differences(room,base,key)
    changes=[]
    for a,b in zip(series(base,key),series(room,key),strict=True):
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            def shape(r):
                return [r['strain'],r['panels'],r['hits'],[{k:v for k,v in w.items() if k!='travel'} for w in r['walls']]]
            if shape(x)==shape(y) and x['bottoms']==y['bottoms']:continue
            changes.append(dict(clip=a['name'],step=i,before=list(map(len,x['hits'])),after=list(map(len,y['hits'])),
                                sleeve=shape(x)!=shape(y),lower=x['bottoms']!=y['bottoms']))
    print(key,changes)
    (room/key/'contact196.json').write_text(json.dumps(dict(changed=changes,panels=records),indent=2))
    return changes


if __name__=='__main__':
    rows=check('challenge')+check('faces')
    print('Unchanged samples excluding timings and displacement history',162-len(rows))
