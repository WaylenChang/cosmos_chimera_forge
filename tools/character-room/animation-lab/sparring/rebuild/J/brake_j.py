"""Test the sword's own handle pivot when absorbing impact. Keep R10 immutable."""
from contact_j import *
def brake(x,locks,sigma,mode):
    y=copy7(x);h,q,o,m=y;p=points(x)
    ix=np.flatnonzero(locks)
    for win in windows(locks):
        # Reconstruct the handle through both palms as the rigid pivot.
        mid=p[win][:,[14,37]].mean(axis=1)
        center=fit(mid,sigma)
        old=m[win].copy()
        m[win]=orientation(old,sigma*mode) if mode else old
        u=m[win]@transpose(old)
        o[win]=center+mul(u,x[2][win]-mid)
        for j,s in HANDS:
            goal=center+mul(u,p[win,j]-mid)
            if norm(goal-p[win,j-2]).max()>.46299:return None
            q[win,j:j+16]=u[:,None]@x[1][win,j:j+16]
            restore_bend(q[win],p[win],j,s,goal,0,None,p[win])
    for v,b in zip(y,x):v[locks]=b[locks]
    return y


def apply(stem):
    assert stem=='sword_2h'
    w=config(stem);dest=path(stem,'J');digest=sha(dest)
    f=ROOT_J/(stem+'.json');data=json.loads(f.read_bytes())
    assert data['hash']==digest and data['oldHash']==sha(path(stem,'I'))
    raw=ROOT_J/'pre-brake';raw.mkdir(exist_ok=True)
    for src in [dest,f,ROOT_J/'arm-screen.csv',ROOT_J/('mounted-'+stem+'.json'),ROOT_J/'replay-links.json',*ROOT_J.glob('sword_2h-*.jpg')]:
        if not (raw/src.name).exists():(raw/src.name).write_bytes(src.read_bytes())
    assert sha(raw/dest.name)==digest
    prev=load(dest);meta={a['name']:a['extras'] for a in prev['animations']}
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=prev['asset']['extras']
    doc.doc['asset']['extras']['directionJ']['brakeSource']=digest
    w.entries=meta;w.templates={r:meta[k] for r,k in w.roles.items()}
    whole=w.roles[WH];shots={};log={}
    for role,k in w.roles.items():
        if k==whole:continue
        x,e=read(w,k,True)
        if role in (FINISH,'atk_sweep','atk_dash'):
            t=e['event']['tick'];lock=pins(w)[k];lock[:t-19]=True;lock[t+19:]=True
            y=brake(x,lock,.63 if role==FINISH else .65,1)
            a=data['cases'][k]['after'];b,_=measure(w,y,e)
            assert b['armJerkMm']<a['armJerkMm']*.72 and b['tipStep']<a['tipStep']*.78
            assert high(y)<high(x)+.08 and b['step']<a['step']+.45
            assert not b['crossings'] and b['floorMm']>0 and b['nativeGripMm']<a['nativeGripMm']+.002
            assert norm(w.tip(y)-w.tip(x)).max()<.03
            v=np.array(a['velocityAt']);u=np.array(b['velocityAt'])
            assert norm(v-u)<norm(v)*.08
            log[k]=dict(tick=t,rmsMm=[high(x),high(y)],tipStep=[a['tipStep'],b['tipStep']],armJerkMm=[a['armJerkMm'],b['armJerkMm']])
            x=y
        shots[k]=x
    combine_phases(w,shots)
    for k,e in meta.items():
        x=shots[k] if k in shots else read(w,k,True)[0]
        store(doc,w,k,x,e);e['revision']=23
    dump(ROOT_J/'brake.json',log)
    print(log,flush=True)
    save_sword(doc,dest)
if __name__=='__main__':apply(sys.argv[1])
