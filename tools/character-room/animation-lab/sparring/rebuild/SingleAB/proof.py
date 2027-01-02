"""Opposed finger contacts and mounted tool orientation on serialized frames."""
from audit_ab import *
from audit_aa import tracks as prior
from report import csvout
from actions import PHASES
def contact_angles(p,q,j,o,m):
    parts=[]
    for f in range(5):
        v=np.concatenate([(vertices(i)@transpose(q[:,i])+(p[:,i]-o)[:,None])@m*1000
            for i in range(j+1+3*f,j+4+3*f)],1)
        a,y,b=v.transpose(2,0,1)
        outer=np.maximum(abs(a),abs(b))+.41421356237*np.minimum(abs(a),abs(b))
        g=np.maximum(outer-(15.7+(y+58.7)*2.9/122),np.maximum(-58.7-y,y-63.3))
        w=np.where((g<=2)&(abs(y)<58.7),np.exp(-g),0.)
        vec=np.column_stack([(a*w).sum(1),(b*w).sum(1)])
        parts.append(vec/np.maximum(np.linalg.norm(vec,axis=1,keepdims=True),1.e-8))
    a=np.stack(parts,1)
    hit=np.linalg.norm(a,axis=2)>.99
    cos=np.where(hit[:,:,None]&hit[:,None,:],a@transpose(a),1.).min((1,2))
    return np.degrees(np.arccos(cos.clip(-1,1))),hit.sum(1)
def check():
    out=[];mom=[]
    for s in STEMS:
        capture(s)
        for bank,reader in [('AA',prior),('AB',tracks)]:
            if s in STEMS[:2]:
                rows,edges,keys,meta=reader(s,bank)
                for id,(x,c) in [*rows.items(),*edges.items()]:
                    if id in edges and not c.get('swaps') and bank=='AA':continue
                    x=x.astype(float)
                    q=world(matrix(dense(signfix(x[:,3:215].reshape(len(x),N,4)))))
                    p=fk(q,dense(x[:,:3]))
                    for i,k in enumerate(keys):
                        j=14 if side(k)==1 else 37
                        v=x[:,215+10*i:225+10*i]
                        o=dense(v[:,:3]);m=matrix(dense(signfix(v[:,3:7])))
                        alpha,count=contact_angles(p,q,j,o,m)
                        changing=np.abs((transpose(q[:,j])@m)[:,2,1])<.99995
                        for motion,mask in [('pivot',changing),('hold',~changing)]:
                            if not mask.any():continue
                            a=alpha[mask]
                            out.append(dict(stem=s,bank=bank,slot=id,tool=k,motion=motion,n=len(a),under90=sum(a<90),
                               minDeg=a.min(),medianDeg=np.median(a),worstKey=np.flatnonzero(mask)[a.argmin()]/(2*c.get('density',1)),
                               minDigits=count[mask].min(),underTwo=sum(count[mask]<2)))
            if s=='dual':
                t,p,q,it,c=get('B',name(s,bank),'atk_flurry_loop')
                axis=q[:,4,:,1];z=q[:,4,:,2]
                rot=np.unwrap(np.arctan2(z[:,2],z[:,1]))
                mom.append(dict(stem=s,bank=bank,slot='atk_flurry_loop',minHorizontalX=axis[:,0].min(),
                     rotationDeg=np.degrees(np.ptp(rot)),advance=p[-1,1,2]-p[0,1,2]))
            if s in STEMS[-2:]:
                for id in [*PHASES,'atk_charged_spin']:
                    t,p,q,it,c=get('B',name(s,bank),id)
                    v,b=it.values();tick=c['event']['tick']
                    tip=b[:,:3]+.18*matrix(b[:,3:7])[:,:,2]
                    face=matrix(v[:,3:7])[:,2,1 if s=='sword_shield_guard' else 2]
                    z=get('B',name(s,'AA'),id)[1]
                    mom.append(dict(stem=s,bank=bank,slot=id,tick=tick,
                       pelvisForwardMPS=120*np.diff(p[:,1,2])[tick-1],
                       shieldMPS=120*norm(np.diff(tip,axis=0))[tick-1],toolFacing=face[tick],minFacing=face.min(),
                       rimOffsetXmm=1000*(b[tick,0]-v[tick,0]-.276),
                       maxPelvisOffsetMM=1000*norm(p[:,1]-z[:,1]).max()))
            print(s,bank,flush=True)
    csvout('contact.csv',out);csvout('momentum.csv',mom)
    for bank in ['AA','AB']:
        for state in ['pivot','hold']:
            r=[x for x in out if x['bank']==bank and x['motion']==state]
            print(bank,state,len(r),min(x['minDeg'] for x in r),sum(x['under90'] for x in r),sum(x['n'] for x in r),sum(x['underTwo'] for x in r))
if __name__=='__main__':check()
