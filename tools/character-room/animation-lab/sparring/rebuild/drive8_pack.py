"""Export ready-to-play attack strings and validate the delivery against live playback."""
from drive8_check import *
import csv,zipfile
examples={
 'Crosscut':['sweep','sweep_r','front'],
 'Pursuit':['sweep_r','dash','sweep_r','sweep_l'],
 'Breaker':['front','rise','sweep_r','front'],
 'TurningCut':['sweep_r','whirlwind_start','whirlwind_loop','whirlwind_finish','sweep_l'],
 'Vault':['roll','sweep_r','jump','front'],
 'LowReturn':['sneak_rise','sweep_l','roll_backward','dash']
}
address='http://127.0.0.1:19831/compare?weapon=sword_2h&view=drive&repeat=0&role='
demo=WORK/'greatsword-R8-combos.glb'
def timeline(sequence):
    # All segments share one key at each join, including root travel.
    parts=[];events=[];start=0;offset=np.zeros(3);tick=0
    def add(x):
        nonlocal tick
        x=move(x,offset)
        if parts:
            assert max(np.max(abs(v[-1]-w[0])) for v,w in zip(parts[-1],x))<1e-5
            x=part(x,slice(1,None))
        parts.append(x);tick+=size(x)-(len(parts)==1)
    for i,k in enumerate(sequence):
        end=sequence[i+1] if i+1<len(sequence) else None
        events.append(dict(id=codes[k],tick=tick+event8(k)-start))
        if end is not None and route(k)[1]!='spin':
            t,p,q,o,m,meta=read8(link8(k,end),False)
            add(part(raw(k),slice(start,meta['depart']+1)))
            add((p[:,1],q,o,m))
            offset+=meta['delta'];start=meta['resume']
        else:
            add(part(raw(k),slice(start,None)))
            offset+=raw(k)[0][-1]*Z
            start=0
            if end:assert route(k)[1]==route(end)[0]=='spin'
    return cat(*parts),events

def samples8():
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    doc.doc['asset']['extras']=dict(props=[key],source=sha(DEST8),revision=8)
    for name,items in examples.items():
        seq=['atk_'+j for j in items]
        x,events=timeline(seq);h,q,o,m=x
        t=np.arange(len(h))/HZ
        prop={};emit(prop,key,o,m)
        info=dict(orderedIds=[codes[k] for k in seq],events=events,duration=float(t[-1]),frames=len(t),delta=((h[-1]-h[0])*Z).tolist())
        doc.take('R8_'+name,t,(points(x),q),prop,info)
    tmp=demo.with_suffix('.partial');doc.save(tmp);tmp.replace(demo)
    for name,items in examples.items():
        x,events=timeline(['atk_'+j for j in items])
        t,p,q,o,m,e=sample_glb(*get(str(WORK),demo.stem,'R8_'+name),False)
        assert e['events']==events
        assert max(np.max(abs(v-w)) for v,w in zip(x,(p[:,1],q,o,m)))<1e-5
        print(name,len(t),round(float(t[-1]),3))

def pack8():
    check=json.loads((WORK/'r8-validation.json').read_bytes())
    web=json.loads((WORK/'r8-player.json').read_bytes())
    assert check['sha256']==web['sha256']==web['duel']['sha']==sha(DEST8)
    assert web['pairs']==361 and len(web['ids'])==40
    report=check['links']
    assert len(report)==289
    catalog=WORK/'r8-links.csv'
    with catalog.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['前招','接招','轉接段','前招分支幀','後招進入幀','轉接秒數','R7 斬點間隔 s','R8 斬點間隔 s','慢於 0.5 m/s 最長連續幀數','握點差 mm','腳底最低點最大離地 mm','比較網址'])
        for l in exits:
            for r in entries:
                k=link8(l,r);row=report[k]
                assert not row['contacts'] and not row['limbs'] and min(row['bodyMm'],row['floorMm'])>=0,(k,row)
                assert max(row['wristDeg'])<90 and max(row['gripMm'])<=1.5 and row['slowFrames']<8,(k,row)
                assert row['sole'][0]<.018,(k,row['sole'])
                out.writerow([codes[l],codes[r],k,row['depart'],row['resume'],round(row['duration'],4),round(row['before'],4),round(row['after'],4),row['slowFrames'],max(row['gripMm']),round(1000*row['sole'][0],2),address+l+'&queue='+r])
    samples8()
    rows=list(report.values())
    print('Intervals',*[round(float(np.median([row[k] for row in rows])),4) for k in ['before','after']])
    print('Samples',sum(row['samples'] for row in rows),'Slow frames',max(row['slowFrames'] for row in rows),'Sole mm',1000*max(row['sole'][0] for row in rows),'Grip mm',max(max(row['gripMm']) for row in rows))
    dest=WORK/'greatsword-R8.zip';tmp=dest.with_suffix('.partial')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for p in [demo,DEST8,catalog,WORK/'r8-validation.json',WORK/'r8-player.json',Path(__file__).with_name('drive8.md')]:
            z.write(p,p.name)
    with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
    tmp.replace(dest)
    print(dest.name,sha(dest))
if __name__=='__main__':pack8()

