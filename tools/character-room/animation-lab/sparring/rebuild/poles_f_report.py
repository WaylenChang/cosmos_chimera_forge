"""Verify the F review package and write per-action provenance and contact ledgers."""
import csv
from poles_e_report import BASE,HERE,ROOT,WORK,sha,metrics,json,hashlib,urlopen,zipfile

OUT=WORK/'poles/F'
def get(name):
    return json.loads((OUT/(name+'.json')).read_bytes())

def write(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        output=csv.DictWriter(f,fieldnames=list(rows[0]))
        output.writeheader()
        output.writerows(rows)

def build():
    assert sha(OUT.parent/'E/two-hand-E.zip')=='92611fe19583d6fdfacf8984411422334761d8ff5e73f52943a0dc383b341411'
    from poles_f_gestures import gestures
    files=[];sources=[];rows=[];donors={};reel=set();hits=[];orders=0
    players=get('players')
    assert set(players)=={'spear_2h','banner_2h','staff_2h','scythe'}
    for stem,receipt in players.items():
        data=get(stem+'-audit')
        arc=gestures(stem)
        assert receipt['digest']==data['hashes']['F']
        assert receipt['compare']['pairs']==data['orders']
        orders+=data['orders']
        for stage in ('N','F'):
            bank=WORK/'B'/(stem+'_p'+stage+'.glb')
            assert sha(bank)==data['hashes'][stage]
            files.append(bank)
        files.append(OUT/(stem+'-audit.json'))
        for key,record in data['sources'].items():
            video=record['video'] or {}
            cue=record['cue']
            entry=[v['entry'] for v in record['tracks'] if 'entry' in v]
            tracks=[v for v in record['tracks'] if 'name' in v]
            for v in tracks:
                assert 'sword' not in (v['name']+' '+v['file']).lower()
                assert v['license']=='CC0-1.0'
                donors[v['name']]=v['sha256']
            if video:reel.add(video['clip'])
            link=BASE+'/compare?weapon='+stem+'&view=sourceF&role='+key
            names=[v['name']+(' (mirrored)' if v['mirrored'] else '') for v in tracks]
            sources.append(dict(weapon=stem,action=key,id=record['id'],**arc[key],base=names[0],additional=' | '.join(names[1:]),
                entry=' | '.join(entry),movieInput=video.get('clip'),trackedFrames=video.get('frameRange'),
                channels=video.get('channels'),timingReferenceOnly=cue[0] if cue and not video else None,
                inputHashes=' | '.join(v['sha256'] for v in tracks),movieHash=video.get('sha256'),
                rig=link+'&rig=1&rate=0.5',movie=(link+'&film='+cue[0]+'&sync=event&rate=0.5' if cue else '')))
        for group in ['public','transitions']:
            for k,v in data[group].items():
                new=metrics(v);draft=metrics(data['prototype'][k]) if group=='public' else {}
                old=dict(cross=v['priorCrossings'],grip=v['priorGripMm'],slip=v['priorSlipMm'],wrist=max(v['priorWristDeg']))
                row=dict(weapon=stem,group=group,action=k,id=v['id'],samples=v['samples'],method=v.get('method'),
                    nativeGripMm=v['nativeGripMm'],floorMm=v['minWeaponMm'],skinMm=v['minBodyMm'],
                    releaseClearMm=v.get('release',{}).get('clearMm'),rearCmRange=v.get('rearCmRange'),
                    thumbAlignment=v['thumbDot'],contactPairs=v['contacts'],bodyRmsDegFromD=v.get('bodyRmsDegFromD'))
                for side in ['left','right']:
                    for field,value in v['movement'][side].items():row[side+'_'+field]=value
                for field in new:
                    row.update({field+'E':old[field],field+'Draft':draft.get(field),field+'F':new[field]})
                for field in ['buttCm','hipZ','prepSpanCm','spanCm','pullCm']:
                    row[field]=v.get('newHit',{}).get(field)
                if v.get('method'):hits.append(row)
                rows.append(row)
        for layout,revision in [('draftF',17),('sourceF',18)]:
            receipt=get(layout)[stem]
            assert receipt['revision']==revision
            assert set(receipt['ids'])=={s['id'] for s in sources if s['weapon']==stem}
    assert len(rows)==1318 and len(sources)==155 and len(hits)==75 and orders==1407
    write('sources.csv',sources)
    write('comparison.csv',rows)
    stats=dict(orders=orders,attacks=len(hits),donors=donors,films=sorted(reel),tracked=sum(bool(r['movieInput']) for r in sources))
    desc=['# Pole weapon F review','',
          'The input draft N and equipped pass F share the same source clocks. E is the retained comparison. See sources.csv for every action and comparison.csv for every connection.','',
          '| Group | Clips | Samples at 240 Hz | E contacts | Draft contacts | F contacts | F clips affected | Worst held grip in mm, native / interpolated | Peak wrist angle |',
          '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for group in ['public','transitions']:
        rr=[r for r in rows if r['group']==group]
        m=stats[group]=dict(count=len(rr),samples=sum(r['samples'] for r in rr),
            **{'cross'+stage:sum(r['cross'+stage] or 0 for r in rr) for stage in ['E','Draft','F']},
            affected=sum(r['crossF']>0 for r in rr),floor=min(r['floorMm'] for r in rr),
            native=max(r['nativeGripMm'] for r in rr),half=max(r['gripF'] for r in rr),
            wrist=max(r['wristF'] for r in rr),slip=max(r['slipF'] for r in rr),
            **{field+'Worse':sum(r[field+'F']>r[field+'E']+tol for r in rr)
               for field,tol in [('cross',0),('grip',.5),('wrist',5),('slip',10)]})
        desc.append(f"| {group} | {m['count']} | {m['samples']} | {m['crossE']} | {m['crossDraft'] if group=='public' else 'n/a'} | {m['crossF']} | {m['affected']} | {m['native']:.4f} / {m['half']:.2f} | {m['wrist']:.1f}° |")
    desc+=['',f"{len(donors)} distinct 3D takes drive 155 action IDs. {stats['tracked']} actions also use estimated elbow and hand channels from four local film excerpts. All {orders} ordered attack pairs resolved in the comparison player.",'',
        'Contacts count times with tool triangles crossing the review body, excluding grip contact. The held grip test excludes only intentional opening for that hand. The finger joint and thumb data do not prove skin contact. Slip accumulates travel at the lowest shoe vertices during adjacent samples under 12 mm.','',
        '| Weapon | Action | Tip forward from hips (m) | 18-key pull (cm) | Left hand from butt (cm) | Guide |',
        '|---|---|---:|---:|---:|---|']
    for v in hits:
        if v['action'] in ['atk_front','atk_dash','atk_rise','atk_reap','atk_sweep']:
            desc.append(f"| {v['weapon']} | {v['action']} | {v['hipZ']:.3f} | {v['pullCm']:.1f} | {v['buttCm']:.1f} | {v['method']} |")
    desc+=['','## Moving elbows and guide hand','',
        'The swivel columns in sources.csv measure net elbow rotation over 20 native keys about the moving shoulder-to-wrist line. Guide opening keys bound the interval above five percent release. A straight front or dash holds the rear grip at 7.2 cm from the spear butt and 8.0 cm on the banner. These stations were verified across the entire two actions, including recovery.','']
    for side in ('left','right'):
        key=side+'Elbow20KeysDeg'
        rows0=sorted(sources,key=lambda r:r[key],reverse=True)[:3]
        desc.append('- Peak '+side+' swivel — '+', '.join(f"{r['weapon']} / {r['action']} ({r[key]:.1f}°)" for r in rows0))
    desc+=['','## Open issues and differences from E','']
    for group in ['public','transitions']:
        m=stats[group]
        desc.append(f"- {group} had {m['crossWorse']} clips with more crossing samples, {m['gripWorse']} with over 0.5 mm more peak grip error, {m['wristWorse']} with over 5 degrees more wrist bend and {m['slipWorse']} with over 10 mm additional shoe travel.")
    for field in ['crossF','gripF','wristF','slipF','floorMm','left_localStepDeg','right_localStepDeg']:
        high=sorted(rows,key=lambda r:r[field],reverse=field!='floorMm')[:4]
        if field=='crossF' and not high[0][field]:continue
        desc.append('- '+field+' — '+', '.join(f"{r['weapon']} / {r['action']} ({r[field]:.2f})" for r in high))
    desc+=['','Temporal sampling cannot exclude contacts between samples. Full finger closure, dressed collision, cloth, opposing actors, real-time physics throughput, Unity and adoption remain open. Player visuals have no effect on damage.']
    (OUT/'report.md').write_text('\n'.join(desc)+'\n',encoding='utf8')
    (OUT/'results.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    print({k:v for k,v in stats.items() if k!='donors'},flush=True)
    assert sum(get('earlier').values())==310
    assert len(get('focus'))==19
    assert len(get('controls'))==2 and all(v['repeat'] for v in get('controls').values())
    assert len(get('solo'))==4 and len(get('compatibility'))==17
    assert sum(v['attacks'] for v in get('elements').values())==37
    sync=get('synchronization')
    assert len(sync)==6 and sum(v['measured'] for v in sync.values())==5
    for v in sync.values():
        if v['measured']:assert v['film']==v['channel'] and abs(v['actual']-v['expected'])<.021
    for file,route in [('compare.js','compare.js'),('versions.js','versions.js'),('references.js','references.js'),('compare.html','compare'),('index.html',''),('exchange.js','exchange.js')]:
        with urlopen(BASE+'/'+route,timeout=25) as res:
            assert hashlib.sha256(res.read()).hexdigest()==sha(HERE/file)
        files.append(HERE/file)
    for mask in ['poles_e*.py','poles_e*.cjs','poles_f*.py','poles_f*.cjs','poles_f.md']:
        files.extend(HERE.glob(mask))
    files.extend(OUT/name for name in ['earlier.json','focus.json','sources.csv','comparison.csv','report.md','results.json','synchronization.json','players.json','solo.json','controls.json','elements.json','compatibility.json','draftF.json','sourceF.json','progress.log'])
    tmp=OUT/'two-hand-F.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for item in files:z.write(item,item.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(tmp) as z:
        for item in files:assert hashlib.sha256(z.read(item.relative_to(ROOT).as_posix())).hexdigest()==sha(item)
    tmp.replace(OUT/'two-hand-F.zip')
    print('Verified',len(files),sha(OUT/'two-hand-F.zip'))

if __name__=='__main__':build()
