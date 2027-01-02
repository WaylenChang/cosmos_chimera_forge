"""Join local reports after readback and both player tests. Do not publish or promote."""
import csv
import zipfile
from urllib.request import urlopen
from poles import *

def distance(row,kind='actualMm'):
    return sum(f[kind] for f in row['shoes'].values())
def summarize(rows):
    return dict(count=len(rows),poses=sum(r['samples'] for r in rows),
        gripNativeMm=max(r['nativeGripMm'] for r in rows),gripMidMm=max(r['midGripMm'] for r in rows),
        midOver5mm=sum(r['midGripMm']>5 for r in rows),
        collisionSamples=sum(r['crossingSamples'] for r in rows),
        collisionTakes=sum(bool(r['contacts']) for r in rows),
        belowFloor=sum(r['minWeaponMm']<0 for r in rows),
        avgSlipMm=sum(map(distance,rows))/len(rows),avgFixedMm=sum(distance(r,'fixedMm') for r in rows)/len(rows),
        peakSlipMm=max(s['peakMm'] for r in rows for s in r['shoes'].values()))
def main():
    plays=json.loads((WORKP/'players.json').read_bytes())
    totals={};order=0;files=[];allRows={s:[] for s in ['0','A','B','transfers']}
    errors=[];inventory=[];changed=[]
    for stem in PROFILES:
        w=Weapon(stem)
        check=WORKP/(stem+'-audit.json')
        report=json.loads(check.read_bytes())
        control=plays[stem]
        assert control['digest']==report['hashes']['B']
        assert control['compare']['pairs']==report['orders']==len(w.attacks)**2
        assert sorted(control['compare']['ids'])==sorted(c['id'] for c in w.rows.values())
        assert report['worstSeam'][0]<1e-5 and max(report['prefixErrors'])[0]<1e-5
        assert report['linkCount']==(len(w.attacks)-2)**2
        assert len(report['transitions'])==report['linkCount']+10
        for stage in ('0','A','B'):
            file=path(stem,stage)
            with urlopen('http://127.0.0.1:19831/B/'+file.name,timeout=25) as response:
                digest=hashlib.sha256(response.read()).hexdigest()
            assert digest==sha(file)==report['hashes'][stage]
            files.append(file)
        files.extend([check,WORKP/(stem+'-A.json')])
        totals[stem]=stats=dict(public=len(w.rows),attacks=len(w.attacks),orders=report['orders'],
            connectors=report['linkCount'],worstSeam=report['worstSeam'],duelSeam=control['duel']['peak'])
        order+=stats['orders']
        allRows['transfers'].extend(report['transitions'].values())
        for key,rows in report['public'].items():
            inventory.append([stem,rows['A']['id'],key,w.slot(key),w.rows[key]['props'][0]['name'],w.rows[key]['frames'],'melee' if key in w.attacks else 'support'])
            for stage,r in rows.items():allRows[stage].append(r)
            a,b=rows['A'],rows['B']
            changed.append([stem,a['id'],a['crossingSamples'],b['crossingSamples'],round(distance(a),3),round(distance(b,'fixedMm'),3),round(distance(b),3),round(a['midGripMm'],3),round(b['midGripMm'],3)])
        for id in w.skip:inventory.append([stem,id,'','','','','ranged-excluded'])
        for k,group in [('public',[r['B'] for r in report['public'].values()]),('transfers',list(report['transitions'].values()))]:
            stats[k+'Results']=summarize(group)
            for r in group:
                errors.append([stem,r['id'],k,r['crossingSamples'],r['nativeCrossings'],round(r['nativeGripMm'],4),
                    round(r['midGripMm'],3),r['worstGripTick'],round(r['minWeaponMm'],3),round(distance(r),3),
                    round(max(s['peakMm'] for s in r['shoes'].values()),4),round(max(r['wristDeg']),2),round(max(r['elbowStepDeg']),2),
                    '|'.join(r['contacts']),*r.get('loadProjection',['',''])])
    assert len(set(v[1] for v in inventory))==len(inventory)==242
    for name,cols,rows in [('inventory','stem id route slot mountedTool sourceFrames scope',inventory),
       ('public','stem id contactsA contactsB slipAmm slipBfixedMm slipBactualMm midGripAmm midGripBmm',changed),
       ('review','stem id kind crossingSamples nativeCrossings nativeGripMm midGripMm worstGripTick weaponMinMm slipMm peakSlipMm worstWristDeg elbowStepDeg pairs loadBefore loadAfter',
       sorted(errors,key=lambda x:-x[3]))]:
        file=WORKP/(name+'.csv')
        with file.open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f);writer.writerow(cols.split());writer.writerows(rows)
        files.append(file)
    summary=dict(orders=order,byStem=totals,summary={k:summarize(r) for k,r in allRows.items()},
        increasedContacts=sum(r[3]>r[2] for r in changed),newContacts=sum(r[3]>0 and r[2]==0 for r in changed),
        increasedSlip=sum(r[6]>r[4] for r in changed),reducedSlip=sum(r[6]<r[4] for r in changed))
    dump(WORKP/'summary.json',summary)
    print(json.dumps(summary['summary'],indent=2),flush=True)
    files.extend([WORKP/n for n in ['summary.json','play-A.json','players.json']])
    for suffix in ('clearance','balance'):
        for stem in PROFILES:
            f=WORKP/(stem+'-'+suffix+'.json')
            parentKey='supportParent' if suffix=='balance' else 'clearanceParent'
            if f.exists() and parentKey in load(path(stem,'B'))['asset']['extras']:files.append(f)
    files.append(Path(__file__).with_name('poles.md'))
    package=WORKP/'two-hand-review.zip'
    tmp=package.with_suffix('.partial')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for file in files:z.write(file,file.name)
    with zipfile.ZipFile(tmp) as z:
        for file in files:assert hashlib.sha256(z.read(file.name)).hexdigest()==sha(file)
    tmp.replace(package)
    print('Verified',len(files),'entries',sha(package),flush=True)
if __name__=='__main__':main()
