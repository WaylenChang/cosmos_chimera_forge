"""Build a source and regression ledger from the reopened E banks."""
import csv, json, hashlib, zipfile
from pathlib import Path
from urllib.request import urlopen
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
BASE='http://127.0.0.1:19831'
WORK=ROOT/'.local/rebuild40'
D=WORK/'poles/D'
E=WORK/'poles/E'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(name):return json.loads((E/(name+'.json')).read_bytes())
def write(name,data):
    with (E/name).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(data[0]))
        out.writeheader()
        out.writerows(data)
def metrics(row):
    return dict(cross=row['crossingSamples'],grip=row['midGripMm'],wrist=max(row['wristDeg']),
        slip=max(s['actualMm'] for s in row['shoes'].values()))
def main():
    files=[]
    players=get('players')
    captures=get('synchronization')
    assert len(captures)==6
    table=[];sources=[];stats={};clips=set();events=[]
    for stem,p in players.items():
        a=get(stem+'-audit')
        assert p['digest']==a['hashes']['E']
        assert p['compare']['pairs']==a['orders']
        for stage in 'ME':
            file=WORK/'B'/(stem+'_p'+stage+'.glb')
            assert sha(file)==a['hashes'][stage]
            files.append(file)
        files.append(E/(stem+'-audit.json'))
        for group in ('public','transitions'):
            for key,v in a[group].items():
                current=metrics(v)
                item=dict(stem=stem,key=key,id=v['id'],group=group,samples=v['samples'],
                    nativeGripMm=v['nativeGripMm'],floorMm=v['minWeaponMm'],bodyFloorMm=v['minBodyMm'],
                    releaseMm=v.get('release',{}).get('peakMm'),bodyRmsDegFromD=v.get('bodyRmsDegFromD'),
                    leftWristStep=v['movement']['left']['localStepDeg'],rightWristStep=v['movement']['right']['localStepDeg'])
                older=dict(cross=v['priorCrossings'],grip=v['priorGripMm'],wrist=max(v['priorWristDeg']),slip=v['priorSlipMm'])
                proto=metrics(a['prototype'][key]) if group=='public' else {}
                for k in current:item.update({k+'D':older[k],k+'Draft':proto.get(k),k+'E':current[k]})
                for k in ('hipZ','pullCm','buttCm','spanCm','prepSpanCm'):
                    item[k]=v.get('newHit',{}).get(k)
                item['method']=v.get('method');table.append(item)
                if group!='public':continue
                s=a['sources'][key];video=s['video'] or {}
                names=[t['name'] for t in s['tracks'] if 'name' in t]
                clips.update(names)
                link=BASE+'/compare?weapon='+stem+'&view=sourceE&role='+key
                sources.append(dict(weapon=stem,action=key,id=v['id'],base=names[0],layers=' | '.join(names[1:]),
                    entry=' | '.join(t['entry'] for t in s['tracks'] if 'entry' in t),movieInput=video.get('clip'),
                    estimated=video.get('channels'),range=video.get('frameRange'),reviewCue=s['cue'],
                    hashes=' | '.join(t['sha256'] for t in s['tracks'] if 'sha256' in t),
                    rig=link+'&rig=1&rate=0.5',movie=(link+'&film='+s['cue'][0]+'&sync=event&rate=0.5' if s['cue'] else '')))
                if v.get('method'):events.append(item)
    assert len(sources)==155 and len(table)==1318
    write('sources.csv',sources);write('comparison.csv',table)
    assert sha(D/'two-hand-D.zip')=='7684e2e3cb880b426b29342024e4d69fb1f92f436602cb1b2bff5d7cff69c995'
    def summary(rows):
        return dict(count=len(rows),samples=sum(row['samples'] for row in rows),
            **{'cross'+stage:sum(row['cross'+stage] or 0 for row in rows) for stage in ('D','Draft','E')},
            affected=sum(row['crossE']>0 for row in rows),
            wrist=max(row['wristE'] for row in rows),native=max(row['nativeGripMm'] for row in rows),
            half=max(row['gripE'] for row in rows),floor=min(row['floorMm'] for row in rows),
            slip=max(row['slipE'] for row in rows),
            **{field+'Worse':sum(row[field+'E']>row[field+'D']+tol for row in rows)
               for field,tol in [('cross',0),('grip',.5),('wrist',5),('slip',10)]})
    for g in ('public','transitions'):
        stats[g]=summary([v for v in table if v['group']==g])
    stats['coverage']=dict(distinct=len(clips),tracks=sorted(clips),captures=sum(bool(v['movieInput']) for v in sources),
        hits=len(events),orders=sum(a['compare']['pairs'] for a in players.values()))
    desc=['# Pole weapons E review','',
        'The two exports share the retimed motion inputs. M is the playable source draft. E solves the equipped motion and all links. D supplies the action contract. Review the input layer, the D baseline and the equipped result in the same viewer.','',
        '| Set | Clips | Samples at 240 Hz | D overlaps | M overlaps | E overlaps | E clips affected | Worst held grip, native / half key (mm) | Peak wrist angle |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for g in ('public','transitions'):
        v=stats[g]
        desc.append(f"| {g} | {v['count']} | {v['samples']} | {v['crossD']} | {v['crossDraft'] if g=='public' else 'n/a'} | {v['crossE']} | {v['affected']} | {v['native']:.4f} / {v['half']:.2f} | {v['wrist']:.1f}° |")
    desc+=['','The sample count includes original 120 Hz keys and the half keys after reloading. Contacts count distinct times per clip with triangle intersections. The hand against the shaft is excluded. Deliberate guide release is excluded from held grip only. Grip uses the palm centre and does not certify finger contact. Slip is cumulative horizontal displacement of the lowest shoe vertex over intervals with both samples below 12 mm. The largest cumulative slip is for one shoe, in a single clip.','',
        '## Selected impacts','',
        '| Weapon | Motion | Forward from hip (m) | Change over the next 18 frames (cm, positive inward) | Rear hand from butt (cm) | Guide |',
        '|---|---|---:|---:|---:|---|']
    for v in events:
        if v['key'] in ('atk_front','atk_dash','atk_reap','atk_rise','atk_sweep'):
            desc.append(f"| {v['stem']} | {v['key']} | {v['hipZ']:.3f} | {v['pullCm']:.1f} | {v['buttCm']:.1f} | {v['method']} |")
    desc+=['','## Regressions against D and outstanding checks','']
    for g in ('public','transitions'):
        v=stats[g]
        desc.append(f"- {g} had {v['crossWorse']} clips with more overlap samples, {v['gripWorse']} with over 0.5 mm added to the peak held grip error, {v['wristWorse']} with over five degrees added to peak wrist angle and {v['slipWorse']} with over 10 mm of additional shoe slip.")
    for field in ('crossE','gripE','wristE','slipE','floorMm','leftWristStep','rightWristStep'):
        rows=sorted(table,key=lambda x:x[field],reverse=field!='floorMm')[:4]
        desc.append('- '+field+' — '+', '.join(f"{x['stem']} / {x['key']} ({x[field]:.2f})" for x in rows))
    desc+=['','See comparison.csv for individual actions and seams and sources.csv for input hashes, branches, capture windows and direct links. The clip JSON retains the time maps, observed frame indices, release intervals and contact pairs. The comparison focuses on the exported review mannequin. Player effects do not imply any gameplay damage changes. Opponent geometry, dressed fitting, live cloth, sustained live 30 Hz physics, Unity and adoption remain open.']
    (E/'report.md').write_text('\n'.join(desc)+'\n',encoding='utf8')
    (E/'results.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    print(stats,flush=True)
    for name,route in [('compare.js','compare.js'),('compare.html','compare'),('versions.js','versions.js'),('index.html',''),('references.js','references.js'),('exchange.js','exchange.js')]:
        file=HERE/name
        with urlopen(BASE+'/'+route,timeout=25) as resp:
            assert hashlib.sha256(resp.read()).hexdigest()==sha(file),route
        files.append(file)
    assert len(get('focus'))==19
    assert len(get('controls'))==2 and all(v['repeat'] for v in get('controls').values())
    assert len(get('solo'))==4
    for r in captures.values():
        if r['measured']:assert abs(r['actual']-r['expected'])<.021
    for stage,revision in [('sourceA',15),('sourceE',16)]:
        play=get(stage)
        assert sum(len(a['ids']) for a in play.values())==155
        for s,a in play.items():
            assert a['revision']==revision and set(a['ids'])=={v['id'] for v in sources if v['weapon']==s}
    assert len(get('compatibility'))==13
    assert sum(g['attacks'] for g in get('elements').values())==37
    files.extend(HERE.glob('poles_e*.py'))
    files.extend(HERE.glob('poles_e*.cjs'))
    files.append(HERE/'poles_e.md')
    files.extend(E/name for name in ['focus.json','sources.csv','comparison.csv','report.md','results.json','synchronization.json','players.json','solo.json','controls.json','elements.json','compatibility.json','sourceA.json','sourceE.json','progress.log'])
    tmp=E/'two-hand-E.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for item in files:z.write(item,item.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(tmp) as z:
        for item in files:assert hashlib.sha256(z.read(item.relative_to(ROOT).as_posix())).hexdigest()==sha(item)
    target=E/'two-hand-E.zip'
    tmp.replace(target)
    print(len(files),'files verified',sha(target))
if __name__=='__main__':main()
