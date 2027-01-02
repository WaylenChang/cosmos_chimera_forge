"""Assemble the L readback from exact, independently exported K and L tracks."""
from pathlib import Path
from urllib.request import urlopen
from collections import Counter
import csv, json, struct, math, hashlib, zipfile, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
BASE=ROOT/'.local/rebuild40'
D=BASE/'poles/L'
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
        file=BASE/'B'/(stem+'_pL.glb')
        j=BASE/'B'/(stem+'_pK.glb')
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
            assert b['step']<=a['step']+.001 and b['tipStep']<=a['tipStep']+.0001
            assert b['velocity']>=a['velocity']-.0001
            assert b['slip']==a['slip'] and b['fixedSlip']==b['slip']
            if 'angle' in a:
                assert abs(a['angle']-b['angle'])<1e-6 and abs(a['reachHip']-b['reachHip'])<1e-6
                assert math.dist(a['velocityAt'],b['velocityAt'])<1e-6
            if 'newEdge' in r:
                assert r['oldEdge']==r['newEdge'],(stem,k)
            row=dict(stem=stem,name=k,kind=r['kind'],edited=k in receipt['changes'],samples=b['samples'],crossings=b['crossings'])
            for field in ('armJerkMm','slip','fixedSlip','angle','drawMm','velocityAt','step','elbow','halfGripMm','floorMm','soleMm','angularStep','tipStep','velocity'):
                row['K_'+field]=a.get(field)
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
    assert len(paths)==10971 and total==2650 and samples==469559 and len(changed)==6
    assert len(csv_rows('frame-samples.csv'))==sum(r['samples'] for r in changed)
    assert max(float(r['deltaMm']) for r in high)<.0001
    assert len([r for r in rows if r['armJerkMm']>14])==5
    stats=dict(stems=summary,groups=count,samples=samples,paths=len(paths),queued=total,edits=len(changed),
        maxChestRmsIncreaseMm=max(float(r['deltaMm']) for r in high),
        maxHalfGripMm=max(r['halfGripMm'] for r in rows),
        maxStepChange=max(r['step']-r['K_step'] for r in rows),
        maxElbowChange=max(r['elbow']-r['K_elbow'] for r in rows))
    print({k:v for k,v in stats.items() if k!='stems'})
    return stats,rows,paths

def duel():
    k,l=[read(D/('blades-'+v+'.json')) for v in 'KL']
    assert k['faces']==l['faces']==[116,116]
    assert len(k['rows'])==len(l['rows'])==16
    checks=[]
    for a,b in zip(k['rows'],l['rows']):
        for f in ('gap','offset','outcome','second','freeze','decision'):
            assert a[f]==b[f],(f,a,b)
        assert b['stopped']<1e-6
        if a['gap']<=0 and a['offset']==0:
            assert a['outcome']=='parry' and b['at']['hit'] and not a['at']['hit']
            assert abs(b['wall']-a['wall']-.0075)<1e-6
            assert abs(b['at']['local']-58.5)<1e-6
        else:assert a['wall']==b['wall']
        checks.append(dict(gap=a['gap'],offset=a['offset'],first=a['outcome'],second=a['second'],
            decision=a['decision'],holdK=a['wall'],holdL=b['wall'],duration=b['freeze'],
            localK=a['at']['local'],localL=b['at']['local'],crossK=bool(a['at']['hit']),crossL=bool(b['at']['hit']),
            firstBladeK=a['hits'][0]['frame'] if a['hits'] else '',firstBladeL=b['hits'][0]['frame'] if b['hits'] else ''))
    table('duel.csv',checks)
    return k['url'],l['url']

def publish():
    stats,rows,paths=verify()
    k,l=duel()
    shots=read(D/'focus.json')
    labels=(HERE/'notes.zh-Hant.txt').read_text(encoding='utf-8-sig').strip().splitlines()
    series=read(D/'traces.json')
    raw={r['name']:r['track'] for r in series}
    assert len(labels)==len(shots)==9 and len(raw)==6
    for row,label in zip(shots,labels):
        assert row['revisions']==[24,25] and row['storage']
        title,metric,field,unit,mode,note=label.split('|')
        m=next(c for c in rows if c['stem']==row['stem'] and c['name']==row['name'])
        if field=='local':
            before,after=[max(s[j][2] for s in raw[row['name']][row['tick']-3:row['tick']+4]) for j in (0,1)]
        elif field=='contact':before,after=57.6,58.5
        else:before,after=m['K_'+field],m[field]
        tags=next(v['events'] for v in series if v['name']==row['name'])
        row.update(title=title,metric=metric,unit=unit,mode=int(mode),note=note,before=before,after=after,
                   events=[58.5] if row['name']=='parry' else tags)
    s=(HERE/'review.html').read_text(encoding='utf-8-sig')
    vals=dict(K=k,L=l,CHAIN=read(D/'replay-links.json')[4]['url'],
              DATA=json.dumps(shots,ensure_ascii=False),TRACK=json.dumps(raw,separators=(',',':')))
    for field,value in vals.items():s=s.replace('__'+field+'__',value)
    (D/'index.html').write_text(s,encoding='utf-8')
    table('all-clips.csv',rows)
    table('paths.csv',paths)
    (D/'summary.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
if __name__=='__main__':publish()
