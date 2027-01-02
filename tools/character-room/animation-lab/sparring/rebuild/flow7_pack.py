"""Verify world-space boundaries on GLB readback, then publish both banks and the receipts."""
from flow7_check import *
import csv,zipfile
loops7=WORK/'greatsword-R7-loops.glb'

def report7():
    data={k:read7(k,False) for k in [*public,*links]}
    pairs={};cross={}
    paths=load(DEST7)['asset']['extras']['transitions']
    assert paths==plans
    def seam(a,b):
        assert states(a)[1]==states(b)[0]
        _,p,q,o,m,e=data[a]
        _,s,r,y,z,f=data[b]
        delta=np.array(e['delta'])
        gap=max(np.max(norm(p[-1,1:]-s[0,1:]-delta)),norm(o[-1]-y[0]-delta))
        angle=max(abs(q[-1]-r[0]).max(),abs(m[-1]-z[0]).max())
        v,u=[np.diff(c+L*d[:,:,1],axis=0)[0]*HZ for c,d in [(o[-2:],m[-2:]),(y[:2],z[:2])]]
        spin=norm(omega(m[-2:])[0]-omega(z[:2])[0])
        body=np.max(norm((p[-1,1:]-p[-2,1:]-s[1,1:]+s[0,1:])*HZ))
        # A turn's incoming and outgoing chords point in different directions.
        # Transport the two secants to the shared instant to compare tangent vectors.
        tangent=norm(R.from_rotvec(omega(m[-2:])[0]/(2*HZ)).apply(v)-R.from_rotvec(-omega(z[:2])[0]/(2*HZ)).apply(u))
        return dict(tangentDelta=tangent,gapMm=gap*1000,matrixDelta=angle,speedDelta=abs(norm(v)-norm(u)),vectorDelta=norm(v-u),angularDelta=np.degrees(spin),bodyDelta=body)
    for a in public:
        for b in public:
            steps=chain(route(a)[1],route(b)[0])
            seq=[a]+steps+[b]
            pairs[a+'>'+b]=steps
            for j,k in zip(seq,seq[1:]):
                if (j,k) not in cross:cross[j,k]=seam(j,k)
    worst={}
    for metric in next(iter(cross.values())):
        ab=max(cross,key=lambda k:cross[k][metric])
        worst[metric]=float(cross[ab][metric])
        print(metric,ab,worst[metric])
    print(len(pairs),'routes',len(cross),'distinct seams')
    return dict(sha256=sha(DEST7),motion=model,plans=pairs,seams=len(cross),maximum=worst),data

def pack7():
    r,data=report7()
    m=r['maximum']
    assert len(r['plans'])==1600 and m['gapMm']<.01 and m['matrixDelta']<1e-5
    assert m['tangentDelta']<.05 and m['speedDelta']<.05 and m['angularDelta']<1 and m['vectorDelta']<.8 and m['bodyDelta']<.20
    player,screening,limbs=[json.loads((WORK/f'r7-{k}.json').read_bytes()) for k in ['player','validation','limbs']]
    assert player['sha256']==screening['sha256']==limbs['sha256']==sha(DEST7)
    assert set(player['ids'])==set(bank) and player['duel']['sha']==sha(DEST7)
    assert player['duel']['peak']<1e-5 and player['peak']<1e-5
    assert set(screening['clips'])==set(limbs['clips'])==set(data)
    assert not any(limbs['clips'].values())
    checks=list(screening['clips'].values())
    assert all(not a['contacts'] and min(a['floorMm'],a['bodyMm'])>=0 and max(v or 0 for v in a['gripMm'])<1.5 and max(a['wristDeg'])<90 and (a['edgeDeg'] or 0)<3 for a in checks)
    print('Samples',sum(a['samples'] for a in checks),'peak grip mm',max(v or 0 for a in checks for v in a['gripMm']),'edge',max(a['edgeDeg'] or 0 for a in checks))
    r['loopsSha256']=sha(loops7)
    r['verifiedLoops']=0
    assert {a['name'] for a in load(loops7)['animations']}==set(bank)
    path=WORK/'r7-catalog.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['ID','名稱','起勢','落勢','R6 秒數','R7 主動作秒數','回到起勢秒數（含轉換）','斬點秒數','R6 末速 m/s','R7 末速 m/s','自循環所需段落','比較網址'])
        for k in public:
            t,p,q,o,m,e=data[k]
            u,x,y,z,w,c=sample_glb(*get(str(WORK),loops7.stem,codes[k]),False)
            delta=np.array(c['delta'])
            assert max(abs(x[-1,1:]-x[0,1:]-delta).max(),abs(y[-1]-y[0]).max(),abs(w[-1]-w[0]).max(),abs(z[-1]-z[0]-delta).max())<.00001,k
            n0=0;offset=np.zeros(3)
            for step in c['segments']:
                ts,ps,qs,os,ms,info=data[step]
                ix=slice(n0,n0+len(ts))
                assert max(abs(x[ix,1:]-ps[:,1:]-offset).max(),abs(y[ix]-qs).max(),abs(z[ix]-os-offset).max(),abs(w[ix]-ms).max())<.00001,k
                n0+=len(ts)-1;offset+=info['delta']
            assert n0==len(u)-1
            r['verifiedLoops']+=1
            b=source(k)
            speed=lambda v:round(float(norm(v[-1]-v[-2])*HZ),4)
            assert e['event'].get('tick')==get('B',SLOT6,role(k))[4]['event'].get('tick')
            out.writerow([codes[k],e['label'],labels7[e['start']],labels7[e['end']],round((size(b)-1)/HZ,4),round(t[-1],4),round(u[-1],4),e['event'].get('at',''),speed(tip(b)),speed(o+L*m[:,:,1]),' → '.join(c['segments'][1:]),'http://127.0.0.1:19831/compare?weapon=sword_2h&view=flow&role='+k])
    receipt=WORK/'r7-seams.json'
    receipt.write_text(json.dumps(r,indent=1),encoding='utf8')
    dest=WORK/'greatsword-R7.zip'
    with zipfile.ZipFile(dest.with_suffix('.partial'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for p in [DEST7,loops7,path,receipt,Path(__file__).with_name('flow7.md'),*[WORK/f'r7-{k}.json' for k in ['player','validation','limbs']]]:z.write(p,p.name)
    with zipfile.ZipFile(dest.with_suffix('.partial')) as archive:assert archive.testzip() is None
    dest.with_suffix('.partial').replace(dest)
    print('Verified',r['verifiedLoops'],'ID loops',dest.name,sha(dest))
if __name__=='__main__':pack7()

