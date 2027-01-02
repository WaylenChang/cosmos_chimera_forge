"""Measure support on a common 240 Hz grid regardless of grip density."""
from audit_ae import *
from audit_ad import tracks as previous
from report import csvout
def sample(x,c):
    step=c['density']
    if step==1:
        h=dense(x[:,:3]);q=dense(signfix(x[:,3:215].astype(float).reshape(-1,N,4)))
    else:
        z=x[::step//2].astype(float)
        h=z[:,:3];q=z[:,3:215].reshape(-1,N,4)
    q=world(matrix(q));p=fk(q,h);total=0
    for j in [9,32]:
        y,v=shoes(p,q,j)
        total+=norm(v[np.maximum(y[1:],y[:-1])<.012][:,[0,2]]).sum()*1000
    return float(total)
def compare():
    rows=[]
    for s in STEMS:
        capture(s)
        src=previous(s,'AD')[1];dst=tracks(s,'AE')[1]
        assert src.keys()==dst.keys()
        for id,(x,c) in dst.items():
            y,b=src[id]
            assert all(c[k]==b[k] for k in ('frames','depart','resume','mode','swaps','first','last'))
            if c['depart']!=b['depart']:assert ('spin' in c['first'] or c['first']=='atk_flurry_finish') and c['depart']>b['depart']
            if c['resume']!=b['resume']:assert 'spin' in c['last'] and c['resume']<b['resume']
            old=sample(y,b);new=sample(x,c)
            rows.append(dict(stem=s,slot=id,ADmm=old,AEmm=new,deltaMM=new-old))
    csvout('bridge-support.csv',rows)
    for s in STEMS+['all']:
        a=[r for r in rows if r['stem']==s or s=='all']
        print(s,'AD, AE, worst delta',round(sum(r['ADmm'] for r in a),3),round(sum(r['AEmm'] for r in a),3),max(a,key=lambda r:r['deltaMM']))
if __name__=='__main__':compare()
