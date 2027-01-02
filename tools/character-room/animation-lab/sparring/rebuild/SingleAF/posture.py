"""Check the user's AD pose control at the exported sample times and midpoints."""
from audit_af import *
from report import csvout
from balance import barycenter

def pose(row,keys):
    x=row[0].astype(float)
    q=world(matrix(dense(signfix(x[:,3:215].reshape(-1,N,4)))))
    p=fk(q,dense(x[:,:3]))
    items={k:np.c_[dense(x[:,i:i+3]),unitq(dense(signfix(x[:,i+3:i+7]))),dense(x[:,i+7:i+10])]
           for i,k in zip(range(215,x.shape[1],10),keys)}
    return p,q,items

def run():
    props=[];roll=[]
    for s in STEMS:
        capture(s)
        clips={}
        for tag in ('AD','AE','AF'):
            clips[tag],_,keys,_=tracks(s,tag)
        slot='atk_spin' if s=='dual' else 'atk_charged_spin'
        p0,q0,it0=pose(clips['AD'][slot],keys)
        for b in ('AE','AF'):
            p,q,it=pose(clips[b][slot],keys)
            static=np.r_[1:11,30:34]
            for k,v in it.items():
                if 'shield' in k:
                    assert np.max(abs(v-it0[k]))<.0001
                    continue
                def point(v):
                    a=matrix(v[:,3:7])[:,:,1]
                    return v[:,1]+a[:,1]*length(k),np.degrees(np.arcsin(a[:,1].clip(-1,1)))
                y,alpha=point(v);original,angle=point(it0[k])
                j=14 if side(k)==1 else 37
                r=dict(bank=b,stem=s,tool=k,keys=len(y),maxCoreMM=1000*norm(p[:,static]-p0[:,static]).max(),
                       coreRotationError=abs(q[:,static]-q0[:,static]).max(),
                       heightKeyMM=1000*abs(y-original)[::2].max(),heightHalfMM=1000*abs(y-original).max(),
                       pitchDeg=abs(alpha-angle).max(),gripHeightMM=1000*abs(v[:,1]-it0[k][:,1]).max(),
                       elbowHeightMM=1000*abs(p[:,j-1,1]-p0[:,j-1,1]).max())
                props.append(r)
                if b=='AF':print(s,k[:12],np.round(list(r.values())[4:],5))
        if s!='dual':continue
        for b in ('AD','AE','AF'):
            p,q,it=pose(clips[b]['atk_flurry_loop'],keys)
            tilt=np.degrees(np.arccos(q[:,4,0,1].clip(-1,1)))
            axis=q[:,4,:,1]
            def excursion(i):
                return np.ptp(np.degrees(np.arccos(dot(unit(p[:,i-1]-p[:,i]),unit(p[:,i+1]-p[:,i])).clip(-1,1))))
            err=[]
            for w in ('start','loop','finish'):
                action='atk_flurry_'+w
                old,_,i0=pose(clips['AD'][action],keys)
                new,_,i1=pose(clips[b][action],keys)
                err.append(1000*norm(barycenter(old,i0)-barycenter(new,i1)).max())
            roll.append(dict(bank=b,minTilt=tilt.min(),maxTilt=tilt.max(),rmsTilt=np.mean(tilt**2)**.5,
                pathDeg=np.degrees(np.arccos(dot(axis[1:],axis[:-1]).clip(-1,1))).sum(),
                kneeL=excursion(8),kneeR=excursion(31),elbowL=excursion(13),elbowR=excursion(36),
                maxCenterMM=max(err)))
            print(b,np.round(list(roll[-1].values())[1:],3))
    csvout('pose-control.csv',props);csvout('balance-control.csv',roll)
if __name__=='__main__':run()
