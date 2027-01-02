"""Read back actual tip lanes, joined velocities and cross-arm clearances."""
from audit_ae import *

sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import csvout,compare
def lanes():
    out=[]
    for s in STEMS:
        capture(s)
        for b in ('AD','AE'):
            rows,edges,keys,meta=tracks(s,b)
            for slot,(x,c) in rows.items():
                e=c['event']
                cut=slot in ['atk_front','atk_jump','atk_roll'] and s in STEMS[2:4]
                for k,a in (e.get('accents') or ({e['key']:e['tick']} if cut else {})).items():
                    i=215+10*keys.index(k)
                    o=x[:,i:i+3];m=matrix(x[:,i+3:i+7])
                    axis=m[a,:,1];tip=o+length(k)*m[:,:,1]
                    u,v=a-12,a+4
                    d=tip[v]-tip[u]
                    path=tip[u:v+1]-tip[u]
                    lateral=norm(path-dot(path,axis)[:,None]*axis).max()
                    alignment=dot(unit(np.diff(tip[u:v+1],axis=0)),m[u:v,:,1])
                    out.append(dict(stem=s,slot=slot,bank=b,tool=k,at=a,kind='cut' if cut else c['grip'],
                        feed=dot(d,axis),handFeed=dot(o[v]-o[u],axis),lateral=lateral,minimumCos=alignment.min(),
                        drop=-d[1],across=np.ptp(path[:,0]),height=tip[a,1],withdrawal=dot(tip[v]-tip[a+27],axis),link=compare(s,slot)))
    csvout('lanes.csv',out)
    for b in ('AD','AE'):
        for cat in ['cut','forward','reverse']:
            r=[x for x in out if x['bank']==b and x['kind']==cat]
            print(b,cat,len(r),{k:np.round([min(x[k] for x in r),max(x[k] for x in r)],3).tolist() for k in (['across','drop'] if cat=='cut' else ['feed','lateral','minimumCos','withdrawal'])})
            for x in r:
                if b=='AE' and cat!='cut' and x['minimumCos']<.97:print('review',x['slot'],x['tool'])
if __name__=='__main__':lanes()
