"""Check the local D player and seal the review files with their parent digests."""
from poles_d import DR, CROOT, WORKP, FAMILIES, path, sha, dump
from pathlib import Path
from urllib.request import urlopen
import json, hashlib, zipfile, csv
HERE=Path(__file__).resolve().parent
URL='http://127.0.0.1:19831/'
def read(file):
    return json.loads(file.read_bytes())

def live(file,route):
    with urlopen(URL+route,timeout=25) as response:
        assert hashlib.sha256(response.read()).hexdigest()==sha(file),route

def metrics(items):
    return dict(takes=len(items),samples=sum(x['samples'] for x in items),
        crossed=sum(x['crossingSamples'] for x in items),affected=sum(x['crossingSamples']>0 for x in items),
        maxHalfMm=max(x['midGripMm'] for x in items),maxHeldMm=max(x['nativeGripMm'] for x in items),
        maxWristDeg=max(max(x['wristDeg']) for x in items),floorMm=min(x['minWeaponMm'] for x in items))

def main():
    assert sha(CROOT/'two-hand-C.zip')=='f57abe1b8846c2ea0652e9757d18b93ac1a71e70739580b6fccc7588291fafac'
    assert sha(WORKP/'two-hand-review.zip')=='cee6691114dc276a8d38c0432a817027d31bcdc838b60dda24c7f544fb4deb07'
    assets=[]
    for file,route in [('compare.js','compare.js'),('compare.html','compare'),('versions.js','versions.js'),('index.html',''),('references.js','references.js'),('exchange.js','exchange.js')]:
        live(HERE/file,route)
        assets.append(HERE/file)
    compatibility=read(DR/'compatibility.json')
    assert len(compatibility)==9 and {v['stem'] for v in compatibility if 'uncached' in v and 'warm' in v}==set(FAMILIES)
    tests=read(DR/'players.json')
    solo=read(DR/'solo.json')
    focus=read(DR/'focus.json')
    controls=read(DR/'controls.json')
    fx=read(DR/'elements.json')
    assert len(focus)==40 and max(abs(x['actual']-x['target']) for x in focus)<.05
    assert all(x['narrow'][0]<=x['narrow'][1] for x in controls.values())
    assert len(controls)==2 and len(fx)==2
    table=[];all_rows=[];index={};public=[];links=[];orders=0
    report=['# D review on the local combat mannequin','',
        '[Method and playback](poles_d.md) · [Per-clip measurements](comparison.csv) · [Player checks](players.json) · [Video alignment](focus.json) · [Legacy views and reloads](compatibility.json)','',
        'These four review banks descend from C. The 828C control, A, B, C and the R10 sword remain available. The physical contact screen samples 120 Hz poses and all intervening half frames. Each timestamp counts once per clip even if multiple body regions intersect the weapon. Palm and finger contact against the shaft is excluded.','',
        '| Weapon | Actions | Attack cues | Transfers | Orders | Crossings C → D | Held half-frame peak (mm) | Wrist peak (deg) |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for stem in FAMILIES:
        receipt=DR/(stem+'-audit.json')
        d=read(receipt);c=read(CROOT/receipt.name)
        testsFor=tests[stem]
        bank=path(stem,'D')
        assert testsFor['digest']==d['hashes']['D']==sha(bank)
        assert d['hashes']['C']==sha(path(stem,'C')) and d['worstSeam'][0]<1e-5
        live(bank,'B/'+bank.name)
        assert testsFor['compare']['pairs']==d['orders']
        assert testsFor['compare']['peak']<1e-5 and testsFor['duel']['peak']<1e-5
        assert solo[stem]['count']==len(d['public']) and solo[stem]['peak']<1e-5
        assets.extend([bank,receipt])
        orders+=d['orders']
        this=[]
        for group,bucket in [('public',public),('transitions',links)]:
            for name,row in d[group].items():
                old=c[group][name]
                assert row['crossingSamples']<=old['crossingSamples'],(stem,name)
                assert row['nativeGripMm']<.01 and row['soleChangeMm']<1.e-5 and row['minWeaponMm']>=0
                assert row['midGripMm']<5,(stem,name,row['midGripMm'])
                a=row.get('parentHit',{});b=row.get('newHit',{})
                data=dict(stem=stem,group=group,key=name,method=row.get('method',''),cue=row.get('reference',''),
                    samples=row['samples'],crossC=old['crossingSamples'],crossD=row['crossingSamples'],
                    midC=old['midGripMm'],midD=row['midGripMm'],heldD=row['nativeGripMm'],
                    releaseSamples=row.get('release',{}).get('samples',0),minOpenMm=row.get('release',{}).get('clearMm',''),
                    reachC=a.get('hipZ',''),reachD=b.get('hipZ',''),buttCm=b.get('buttCm',''),
                    prepSpanCm=b.get('prepSpanCm',''),pullC=a.get('pullCm',''),pullD=b.get('pullCm',''),
                    slipDeltaMm=row['soleChangeMm'],wristC=max(old['wristDeg']),wristD=max(row['wristDeg']))
                for i,hand in enumerate(('left','right')):
                    data[hand+'Deg']=row['wristDeg'][i]
                    for key,value in row['after'][hand].items():data[hand+key]=value
                table.append(data);bucket.append(row);this.append(row);all_rows.append(row)
        cues=sum('method' in x for x in this)
        if stem in fx:assert fx[stem]['attacks']==cues and fx[stem]['visible']
        index[stem]=dict(**metrics(this),orders=d['orders'],cues=cues,sha256=sha(bank))
        v=index[stem]
        report.append(f"| {stem} | {len(d['public'])} | {cues} | {len(d['transitions'])} | {d['orders']} | {sum(x['priorCrossings'] for x in this)} → {v['crossed']} | {v['maxHalfMm']:.3f} | {v['maxWristDeg']:.1f} |")
    stats=dict(orders=orders,banks=index,public=metrics(public),links=metrics(links),combined=metrics(all_rows))
    changed={}
    for key,delta in [('wrist',1),('mid',.01),('cross',0)]:
        diff=[x[key+'D']-x[key+'C'] for x in table]
        changed[key]=dict(better=sum(v<-delta for v in diff),worse=sum(v>delta for v in diff))
    changed['midAboveHalfMm']=sum(x['midD']-x['midC']>.5 for x in table)
    changed['wristAboveFiveDeg']=sum(x['wristD']-x['wristC']>5 for x in table)
    stats['differences']=changed
    assert orders==1407 and sum(v['cues'] for v in index.values())==75
    report.extend(['','## Readback and tradeoffs','',
        f"{len(public)} public takes and {len(links)} transfers cover {stats['combined']['samples']} samples. Tested all {orders} ordered attack plans, solo wraps and representative late, cleared, committed, repeated and mixed queues. The duel check covers six response strategies. The focus check records 40 synchronized samples. Each D bank was reloaded both with browser caching disabled and with caching enabled. These timings cover bank loading, not sustained frame pacing. These checks do not establish visual approval for all ordered pairs.",
        '',f"Contact counts fell on {changed['cross']['better']} clips and rose on {changed['cross']['worse']}. The worst angle across the two wrists fell by over one degree on {changed['wrist']['better']} clips and rose on {changed['wrist']['worse']}. Peak radial half-frame error dropped by over 0.01 mm on {changed['mid']['better']} clips and increased on {changed['mid']['worse']}. The original sole motion is retained, including existing slide.",
        '',f"Compared with C, {changed['midAboveHalfMm']} takes added over 0.5 mm to the maximum held grip error and {changed['wristAboveFiveDeg']} added over five degrees to peak wrist deflection. Angles include the deliberate open palm. Grip errors exclude only the declared release interval for the guide hand. The grip check always includes the rear hand.",
        '', 'Open-guide samples are separated in the CSV. The distance is measured to the grip centre attached to the palm. Digit contact during release is not certified. The wrist measure is the angle between the forearm and the mirrored hand axis. Reach uses forward metres relative to the hip at impact. Pull uses the change in that coordinate over the next 18 keys.','',
        '## Selected strokes','',
        '| Take | Hip reach C → D (m) | Draw C → D (cm) | Video cue (in, beat, out in seconds) |',
        '|---|---:|---:|---|'])
    for x in table:
        if x['key'] in ('atk_front','atk_reap','atk_dash','atk_sweep_l','atk_rise'):
            report.append(f"| {x['stem']} / {x['key']} | {x['reachC']:.2f} → {x['reachD']:.2f} | {x['pullC']:.1f} → {x['pullD']:.1f} | {x['cue']} |")
    report+=['','## Focus for visual inspection','',
        '[Banner jump to rising strike](http://127.0.0.1:19831/compare?weapon=banner_2h&view=linkD&role=atk_jump&queue=atk_rise&rate=0.5&repeat=0) · [Staff jump to spin](http://127.0.0.1:19831/compare?weapon=staff_2h&view=linkD&role=atk_jump_left&queue=atk_whirlwind&rate=0.5&repeat=0&focus=hilt) · [Scythe sweep to turn](http://127.0.0.1:19831/compare?weapon=scythe&view=linkD&role=atk_sweep_l&queue=atk_whirlwind&repeat=0&rate=0.5)','']
    for key in ['crossD','midD','wristD','leftlocalStepDeg','rightlocalStepDeg','leftelbowStepMm','rightelbowStepMm']:
        rows=sorted(table,key=lambda x:-x[key])[:3]
        report.append('- '+key+' — '+', '.join(f"{x['stem']} / {x['key']} ({x[key]:.2f})" for x in rows))
    report+=['','## Largest per-clip increases from C','']
    for metric in ('mid','wrist'):
        rows=sorted(table,key=lambda x:x[metric+'C']-x[metric+'D'])[:5]
        for x in rows:
            report.append(f"- {metric} / {x['stem']} / {x['key']} — {x[metric+'C']:.2f} → {x[metric+'D']:.2f}")
    report+=['','All four banks use the existing rig. Remaining intersections, high wrist deflections, hand wrapping and rapid cuts need art review. Elemental effects are local player visuals. No fit, live simulation, opponent mesh collision, Unity or release approval is implied.']
    (DR/'poles_d.md').write_bytes((HERE/'poles_d.md').read_bytes())
    (DR/'report.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    with (DR/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    dump(DR/'results.json',stats)
    assets.extend(HERE/name for name in ('poles_d.md','poles_d.py','poles_d_job.py','poles_d_audit.py','poles_d_report.py','poles_test.cjs','poles_solo.cjs','poles_controls.cjs','poles_d_fx.cjs','poles_d_focus.cjs','poles_d_compat.cjs'))
    assets.extend(DR/name for name in ('report.md','results.json','comparison.csv','focus.json','players.json','solo.json','controls.json','elements.json','compatibility.json','progress.log','staff_2h-cast.jpg','scythe-cast.jpg'))
    tmp=DR/'two-hand-D.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for item in assets:z.write(item,item.name)
    with zipfile.ZipFile(tmp) as z:
        for item in assets:assert hashlib.sha256(z.read(item.name)).hexdigest()==sha(item)
    package=DR/'two-hand-D.zip'
    tmp.replace(package)
    print(stats['combined'],changed,len(assets),'files verified',sha(package))
if __name__=='__main__':main()

