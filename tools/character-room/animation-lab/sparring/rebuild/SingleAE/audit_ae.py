"""Reconstruct glTF local keys and midpoint FK from published bytes."""
from base_ae import *
from refine_w import shoes
from urllib.request import urlopen
from itertools import product
def dense(x):
    a=np.empty((2*len(x)-1,*x.shape[1:]))
    a[::2]=x;a[1::2]=(x[1:]+x[:-1])*.5
    return a
def tracks(s,b):
    f=pathq(s,b)
    assert urlopen('http://127.0.0.1:19831/B/'+f.name).read()==f.read_bytes()
    d,blob,off=filedata('B',name(s,b));meta=d['asset']['extras'];keys=meta['props']
    def arr(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
        return np.frombuffer(blob,'<f4',v['byteLength']//4,off+v['byteOffset']).reshape(a['count'],-1)
    rows={}
    for a in d['animations']:
        c=a['extras'];n=c['frames'];v={}
        for ch in a['channels']:
            sampler=a['samplers'][ch['sampler']];i=ch['target']['node'];k=ch['target']['path']
            x=arr(sampler['output'])
            assert len(x) in [1,n] and np.allclose(arr(sampler['input']).ravel(),np.arange(len(x))/120)
            if i<N and i!=1 and k=='translation':assert np.allclose(x,LOCAL[i,:3,3],atol=.000002)
            v[i,k]=np.broadcast_to(x,(n,x.shape[1]))
        rows[a['name']]=(np.column_stack([v[1,'translation'],*[v[i,'rotation'] for i in range(N)],*[v[i,k] for i in range(54,54+len(keys)) for k in ('translation','rotation','scale')]]),c)
    edges={}
    if b=='AE':
        assert meta['parent']==sha(pathq(s,'AD'))
        view=d['bufferViews'][meta['edgeView']]
        for id,c in meta['edges'].items():
            cols=215+10*len(keys)
            edges[id]=(np.frombuffer(blob,'<f4',cols*(1+(c['frames']-1)*c['density']),off+view['byteOffset']+4*c['offset']).reshape(-1,cols),c)
    return rows,edges,keys,meta
def hand_distance(p,q,j,o,m):
    # Signed maximum facet distance for the actual eight-sided handle section.
    out=[]
    for finger in range(5):
        scores=[]
        for ix in range(j+1+3*finger,j+4+3*finger):
            x=(vertices(ix)@transpose(q[:,ix])+(p[:,ix]-o)[:,None])@m*1000
            a,y,b=x.transpose(2,0,1)
            outer=np.maximum(abs(a),abs(b))+.41421356237*np.minimum(abs(a),abs(b))
            g=np.maximum(outer-(15.7+(y+58.7)*2.9/122),np.maximum(-58.7-y,y-63.3))
            scores.append(g.min(1))
        out.append(np.minimum.reduce(scores))
    return np.array(out).T
def evaluate(x,keys,b,c):
    x=x.astype(float);n=len(x)
    assert np.isfinite(x).all()
    l=matrix(dense(signfix(x[:,3:215].reshape(n,N,4))))
    q=world(l);p=fk(q,dense(x[:,:3]));n=len(q)
    arms=[13,14,36,37]
    a=l[:,arms];rel=a[2:]@transpose(a[:-2])
    angle=np.rad2deg(np.arccos(np.clip((np.trace(rel,axis1=2,axis2=3)-1)/2,-1,1)))
    jerk=1000*norm(np.diff(p[::2,arms],n=3,axis=0))
    fields=[np.pad(angle,((1,1),(0,0)))]
    row=dict(samples=n,elbow=float(angle[:,::2].max()),wrist=float(angle[:,1::2].max()),jerk=float(jerk.max()),jerkAt=int(jerk.max(1).argmax()+1),over14=int((jerk.max(1)>14).sum()),grip=0,slide=0,peakSlide=0,cross=0)
    for j in (9,32):
        y,step=shoes(p,q,j)
        on=(y[1:]<.012)&(y[:-1]<.012)
        slip=1000*norm(step[:,[0,2]])*on
        row['slide']+=float(slip.sum());row['peakSlide']=max(row['peakSlide'],float(slip.max()))
        row['floorMM']=min(row.get('floorMM',1e6),float(y.min()*1000))
        fields.append(np.c_[y*1000,np.r_[0,slip]])
    boxes=[];vis=[];digits=[]
    for i,k in enumerate(keys):
        v=x[:,215+10*i:225+10*i]
        o=dense(v[:,:3]);m=matrix(dense(signfix(v[:,3:7])));visible=dense(v[:,7])>.01
        sign=side(k);j=14 if sign==1 else 37
        target=seat(sign,k) if b in ('AD','AE') else [sign*.052,-.026,0]
        delta=norm(p[:,j]+mul(q[:,j],target)-o)*1000
        row['grip']=max(row['grip'],float(delta[visible].max(initial=0)))
        boxes.append(list(contact.bounds(k,o,m)));vis.append(visible)
        if dagger(k):
            gaps=hand_distance(p,q,j,o,m);digits.append(gaps);fields.append(gaps)
        if c.get('event',{}).get('key')==k:
            tip=o+(.18*m[:,:,2] if 'shield' in k else length(k)*m[:,:,1]);tick=c['event']['tick']*2
            assert np.allclose(tip[::2],c['event']['trajectory'],atol=2e-6)
            row.update(tick=tick//2,reach=float(tip[tick,2]),speed=float(norm(np.diff(tip[::2],axis=0)).max()*120),arc=float(norm(np.diff(tip,axis=0)).sum()),extent=float(norm(np.ptp(tip,axis=0))))
    if digits:
        g=np.concatenate(digits)
        row.update(pinchGap=float(g[:,:2].max()),inset=float(g.min()),lost=int((g[:,:2].max(1)>2).sum()),fingerFrames=len(g))
    if len(keys)==2:
        cross=contact.check(*boxes)&vis[0]&vis[1];row['cross']=int(cross.sum());row['firstCross']=int(cross.argmax())/2
    return row,np.column_stack(fields).astype('<f4')
def shifted(x,d,keys):
    y=x.copy()
    for i in [0]+[215+10*i for i in range(len(keys))]:y[:,i:i+3]+=d
    return y
def audit(s):
    capture(s)
    result={};frames={}
    for b in ('AD','AE'):
        rows,edges,keys,meta=tracks(s,b)
        result[b]={}
        for id,(x,c) in rows.items():
            row,frames[b+'_'+id]=evaluate(x,keys,b,c)
            result[b][id]=row
        print('reopened',s,b,len(rows),flush=True)
    result['edges']={};result['sha']=sha(pathq(s,'AE'))
    for id,(x,c) in edges.items():
        A,a=rows[c['first']];B,z=rows[c['last']]
        d=c['depart'];r=c['resume']
        before=shifted(A[max(0,d-3):d+1],-np.array(a['delta']) if c['mode']=='out' else np.zeros(3),keys)
        after=shifted(B[r:r+4],np.array(c['delta']),keys)
        # Compare translation and rotation, allowing quaternion antipodes.
        for source,target in [(before[-1],x[0]),(after[0],x[-1])]:
            assert np.allclose(source[:3],target[:3],atol=1e-5)
            assert np.allclose(abs((source[3:215]*target[3:215]).reshape(-1,4).sum(1)),1,atol=1e-5),id
            for i in range(len(keys)):
                k=215+i*10
                if source[k+7]>.01:
                    assert np.allclose(source[k:k+3],target[k:k+3],atol=.00001),(s,id,source[k:k+3],target[k:k+3])
                    assert abs(source[k+3:k+7]@target[k+3:k+7])>.99999
        row,frames[id]=evaluate(x,keys,'AE',c)
        samples=np.vstack([before[:-1],x[::c['density']],after[1:]])
        qi=world(matrix(samples[:,3:215].reshape(-1,N,4)))
        pos=fk(qi,samples[:,:3])
        jerk=norm(np.diff(pos[:,[13,14,36,37]],n=3,axis=0))*1000
        row.update(jerk=float(jerk.max()),jerkAt=int(jerk.max(1).argmax()+1),over14=int((jerk.max(1)>14).sum()))
        result['edges'][id]={**row,**c}
    paths=[]
    for i,j in product(rows,repeat=2):
        a=rows[i][1];z=rows[j][1]
        early=bool(z['event'] and (a['event'] or i in ['guard','evade','block','parry']))
        cut=meta['combinations'].get(i,{}).get(j)
        assert bool(cut)==early and (not early or cut in edges)
        full=meta['transitions'][i][j]
        assert all(k in edges for k in full)
        f,g=[edges[k][1] for k in full]
        assert f['first']==i and f['last']==g['first'] and g['last']==j
        assert not f['swaps'] and a['hold']==rows[f['last']][1]['hold']
        assert bool(g['swaps'])==(a['hold']!=z['hold'])
        if early:assert bool(edges[cut][1]['swaps'])==(a['hold']!=z['hold'])
        paths.append([i,j,cut,*full])
    result['paths']=paths
    np.savez_compressed(AE/(s+'-frames.npz'),**frames)
    dump(AE/(s+'.json'),result)
    print('routes',s,len(paths),len(edges),'cross',sum(r['cross'] for r in result['edges'].values()),flush=True)
if __name__=='__main__':audit(sys.argv[1])
