"""Velocity discontinuity at both cuts in the exported bridge graph."""
from audit_ab import *
import csv
def seams(bank):
    out=[]
    for s in STEMS:
        capture(s)
        rows,edges,keys,meta=tracks(s,'AB')
        if bank=='AA':
            from audit_aa import tracks as original
            rows,edges,keys,meta=original(s,'AA')
        for id,(edge,c) in edges.items():
            for end,slot,a in [(0,c['first'],c['depart']),(1,c['last'],c['resume'])]:
                src=rows[slot][0]
                step=-1 if end else 1
                x=np.vstack([src[max(0,min(len(src)-1,a-step))],src[a],edge[-1-c['density'] if end else c['density']]]).astype(float)
                idx=[1,3,12,13,14,35,36,37]
                local=matrix(x[:,3:215].reshape(-1,N,4))
                q=world(local);p=fk(q,x[:,:3])
                rot=R.from_matrix((local[1:,idx]@transpose(local[:-1,idx])).reshape(-1,3,3)).as_rotvec()
                err=norm(np.diff(rot.reshape(2,-1,3),axis=0)).max()*57.296
                def change(v):return float(120*norm(np.diff(v,n=2,axis=0)).max())
                wrist=change(p[:,[14,37]]-p[:,1:2])
                tool=0
                for i,k in enumerate(keys):
                    v=x[:,215+10*i:225+10*i]
                    if v[1,7]>.01:
                        tool=max(tool,change(v[:,:3]+(.18*matrix(v[:,3:7])[:,:,2] if 'shield' in k else length(k)*matrix(v[:,3:7])[:,:,1])-x[:,:3]))
                out.append(dict(stem=s,edge=id,end=end,angularStep=err,root=change(x[:,:3]),wrist=wrist,tool=tool))
                # Align the translation by the serialized edge/world offset.
                shift=np.array(c['delta']) if end else -np.array(rows[slot][1]['delta']) if c['mode']=='out' else 0
                x[2,:3]-=shift
                out[-1]['root']=change(x[:,:3])
    with (AB/('seams.csv' if bank=='AB' else 'seams-AA.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
    for key in ['angularStep','root','wrist','tool']:
        print(key,np.percentile([r[key] for r in out],[50,95,99,100]),[(r['stem'],r['edge'],r['end']) for r in sorted(out,key=lambda r:-r[key])[:3]])
if __name__=='__main__':
    for bank in ('AA','AB'):
        print(bank);seams(bank)
