"""Assemble the K readback from exact, independently exported J and K tracks."""
from pathlib import Path
from urllib.request import urlopen
from collections import Counter
import csv, json, struct, math, hashlib, zipfile, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
BASE=ROOT/'.local/rebuild40'
D=BASE/'poles/K'
URL='http://127.0.0.1:19831/'
def read(f):
    return json.loads(f.read_bytes())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def meta(f):
    with f.open('rb') as fd:
        fd.seek(12)
        size=struct.unpack('<I',fd.read(4))[0]
        fd.read(4)
        return json.loads(fd.read(size))
def table(name,records):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in records for k in r)))
        writer.writeheader()
        writer.writerows(records)
def csv_rows(name):
    with (D/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def page():
    tracks=read(D/'traces.json')
    focus=read(D/'focus.json')
    names=dict(zip(['staff_2h','scythe','spear_2h','banner_2h','axe_2h','axe_hammer_2h','sword_2h'],
                   ['雙手法杖','鐮刀','長槍','軍旗','長斧','斧錘','大劍']))
    observations=(HERE/'observations.zh-Hant.txt').read_text(encoding='utf-8-sig').strip().splitlines()
    locks=read(D/'locked.json')
    assert len(tracks)==len(focus)==len(observations)==36
    links=[a['url'] for a in read(D/'replay-links.json')]
    assert len(links)==15
    peaks=csv_rows('peaks.csv')
    extra=read(D/'additional.json')
    assert len(extra)==sum(len(set(r['before']+r['after'])-{r['tick']}) for r in tracks)
    rows=[]
    for i,(r,s,note) in enumerate(zip(tracks,focus,observations),1):
        assert r['i']==s['i']==i and s['name']==r['name'] and s['stem']==r['stem']
        assert s['revisions']==[23,24] and s['storage'] and len(s['poses'])==5
        assert s['url']==r['url']+'&frame='+str(r['offset']+r['tick'])
        assert (D/s['image']).is_file()
        assert r['lost']==0 and len(r['track'])==r['frames']
        assert [int(v['peak']) for v in peaks if int(v['case'])==i and v['stage']=='K']==r['after']
        r['images']={str(v['tick']):v['image'] for v in extra if v['i']==i}
        assert all((D/f).is_file() for f in r['images'].values())
        assert set(r['images'])=={str(t) for t in set(r['before']+r['after'])-{r['tick']}}
        title,text=note.split('|')
        label='支撐腳' if i>32 else '保留觀察' if i in (22,32) else '命中頓挫' if r['after'] else '局部修正'
        changed=r['name'] in locks[r['stem']]['changes']
        assert changed==(i not in (25,30,31,32))
        r.update(title=names[r['stem']]+' · '+title,note=text,label=label,image=s['image'],changed=changed)
        rows.append(dict(case=i,stem=r['stem'],clip=r['name'],route=r['route'],queue=r['queue'],decision=label,
                         action=title,display=r['title'],review=text,edited=changed,frame=r['tick'],playerFrame=r['tick']+r['offset'],
                         jPeaks=r['before'],kPeaks=r['after'],hits=r['beats'],hitSpeedMps=r['speeds'],
                         jArmMm=r['arm'][0],kArmMm=r['arm'][1],largestTipShiftMm=r['tipShiftMm'],
                         hSlipMm=r['H'],jSlipMm=r['slip'][0],kSlipMm=r['slip'][1],fixedSlipMm=r['originalMask'],
                         lost=r['lost'],url=s['url']))
    assert [r['i'] for r in tracks if r['after']]==[21,22,25,27,30,31,32]
    table('review.csv',rows)
    template=(HERE/'review.html').read_text(encoding='utf-8-sig')
    (D/'index.html').write_text(template.replace('__DATA__',json.dumps(tracks,ensure_ascii=False,allow_nan=False,separators=(',',':'))).replace('__LINKS__',json.dumps(links)),encoding='utf8')
    print('Frame page',len(rows),'rows',Counter(q['decision'] for q in rows))
def residuals():
    # Inspect travel direction before, through and after each remaining peak.
    samples=csv_rows('frame-samples.csv')
    proof=[]
    for peak in csv_rows('peaks.csv'):
        if peak['stage']!='K':continue
        i=int(peak['case'])
        tick=int(peak['peak'])
        t=[r for r in samples if int(r['case'])==i and float(r['tick']).is_integer() and abs(float(r['tick'])-tick)<=6]
        assert len(t)==13
        row=dict(case=i,stem=peak['stem'],name=peak['clip'],peak=tick,event=peak['nearestBeat'],reason=peak['reason'])
        for bone in ['tip','rearWrist','guideWrist','rearElbow','guideElbow']:
            pts=[[float(r['K_'+bone+axis]) for axis in 'XYZ'] for r in t]
            vectors=[[(x-y)*120 for x,y in zip(p,q)] for q,p in zip(pts,pts[1:])]
            speed=[math.hypot(*v) for v in vectors]
            turn=[sum(a*b for a,b in zip(p,q))/(x*y) for p,q,x,y in zip(vectors,vectors[1:],speed,speed[1:])]
            row[bone+'Mps']=[round(s,4) for s in speed]
            row[bone+'Cos']=[round(s,4) for s in turn]
            if bone=='tip':
                if i==32:assert turn[5]<-.8 and min(turn[6:])>.95
                else:assert min(turn)>.9
        proof.append(row)
    assert len(proof)==7
    table('retained.csv',proof)
def overview():
    import html
    primary=read(D/'focus.json');extra=read(D/'additional.json')
    rows=csv_rows('review.csv')
    groups=[]
    for r in primary:
        i=r['i']
        focus=rows[i-1]
        for p in sorted([r]+[v for v in extra if v['i']==i],key=lambda p:p['tick']):
            tick=p['tick']
            href=r['url'].split('&frame=')[0]+'&frame='+str(tick+r['offset'])
            groups.append(f'<article><a href="index.html#{i}">{i:02d}　{html.escape(focus["display"])}</a><a class="time" href="{html.escape(href)}">第 {tick} 幀　↗</a><img src="{p["image"]}" alt="上下對照"></article>')
    assert len(groups)==67
    text="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>J × K　五幀圖總覽</title>
<style>
body{margin:0;background:#0a121c;color:#f2f5f7;font:14px/1.5 "Segoe UI","Microsoft JhengHei",sans-serif}
header{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:14px}h1{font-size:19px;margin:0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px;padding:6px 14px}
article{padding:7px;background:#142631;border-radius:8px}img{width:100%;display:block;margin-top:6px;border-radius:4px}a{color:#ebf5ff;text-decoration:none}a:hover{text-decoration:underline}header a,.time{color:#65ead2}.time{float:right}
</style><header><h1>五幀圖總覽</h1><span>上排 J　下排 K　·　63 組手臂峰值與 4 組腳底滑移</span><a href="index.html">逐幀比對</a></header><section>"""
    (D/'overview.html').write_text(text+''.join(groups)+'</section></html>',encoding='utf8')
def verify():
    locks=read(D/'locked.json')
    assert len(locks)==7
    high=csv_rows('arm-screen.csv')
    assert len(high)==2485 and all(locks[r['stem']]['hash']==r['hash'] for r in high)
    rows,paths,changed=[],[],[]
    records=read(D/'continuous.json')
    assert len(records)==4 and all(r['finished'] and r['stop']==1 and not r['reversals'] and not r['remaining'] for r in records)
    assert sum(len(r['beats'])==9 for r in records)==2
    summary={}
    for stem,receipt in locks.items():
        file=BASE/'B'/(stem+'_pK.glb')
        j=BASE/'B'/(stem+'_pJ.glb')
        d=read(D/(stem+'.json'))
        browser=read(D/('mounted-'+stem+'.json'))
        assert d['hash']==receipt['hash']==browser['hash']==sha(file.read_bytes())==sha(urlopen(URL+'B/'+file.name,timeout=25).read()),stem
        assert d['oldHash']==receipt['parent']==sha(j.read_bytes())==sha(urlopen(URL+'B/'+j.name,timeout=25).read())
        assert d['seam'][0]<1e-5 and browser['compare']['seam']<1e-5 and browser['duel']['peak']<1e-5
        assert d['orders']==sum(browser['windows'].values())
        doc=meta(file)
        tags=doc['asset']['extras']
        clips={a['name']:a['extras'] for a in doc['animations']}
        public={k:v for k,v in clips.items() if not v.get('transition')}
        assert sorted(e['id'] for e in public.values())==sorted(browser['compare']['ids'])
        c=d['cases']
        assert set(c)==set(clips)
        role={e['route']:k for k,e in public.items()}
        for k,r in c.items():
            a,b=r['before'],r['after']
            assert b['samples']==2*clips[k]['frames']-1 and b['crossings']==0
            assert max(b['slip'],b['fixedSlip'])<=a['slip']+.0001,(stem,k,a['slip'],b['slip'],b['fixedSlip'])
            assert b['armJerkMm']<=a['armJerkMm']+1e-5
            if 'angle' in a:
                assert abs(a['angle']-b['angle'])<1e-6 and abs(a['reachHip']-b['reachHip'])<1e-6
                assert math.dist(a['velocityAt'],b['velocityAt'])<1e-6
            if 'newEdge' in r:
                assert r['oldEdge']==r['newEdge'],(stem,k)
            row=dict(stem=stem,name=k,kind=r['kind'],edited=k in receipt['changes'],samples=b['samples'],crossings=b['crossings'])
            for field in ('armJerkMm','slip','fixedSlip','angle','drawMm','velocityAt','step','elbow','halfGripMm','floorMm','soleMm','angularStep'):
                row['J_'+field]=a.get(field)
                row[field]=b.get(field)
            rows.append(row)
            if row['edited']:changed.append(row)
        for ka,a in public.items():
            for kb,b in public.items():
                seq=[ka,*tags['transitions'][a['end']][b['start']],kb]
                for p,q in zip(seq,seq[1:]):assert clips[p]['end']==clips[q]['start']
                def noise(which):
                    return max(math.dist(c[p][which]['last'],c[q][which]['first']) for p,q in zip(seq,seq[1:]))
                row=dict(stem=stem,source=ka,target=kb,solo=' > '.join(seq),jEdge=noise('before'),kEdge=noise('after'))
                assert row['jEdge']==row['kEdge']
                if a['event'] and b['event']:
                    src=role['atk_whirlwind_finish'] if a['end']=='spin' else ka
                    dst=role['atk_whirlwind_start'] if b['start']=='spin' else kb
                    if src!=ka and dst!=kb:row.update(queued='direct')
                    else:
                        key=tags['combinations'][src][dst]
                        assert clips[key]['attack']==src and clips[key]['target']==dst
                        row.update(queued=key,step=max(c[key]['newEdge']),depart=clips[key]['depart'],resume=clips[key]['resume'])
                paths.append(row)
        if stem in ('staff_2h','scythe'):
            assert len(clips[role['atk_whirlwind']]['beats'])==9
            for dv,dw,v1,v2 in d['phase']['after']:
                assert v1>1 and v2>1 and dv<.12 and dw<.001
        summary[stem]=dict(public=len(public),clips=len(clips),changes=len(receipt['changes']),hash=d['hash'],parent=d['oldHash'],
            edges=d['orders'],worstSeam=d['seam'],windows=browser['windows'])
    samples=sum(r['samples'] for r in rows)
    count=Counter(r['kind'] for r in rows)
    total=sum('queued' in r for r in paths)
    assert len(paths)==10971 and total==2650 and samples==469559 and len(changed)==32
    assert len(csv_rows('frame-samples.csv'))==17956
    assert len([r for r in rows if r['armJerkMm']>14])==7
    stats=dict(stems=summary,groups=count,samples=samples,paths=len(paths),queued=total,edits=len(changed),
        maxChestRmsIncreaseMm=max(float(r['deltaMm']) for r in high),
        maxHalfGripMm=max(r['halfGripMm'] for r in rows),
        maxStepChange=max(r['step']-r['J_step'] for r in rows),
        maxElbowChange=max(r['elbow']-r['J_elbow'] for r in rows))
    print({k:v for k,v in stats.items() if k!='stems'})
    return stats,rows,paths

def publish():
    stats,rows,paths=verify()
    page()
    residuals()
    overview()
    table('all-clips.csv',rows)
    table('paths.csv',paths)
    (D/'summary.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')

if __name__=='__main__':publish()
