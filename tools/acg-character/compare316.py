"""Compare every selected pose and piece directly with the archived dense run."""
from pathlib import Path
import csv,json,sys
from focus316 import source
root=source.room.parent
def read(folder):
    with (folder/'clips.jsonl').open() as f:
        for line in f:
            clip,=json.loads(line)
            yield clip
def compare(folder):
    clips={c['name']:c for c in read(folder)}
    changes=[]
    def record(piece,key,x,y,tol=0):
        if abs(y-x)>tol:changes.append([name,i,piece,key,x,y,y-x])
    for old in read(source.room/'survey315'):
        name=old['name']
        if name not in clips:continue
        new=clips.pop(name)
        assert new['id']==old['id'] and new['advanced']==len(old['rows'])
        for row in new['rows']:
            i=row['step']
            prev=old['rows'][i]
            assert row['t']==prev['t'] and row['pieces'].keys()==prev['pieces'].keys()
            for piece,p in prev['pieces'].items():
                for k,key in enumerate(['warp','innerWarp','absWidth','innerAbsWidth','reverse','opposed','gauge']):
                    record(piece,key,p[k],row['pieces'][piece][k],0 if k in (4,5) else .001)
            for key,x in prev['extension'].items():
                record(key,'stretch',x,row['extension'][key],.001)
            for piece in set(dict(row['thighs']))|set(dict(prev['thighs'])):
                def hits(r):return {tuple(t) for t in dict(r['thighs']).get(piece,[])}
                a,b=hits(prev),hits(row)
                for side,face in a^b:record(piece,side+str(face),int((side,face) in a),int((side,face) in b))
            for k,(a,b) in enumerate(zip(prev['hits'],row['hits'],strict=True)):
                record('sleeve'+str(k),'arm',len(a),len(b))
            def summary(r):
                return [round(r['extension']['Over skirt'],3),round(max(r['pieces']['Front_banner'][:2]),3),*[sum(p[k] for p in r['pieces'].values()) for k in (4,5)],sum(len(t) for _,t in r['thighs'])]
            print(name,i,summary(prev),summary(row))
    assert not clips
    with (folder/'delta.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['clip','step','piece','metric','315','sample','delta'])
        w.writerows(changes)
    from collections import Counter
    print('increases',Counter(c[3] for c in changes if c[-1]>0),'changes',len(changes))
if __name__=='__main__':
    for folder in sys.argv[1:]:compare(root/folder)
