"""Group abrupt native changes and report signed grip clearance at the pivot."""
from audit_ab import *
from report import csvout
from scipy.signal import butter,sosfiltfilt
def diagnostics():
    groups=[];grip=[];joint=[]
    filt=butter(3,12,btype='highpass',fs=120,output='sos')
    for s in STEMS:
        capture(s)
        data=json.loads((AB/(s+'.json')).read_bytes())
        rows,edges,keys,meta=tracks(s,'AB')
        with np.load(AB/(s+'-frames.npz')) as f:
            for id,(x,c) in [*rows.items(),*edges.items()]:
                edge=id in edges
                r=data['edges' if edge else 'AB'][id]
                hz=c.get('density',1)
                if c.get('swaps'):
                    q=world(matrix(dense(signfix(x[:,3:215].astype(float).reshape(-1,N,4)))))
                    a=f[id]
                    for i,k in enumerate(keys):
                        j=14 if side(k)==1 else 37
                        z=x[:,218+i*10:222+i*10].astype(float)
                        orient=transpose(q[:,j])@matrix(dense(signfix(z)))
                        mask=np.abs(orient[:,2,1])<.99995
                        g=a[mask,8+5*i:13+5*i]
                        grip.append(dict(stem=s,edge=id,hand=k,n=len(g),minDigits=int((g<=2).sum(1).min()),
                            thumbMax=g[:,0].max(),indexMax=g[:,1].max(),inset=g.min(),
                            worstTick=np.where(mask)[0][np.unravel_index(g.argmin(),g.shape)[0]]/(2*hz)))
                if edge:
                    if r['over14']==0:continue
                    d,e=c['depart'],c['resume']
                    a,b=rows[c['first']],rows[c['last']]
                    before=shifted(a[0][max(0,d-3):d],-np.array(a[1]['delta']) if c['mode']=='out' else np.zeros(3),keys)
                    after=shifted(b[0][e+1:e+4],np.array(c['delta']),keys)
                    raw=np.vstack([before,x[::hz],after]);start=len(before);depart=d
                else:
                    raw=x;start=0;depart=0
                raw=raw.astype(float)
                q=world(matrix(raw[:,3:215].reshape(-1,N,4)))
                p=fk(q,raw[:,:3]);arms=[13,14,36,37]
                v=p[:,arms];relative=(v-p[:,4,None])@q[:,4]
                if len(raw)>16:
                    hf=norm(sosfiltfilt(filt,relative,axis=0))*1000
                    joint.append(dict(stem=s,slot=id,edge=edge,rmsMM=np.sqrt((hf**2).mean()),maxMM=hf.max()))
                trace=1000*norm(np.diff(v,n=3,axis=0))
                ids=np.where(trace.max(1)>14)[0]
                assert len(ids)==r['over14'],(s,id,len(ids),r['over14'])
                if not len(ids):continue
                for seg in np.split(ids,np.where(np.diff(ids)>1)[0]+1):
                    n=seg[trace[seg].max(1).argmax()];j=trace[n].argmax()
                    w=np.diff(v[n:n+4,j],axis=0)*120
                    cosine=dot(unit(w[:-1]),unit(w[1:]))
                    groups.append(dict(stem=s,slot=id,edge=edge,first=seg[0]+1-start,last=seg[-1]+1-start,
                        peak=n+1-start,elapsed=(n+1-start+depart)/120,joint=BONES[arms[j]],jerkMM=trace[n,j],
                        minCos=cosine.min(),speedBefore=norm(w[0]),speedAfter=norm(w[-1])))
    csvout('impulses.csv',groups);csvout('pivot.csv',grip);csvout('chest.csv',joint)
    assert len(grip)==955
    print('pivot',sum(r['n'] for r in grip),min(r['minDigits'] for r in grip),min(r['inset'] for r in grip),max(r['thumbMax'] for r in grip),max(r['indexMax'] for r in grip))
    print('flags',len(groups),'including edges',sum(r['edge'] for r in groups))
    for row in groups:
        if not row['edge'] and ('spin' in row['slot'] or 'flurry' in row['slot'] or 'shield_charge' in row['slot']):
            print(row['slot'],row['first'],row['last'],row['joint'],row['minCos'])
if __name__=='__main__':diagnostics()
