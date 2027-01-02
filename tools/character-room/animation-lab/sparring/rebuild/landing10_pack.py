"""Export ready-to-play attack strings and validate the delivery against live playback."""
from landing10_check import *
import csv,zipfile
examples={
 'JumpReturn':['jump','jump_right','sweep_r'],
 'CrossLanding':['jump_left','jump_backward','dash','jump'],
 'SpinToLeft':['whirlwind_start','whirlwind_loop','whirlwind_finish','sweep_l'],
 'Crosscut':['sweep','sweep_r','front'],
 'Pursuit':['sweep_r','dash','sweep_r','sweep_l'],
 'Breaker':['front','rise','sweep_r','front'],
 'TurningCut':['sweep_r','whirlwind_start','whirlwind_loop','whirlwind_finish','sweep_l'],
 'Vault':['roll','sweep_r','jump','front'],
 'LowReturn':['sneak_rise','sweep_l','roll_backward','dash']
}
address='http://127.0.0.1:19831/compare?weapon=sword_2h&view=landing&repeat=0&role='
demo=WORK/'greatsword-R10-combos.glb'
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
            t,p,q,o,m,meta=read10(link8(k,end),False)
            add(part(motion10(k),slice(start,meta['depart']+1)))
            add((p[:,1],q,o,m))
            offset+=meta['delta'];start=meta['resume']
        else:
            add(part(motion10(k),slice(start,None)))
            offset+=motion10(k)[0][-1]*Z
            start=0
            if end:assert route(k)[1]==route(end)[0]=='spin'
    return cat(*parts),events

def samples10():
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    doc.doc['asset']['extras']=dict(props=[key],source=sha(DEST10),revision=10)
    for name,items in examples.items():
        seq=['atk_'+j for j in items]
        x,events=timeline(seq);h,q,o,m=x
        t=np.arange(len(h))/HZ
        prop={};emit(prop,key,o,m)
        info=dict(orderedIds=[codes[k] for k in seq],events=events,duration=float(t[-1]),frames=len(t),delta=((h[-1]-h[0])*Z).tolist())
        doc.take('R10_'+name,t,(points(x),q),prop,info)
    tmp=demo.with_suffix('.partial');doc.save(tmp);tmp.replace(demo)
    for name,items in examples.items():
        x,events=timeline(['atk_'+j for j in items])
        t,p,q,o,m,e=sample_glb(*get(str(WORK),demo.stem,'R10_'+name),False)
        assert e['events']==events
        assert max(np.max(abs(v-w)) for v,w in zip(x,(p[:,1],q,o,m)))<1e-5
        print(name,len(t),round(float(t[-1]),3))


def pack10():
    check=json.loads((WORK/'r10-validation.json').read_bytes())
    player=json.loads((WORK/'r10-player.json').read_bytes())
    assert sha(DEST10)==check['sha256']==player['sha256']==player['duel']['sha']
    assert player['pairs']==361 and len(player['ids'])==40 and check['seam']<1e-5
    rows=check['clips']
    assert len(rows)==312
    path=WORK/'r10-stance.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        csvout=csv.writer(f)
        csvout.writerow(['段落','R9 左 mm','R9 右 mm','R10 原時段左 mm','R10 原時段右 mm','R10 接地左 mm','R10 接地右 mm','雙腳落地間隙 mm','換腳前重心投影','換腳後重心投影','鎖定期最大位移 mm','雙手最大握差 mm','離地前末幀','首腳觸地幀','雙腳觸地幀','緩衝取樣幀','骨盆下降 mm','左膝增加度數','右膝增加度數','R9 含半幀接地合計 mm','R10 含半幀接地合計 mm','播放'])
        for k,v in rows.items():
            assert not v['contacts'] and not v['limbs'] and (v['edge'] or 0)<3 and max(v['grip'])<1.5 and min(v['floorMm'],v['bodyMm'])>=0
            if k.startswith('link_'):
                l,r=k[5:].split('__');query='atk_'+l+'&queue=atk_'+r
                if v['doubleMm']>12 or not v['weight'][0]<.5<v['weight'][1]:raise ValueError((k,v['weight'],v['doubleMm']))
            else:query=k
            land=v.get('landing')
            detail=['']*7
            if land:
                a,b,c=land['ticks']
                detail=[a,b,land['bothDown'],c,round(float(-np.diff(land['pelvisMm'])[0]),2),*np.diff(land['kneeDeg'],axis=0)[0].round(2)]
            dense=[round(sum(v['interpolated'][tag]['mm']),4) for tag in ['parent','contact']] if 'interpolated' in v else ['','']
            csvout.writerow([k,*v['parent']['mm'],*v['fixed']['mm'],*v['contact']['mm'],v.get('doubleMm',''),*v.get('weight',['','']),max(v.get('supportMm',[0])),max(v['grip']),*detail,*dense,address+query+'&focus=feet'])
    samples10()
    tmp=WORK/'greatsword-R10.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for file in [DEST10,demo,path,WORK/'r10-validation.json',WORK/'r10-player.json',Path(__file__).with_name('landing10.md')]:
            z.write(file,file.name)
    with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
    dest=tmp.with_suffix('.zip');tmp.replace(dest)
    print(dest.name,sha(dest))
if __name__=='__main__':pack10()


