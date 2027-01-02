"""Verify the actual R6 tracks. Distinguish handle contact, blade support and unsafe crossings."""
from armed6 import *
from sweep_audit import intersects,ranges


owners=BODY['JOINTS_0'][:,0]
tri=INDEX.reshape(-1,3)
assert np.all(owners[tri]==owners[tri[:,:1]])
W=floats(PROPS[key]['vertices']).reshape(-1,3).astype(float)
I=np.frombuffer(base64.b64decode(PROPS[key]['index']),'<u4').reshape(-1,3)
Y=W[I]
low=Y.min(1);high=Y.max(1)
pieces={'blade':high[:,1]>.22,'guard':(high[:,1]<=.22)&(high[:,1]>.12),'handle':high[:,1]<=.12}
limbs={}
for j in range(1,53):
    ix=np.flatnonzero(owners==j)
    if not len(ix):continue
    local=BODY['POSITION'][ix]-POS[j]
    faces=np.searchsorted(ix,tri[owners[tri[:,0]]==j])
    limbs[j]=(local,faces,local.mean(0),norm(local-local.mean(0)).max())

def collide(points,faces,part):
    # Prune each joint and triangle in sword space before the bidirectional edge tests.
    L=low[part];H=high[part];B=Y[part]
    a=((points.min(1)<=H.max(0))&(points.max(1)>=L.min(0))).all(1)
    ix=np.flatnonzero(a)
    hits=set()
    for start in range(0,len(ix),20):
        rows=ix[start:start+20];A=points[rows][:,faces]
        lo=A.min(2);hi=A.max(2)
        i,j=np.where(((lo<=H.max(0))&(hi>=L.min(0))).all(2))
        if not len(i):continue
        u,b=np.where(((lo[i,j,None]<=H)&(hi[i,j,None]>=L)).all(2))
        if not len(u):continue
        T=A[i[u],j[u]];U=B[b]
        for f,g in [(T,U),(U,T)]:
            idx,_=intersects(f,g)
            hits.update(rows[i[u[idx]]].tolist())
    return sorted(hits)

def read6(name,midpoint):
    role=slots.get(codes[name],codes[name])
    t,p,q,it,meta=get('B',SLOT6,role)
    assert meta['id']==codes[name] and meta['revision']==6 and len(t)==meta['frames']
    return sample_glb(t,p,q,it,meta,midpoint)

def sample_glb(t,p,q,it,meta,midpoint):
    o=it[key][:,:3];m=matrix(it[key][:,3:7])
    if midpoint:
        # Local glTF interpolation. Rebuild the world hierarchy, including moving Root.
        tm=np.linspace(0,t[-1],len(t)*2-1);tm[::2]=t;tm[1::2]=(t[:-1]+t[1:])*.5
        def linear(v):
            out=np.empty((len(tm),3));out[::2]=v;out[1::2]=.5*(v[:-1]+v[1:]);return out
        def rot(v):return Slerp(t,R.from_matrix(v))(tm).as_matrix()
        x=np.empty((len(tm),53,3));r=np.empty((len(tm),53,3,3))
        for j,b in enumerate(PARENTS):
            if b<0:x[:,j]=linear(p[:,j]);r[:,j]=rot(q[:,j])
            else:
                x[:,j]=x[:,b]+mul(r[:,b],linear(mul(transpose(q[:,b]),p[:,j]-p[:,b])))
                r[:,j]=r[:,b]@rot(transpose(q[:,b])@q[:,j])
        p,q,o,m,t=x,r,linear(o),rot(m),tm
    return t,p,q,o,m,meta

def audit(name,midpoint=False,reader=read6):
    t,p,q,o,m,meta=reader(name,midpoint)
    mat=transpose(m)[:,None];local=mul(mat,p-o[:,None]);r=mat@q
    contacts={};gaps=[];wrists=[];thumb=[]
    for j,s,slot in [(14,1,-.066),(37,-1,.042)]:
        v=unit(p[:,j]-p[:,j-1])
        wrists.append(round(float(max(section(v,s*q[:,j,:,0]))),2))
        if j==14 and meta.get('support')=='transfer':
            gaps.append(None)
            continue
        if j==14 and name in defence:
            gap=local[:,j]-[-.0585,.399,0]
        else:
            gap=local[:,j]+grip_offset(r[:,j],s)-[0,slot,0]
            thumb.append(float(min(r[:,j,1,2])))
        gaps.append(round(1000*float(max(norm(gap))),3))
    palm_dist=None
    for j,(v,f,center,rad) in limbs.items():
        hand=14<=j<=29 or j>=37
        d=local[:,j]+mul(r[:,j],center)
        if not np.any((abs(d[:,0])<=rad+.033)&(abs(d[:,2])<=rad+.14)&(d[:,1]>-.155-rad)):continue
        vertices=local[:,j,None]+v@transpose(r[:,j])
        if name in defence and j==14:palm_dist=float((-vertices[:,:,0].max(1)-.024).min()*1000)
        for part,mask in pieces.items():
            if part=='handle' and hand:continue
            ix=collide(vertices,f,mask)
            if ix:contacts[BONES[j]+'/'+part]=[round(i/(8 if midpoint else 4),3) for i in ix]
    tip=o+m[:,:,1]*L
    edge=None
    if 'tick' in meta['event']:
        j=meta['event']['tick']*(2 if midpoint else 1)
        assert np.max(abs(tip[j]-meta['event']['trajectory'][meta['event']['tick']]))<1e-5
        u=(tip[min(j+1,len(t)-1)]-tip[max(0,j-1)])@m[j]
        edge=round(float(np.rad2deg(np.arctan2(abs(u[0]),abs(u[2])))),2)
    y=(W@m[:,1].T+o[:,1]).min()
    speed=float(np.max(norm(np.diff(tip,axis=0))/np.diff(t)))
    return dict(id=meta['id'],samples=len(t),gripMm=gaps,wristDeg=wrists,thumbMin=min(thumb),edgeDeg=edge,flatGapMm=palm_dist,
          floorMm=round(float(y*1000),2),bodyMm=round(float(skin_floor(q,p).min()*1000),2),tipSpeed=speed,contacts=contacts)

def main(midpoint):
    doc=load(OUT/'B'/(SLOT6+'.glb'))
    assert {a['extras']['id'] for a in doc['animations']}==set(bank)
    report={}
    for n in codes:
        s=report[n]=audit(n,midpoint)
        hits={k:(min(v),max(v)) for k,v in s['contacts'].items()}
        if midpoint or hits or (s['edgeDeg'] or 0)>3 or max(s['gripMm'])>1 or n in defence:print(n,s['gripMm'],s['floorMm'],s['bodyMm'],s['edgeDeg'],round(s['flatGapMm'] or 0,2),str(hits)[:140],flush=True)
    dest=WORK/('r6-validation.json' if midpoint else 'r6-screen.json')
    dest.write_text(json.dumps(dict(sha256=sha(OUT/'B'/(SLOT6+'.glb')),clips=report),indent=1),encoding='utf8')
    if midpoint:
        assert not any(v['contacts'] for v in report.values()),'Weapon intersections remain'
        assert max(max(v['gripMm']) for v in report.values())<1.5
        assert max(v['edgeDeg'] or 0 for v in report.values())<3
if __name__=='__main__':
    main('--dense' in sys.argv)


