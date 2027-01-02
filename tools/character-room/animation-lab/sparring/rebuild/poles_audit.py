"""Reopen 828C controls, A and B. Check local GLB interpolation, surfaces and branch clocks."""
from poles_refine import *
from sweep_audit import intersects
from collections import defaultdict
from urllib.request import urlopen

def mesh(w):
    geom=PROPS[w.key]
    faces=np.frombuffer(base64.b64decode(geom['index']),'<u4').reshape(-1,3)
    weapon=w.vertices[faces]
    radius=norm(weapon[:,:,[0,2]]).max(1)
    # Keep both caps, decoration, head and flag. Split the shaft only to classify palm contact.
    shaft=(radius<=w.radius+.009)
    groups=[]
    for mask,label in [(shaft,'shaft'),(~shaft,'head')]:
        if not mask.any():continue
        G=weapon[mask]
        # AABB buckets in weapon space reduce the cost of the exact edge tests.
        bins=np.floor(G.mean(1)/[.25,.28,.18]).astype(int)
        _,ix=np.unique(bins,axis=0,return_inverse=True)
        for b in np.unique(ix):
            t=G[ix==b];l=t.min(1);h=t.max(1)
            groups.append((t,l,h,l.min(0),h.max(0),label))
    return groups

def contacts(parts,p,q,o,m):
    # Mannequin skin uses one rigid bone per triangle. Exclude only hands against the shaft.
    local=transpose(m)[:,None];pos=mul(local,p-o[:,None]);rot=local@q
    findings=defaultdict(set)
    for j,(vertices,faces,center,radius) in limbs.items():
        d=pos[:,j]+mul(rot[:,j],center)
        hand=14<=j<=29 or j>=37
        for B,lo,hi,L,H,label in parts:
            if hand and label=='shaft':continue
            mask=((d>=L-radius)&(d<=H+radius)).all(1)
            if not mask.any():continue
            ii=np.flatnonzero(mask)
            v=pos[ii,j,None]+vertices@transpose(rot[ii,j])
            viable=((v.min(1)<=H)&(v.max(1)>=L)).all(1)
            for part in range(0,int(viable.sum()),18):
                idx=np.flatnonzero(viable)[part:part+18]
                A=v[idx][:,faces];a=A.min(2);b=A.max(2)
                r,f=np.where(((a<=H)&(b>=L)).all(2))
                if not len(r):continue
                u,z=np.where(((a[r,f,None]<=hi)&(b[r,f,None]>=lo)).all(2))
                if not len(u):continue
                x,y=A[r[u],f[u]],B[z]
                for first,second in ((x,y),(y,x)):
                    hit,_=intersects(first,second)
                    if len(hit):findings[BONES[j]+'/'+label].update(ii[idx[r[u[hit]]]].tolist())
    return findings

def footprint(p,q):
    result=[]
    for i in feet:
        v=shoe(p,q,i);gap=v[:,:,1].min(1)
        ix=v[:-1,:,1].argmin(1)
        mask=np.maximum(gap[1:],gap[:-1])<=.012
        result.append((v,mask,ix,gap))
    return result

def slip(measured,ref):
    vals={}
    for name,(v,mask,ix,gap),(_,fixed,anchor,_) in zip(['left','right'],measured,ref):
        actual=norm(slips(v,ix))*mask*1000
        prior=norm(slips(v,anchor))*fixed*1000
        vals[name]=dict(actualMm=actual.sum(),fixedMm=prior.sum(),peakMm=actual.max(),
                        peakAt=int(actual.argmax()),added=int((mask&~fixed).sum()),lost=int((fixed&~mask).sum()),
                        soleMinMm=gap.min()*1000,stanceIntervals=int(mask.sum()))
    return vals

def screen(w,parts,stage,k,ref=None):
    time,p,q,it,e=get('B',named(w.stem,stage),k)
    a=it[w.key]
    assert np.allclose(a[:,7:],1)
    time,p,q,o,m,e=sample_glb(time,p,q,{key:a},e,True)
    x=(p[:,1],q,o,m)
    f=footprint(p,q)
    hit=contacts(parts,p,q,o,m)
    union=set().union(*hit.values())
    st=grips(x,w)
    errors=norm(st[:,:,[0,2]])*1000
    finger=[];elbowDeg=[];wrist=[];thumb=[]
    for j,s in HANDS:
        wrist.append(float(section(unit(p[:,j]-p[:,j-1]),s*q[:,j,:,0]).max()))
        arm=unit(p[:,j]-p[:,j-2]);v=p[:,j-1]-p[:,j-2]
        pole=unit(v-dot(v,arm)[:,None]*arm)
        elbowDeg.append(float(section(pole[1:],pole[:-1]).max()))
        thumb.append(float(dot(m[:,:,1],q[:,j,:,2]).min()))
        local=mul(transpose(m)[:,None],p[:,j+3:j+16:3]-o[:,None])
        finger.append(float(norm(local[:,:,[0,2]]).max()*1000))
    row=dict(id=e['id'],samples=len(time),hz=60 if stage=='0' else 240,
             shoes=slip(f,ref if ref is not None else f),minWeaponMm=float(w.floor(x).min()*1000),
             minBodyMm=float(skin_floor(q,p).min()*1000),nativeGripMm=float(errors[::2].max()),
             midGripMm=float(errors[1::2].max()),worstGripTick=float(errors.max(1).argmax()/2),
             wristDeg=wrist,thumbDot=thumb,elbowStepDeg=elbowDeg,fingerJointRadiusMm=finger,
             crossingSamples=len(union),nativeCrossings=sum(i%2==0 for i in union),
             contacts={name:ranges9(np.isin(np.arange(len(p)),sorted(v))).tolist() for name,v in hit.items()})
    if e['event']:
        j=e['event']['tick']*2;side=e['event']['face']
        tip=w.tip(x,side)
        vel=np.gradient(tip,time,axis=0)
        rel=mul(transpose(q[:,1]),tip-p[:,1])
        transverse=vel-dot(vel,m[:,:,1])[:,None]*m[:,:,1]
        row['impact']=dict(tick=j//2,worldSpeed=norm(vel[j]),hipSpeed=norm(np.gradient(rel,time,axis=0)[j]),
             peakSpeed=norm(vel).max(),reach=tip[j,2],faceDot=float(dot(unit(transverse[j]),m[j,:,2]*side)) if w.work[2] else None)
    if 'jump' in e['route'] and not e['transition']:
        y=np.stack([foot[3] for foot in f],1)
        row['flightTicks']=(ranges9(y.min(1)>.012)/2).tolist()
        if stage=='B':
            row['landing']=dict(soleAt172Mm=(y[344]*1000).tolist(),hipAt172Mm=p[344,1,1]*1000,hipAt191Mm=p[382,1,1]*1000)
    if e.get('swingFirst'):
        g=p[:,e['swingFirst']];line=(g-p[:,41-e['swingFirst']])*Z
        mass=shift_load(x,w)
        balance=dot((mass-p[:,41-e['swingFirst']]),line)/np.maximum(.001,dot(line,line))
        row['loadProjection']=[float(balance[int((len(balance)-1)*u)]) for u in (.14,.565)]
    return row,f,part(x,slice(None,None,2)),e

def gap(a,b,delta):
    return float(max(np.max(np.abs(x-y-(delta if i in (0,2) else 0))) for i,(x,y) in enumerate(zip(a,b))))

def audit_bank(stem,quick=False):
    w=Weapon(stem);parts=mesh(w)
    hashes={stage:sha(path(stem,stage)) for stage in ('0','A','B')}
    for stage,digest in hashes.items():
        with urlopen('http://127.0.0.1:19831/B/'+path(stem,stage).name,timeout=25) as response:
            assert hashlib.sha256(response.read()).hexdigest()==digest
        d=load(path(stem,stage))
        assert d['asset']['extras']['stem']==stem and d['asset']['extras']['pins']==rig.BANK['pins']
        if stage=='B':assert d['asset']['extras']['motionParent']==hashes['A']
        if stage=='A':assert d['asset']['extras']['motionParent']==hashes['0']
    # Verify the mesh, bind and ownership used by the narrow phase against the exported accessors.
    for stage in hashes:
        doc,b,offset=filedata('B',named(stem,stage))
        def arr(i):
            a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
            return np.frombuffer(b,{5126:'<f4',5123:'<u2'}[a['componentType']],offset=offset+v['byteOffset'],
                count=v['byteLength']//(4 if a['componentType']==5126 else 2))
        body,tool=[m['primitives'][0] for m in doc['meshes']]
        for field in ('POSITION','JOINTS_0','WEIGHTS_0'):assert np.allclose(arr(body['attributes'][field]),BODY[field].ravel())
        assert np.array_equal(arr(body['indices']),INDEX.ravel())
        assert np.array_equal(arr(tool['attributes']['POSITION']),w.vertices.ravel())
        assert np.array_equal(arr(tool['indices']),np.frombuffer(base64.b64decode(PROPS[w.key]['index']),'<u4'))
        assert np.allclose(arr(doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1),np.linalg.inv(BIND))
    data={};links={};public={};seams=[];gaps=[];legs={}
    report=dict(stem=stem,hashes=hashes,public=data,transitions=links,assumptions=w.physics,excluded=w.skip)
    for n,k in enumerate(w.rows):
        slot=w.slot(k)
        data[k]={}
        fixed=None
        for stage in ('0','A','B'):
            row,f,x,e=screen(w,parts,stage,slot,fixed)
            data[k][stage]=row
            if stage=='A':fixed=f
            if stage=='B':public[slot]=x
        if n%8==0:print(stem,k,'checked',n+1,flush=True)
    root=d['asset']['extras']
    meta={a['name']:a['extras'] for a in d['animations']}
    for k in public:
        x=public[k];e=meta[k]
        for port,tick in [(e['start'],0),(e['end'],-1)]:
            base=public[w.slot(PORTS[port])]
            error=gap(part(x,tick),part(base,0),(x[0][tick]-base[0][0])*Z)
            seams.append((error,k,port))
        if 'entry' in e:
            id,offset,length=e['entry'];n=length*4+1
            ref=public[next(a for a,c in meta.items() if c['id']==id)]
            gaps.append((gap(part(x,slice(0,n)),part(ref,slice(offset*4,offset*4+n)),0),k))
    for k,e in meta.items():
        if not e['transition']:continue
        row,_,x,e=screen(w,parts,'B',k)
        links[k]=row
        if e.get('combo'):
            a=public[e['attack']];b=public[e['target']]
            i=e['depart'];j=e['resume']
            assert i>meta[e['attack']]['event']['tick'] and j<meta[e['target']]['event']['tick']
            before=part(a,slice(i,i+2));after=part(b,slice(j-1,j+1))
            error=max(gap(part(x,slice(0,2)),before,0),gap(part(x,slice(-2,None)),after,e['delta']))
            row.update(depart=i,resume=j,delta=e['delta'],seam=error)
        else:
            a=public[w.slot(PORTS[e['start']])];b=public[w.slot(PORTS[e['end']])]
            error=max(gap(part(x,0),part(a,0),0),gap(part(x,-1),part(b,0),e['delta']))
        seams.append((error,k,'join'))
        if len(links)%30==0:print(stem,'checked',len(links),'transfers',flush=True)
    report.update(worstSeam=max(seams),prefixErrors=gaps,orders=len(w.attacks)**2,linkCount=sum(bool(e.get('combo')) for e in meta.values()))
    dump(WORKP/(stem+'-audit.json'),report)
    assert max(seams)[0]<.00001 and max(gaps)[0]<.00001,(max(seams),max(gaps))
    print(stem,'audited',len(public),len(links),max(seams),flush=True)
if __name__=='__main__':audit_bank(sys.argv[1])

