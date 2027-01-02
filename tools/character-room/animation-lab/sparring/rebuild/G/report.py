"""Export one row per public action and actual connector. Archive local review evidence."""
from sources import *
import csv,zipfile,statistics,re
from urllib.request import urlopen
BASE='http://127.0.0.1:19831'
HERE=Path(__file__).resolve().parent
def read(name):return json.loads((G/(name+'.json')).read_bytes())
def table(name,rows):
    with (G/name).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader();out.writerows(rows)
def mean(a):return round(statistics.mean(a),3)
def worst(a):return round(max(a),3)
def travel(r,mask='actualMm'):return max(v[mask] for v in r['shoes'].values())
def speed(r):return max(v['localStepDeg'] for v in (r['movement']['left'],r['movement']['right']))
def report():
    controls=read('players');movies=read('review');solo=read('solo');fx=read('elements')
    live=json.load(urlopen(BASE+'/reference.json'))['films']
    assets=[];sources=[];rows=[];takes={};angles={};per={};orders=0
    for stem in FAMILIES:
        data=read(stem+'-audit')
        old=json.loads((G.parent/'F'/(stem+'-audit.json')).read_bytes())
        assert data['hashes']['G']==controls[stem]['digest']==read('sourceG')[stem]['digest']
        assert data['hashes']['O']==read('draftG')[stem]['digest']
        assert data['orders']==controls[stem]['compare']['pairs']
        assert solo[stem]['count']==len(data['public'])==len(movies[stem])
        orders+=data['orders']
        for stage in ['O','G']:
            f=path(stem,stage);assert sha(f)==data['hashes'][stage];assets.append(f)
        bank=load(path(stem,'G'));extras={v['name']:v['extras'] for v in bank['animations']}
        public={r['route']:r for r in extras.values() if not r['transition']}
        for role,entry in public.items():
            ref=movies[stem][role];m=entry['motion'];v=m['video'] or {};cue=entry.get('videoCue')
            assert ref['id']==entry['id'] and ref['cue']==cue and len(ref['rig'])==5
            if cue:
                assert ref['player']['clip']==cue[0] and len(ref['samples'])>=4
            if v:
                assert max(v['weight'])>0 and ref['track']==v['clip']
            direct=[r for r in m['tracks'] if 'file' in r]
            for a in direct:
                assert not re.search('sword|axe|golf',a['name']+' '+a['file'],re.I)
                takes[a['name']]=a['sha256']
            inputs=' | '.join(f"{r['name']} {min(r['clock']):.3f}-{max(r['clock']):.3f}s"+(' mirror' if r['mirrored'] else '') for r in direct)
            parents=' | '.join(r['entry'] for r in m['tracks'] if 'entry' in r)
            link=BASE+'/compare?weapon='+stem+'&role='+role
            gap='No continuous verified matching film. '
            if stem=='banner_2h':gap+='Spear analogy only. Missing banner and cloth.'
            elif stem=='staff_2h':gap+='Missing continuous monk footwork, staff/palm exchange and catch.'
            elif stem=='scythe':gap+='Missing two-hand harvest with readable cutting edge and recovery.'
            else:gap+='Missing continuous rear-hand, support and recatch evidence.'
            if 'roll' in role or 'jump' in role:gap+=' Unverified entry, footwear and landing.'
            if role.startswith(('adv_','wpn_','def_','hit_')):gap='Missing full action with this prop and stance.'
            cueName=cue[0] if cue else ''
            sources.append(dict(weapon=stem,route=role,id=entry['id'],label=entry['label'],duration=entry['duration'],
                eventTick=entry['event'].get('tick',''),beats=entry.get('beats',[]),entry=entry.get('entry',[]),
                directInputs=inputs,phaseInputs=parents,phases=entry.get('phases',[]),
                licenses=' | '.join(sorted({r['license'] for r in direct})),donorHashes=' | '.join(r['sha256'] for r in direct),
                film=cueName,filmRole='partial estimate' if v else 'composite, see children' if entry.get('phases') else 'reference only' if cue else 'missing',
                sourceSeconds=v.get('seconds',''),frames=v.get('frameRange',''),observedFrames=v.get('visibleArmFrames',''),
                filmHash=v.get('sha256',''),filmUrl=live[cueName]['url'] if cue else '',clockOrigin=live[cueName].get('origin','') if cue else '',
                playerRange=ref.get('player',{}).get('range',[]),decodedSeconds=[round(z['actual'],4) for z in ref.get('samples',[])],
                gap=gap,rig=link+'&view=sourceG&rig=1&rate=0.5',compare=link+'&view=sourceG&film='+cueName+'&sync=event&rate=0.5' if cue else '',
                queue=link+'&view=linkG&queue=atk_dash&repeat=0' if entry['event'] else ''))
        for group in ('public','transitions'):
            for k,r in data[group].items():
                b=old[group][k];e=public[k] if group=='public' else extras[k]
                rows.append(dict(weapon=stem,kind=group,route=k,id=e['id'],attack=e.get('attack',''),target=e.get('target',''),
                    depart=e.get('depart',''),resume=e.get('resume',''),samples=r['samples'],contacts=r['crossingSamples'],details=r['contacts'],
                    floorMm=r['minWeaponMm'],nativeGripMm=r['nativeGripMm'],halfGripMm=r['midGripMm'],FgripMm=b['midGripMm'],
                    FtravelMm=travel(b),travelMm=travel(r),fixedTravelMm=travel(r,'fixedMm'),shoes=r['shoes'],Fwrist=max(b['wristDeg']),
                    wrist=max(r['wristDeg']),Fstep=speed(b),step=speed(r),elbow=max(i['swivelDeg'] for i in r['bend']),
                    halfStep=max(i['maxHalfStep'] for i in r['bend']),thumb=r['thumbDot'],reach=r.get('newHit',''),
                    relativeMotionDeg=r.get('fromFdeg',''),pitch=r.get('pitchRangeDeg',''),chestYaw=r.get('yawRangeDeg','')))
        per[stem]=dict(hashes=data['hashes'],worstSeam=data['worstSeam'],orders=data['orders'],
                       film=sum(bool(r['video']) for r in data['sources'].values()),attacks=sum(bool(r['event']) for r in public.values()))
        for role in ['atk_whirlwind_loop','atk_reap','atk_front','atk_dash','atk_roll_backward','def_parry']:
            if role not in public:continue
            r=data['public'][role]
            angles[stem+' '+role]=dict(impact=r['newHit'] if 'newHit' in r else None,travel=travel(r),Ftravel=r['priorSlipMm'],
                                      wrist=r['wristDeg'],step=speed(r),pitch=r['pitchRangeDeg'],yaw=r['yawRangeDeg'])
        assets.append(G/(stem+'-audit.json'))
    windows=read('links')['windows']
    assert sum(sum(r.values()) for r in windows.values())==orders
    assert len(rows)==1318 and len(sources)==155 and orders==1407
    assert sum(r['samples'] for r in rows)==231498
    assert sum(v['attacks'] for v in fx.values())==37
    table('sources.csv',sources);table('comparison.csv',rows)
    summary=dict(families=per,orders=orders,donors=takes,filmComparisons=sum(bool(r['film']) for r in sources),
                 estimated=sum(r['filmRole']=='partial estimate' for r in sources),examples=angles)
    for group in ('public','transitions'):
        groupRows=[r for r in rows if r['kind']==group]
        summary[group]=dict(count=len(groupRows),contacts=sum(r['contacts'] for r in groupRows),samples=sum(r['samples'] for r in groupRows),
            floorMm=min(r['floorMm'] for r in groupRows),peaks={k:worst(r[k] for r in groupRows) for k in ['halfGripMm','nativeGripMm','step','wrist','elbow','halfStep']},
            means={k:mean(r[k] for r in groupRows) for k in ['FtravelMm','travelMm','fixedTravelMm','Fwrist','wrist','Fstep','step']},
            worse={k:sum(r[k]>r['F'+k]+diff for r in groupRows) for k,diff in [('travelMm',1),('wrist',5),('step',1)]})
    dump(G/'summary.json',summary)
    import index_g
    index_g.build()
    assets.append(G/'index.html')
    assets.append(HERE.parents[5]/'tools/acg-character/check_poles_handoff.py')
    assets.extend((G/'before'/name) for name in ('compare.js','references.js','versions.js'))
    assets+=list(HERE.glob('*.py'))+list(HERE.glob('*.cjs'))+list(HERE.glob('*.md'))
    assets+=[HERE.parent/f for f in ['compare.js','references.js','versions.js']]
    assets+=[G/f for f in ['summary.json','comparison.csv','sources.csv','players.json','review.json','solo.json','draftG.json','sourceG.json','elements.json','links.json','sources/LICENSE.txt']]
    dest=G/'G-local-review.zip'
    with zipfile.ZipFile(dest.with_suffix('.part'),'w',zipfile.ZIP_DEFLATED,compresslevel=2) as out:
        for f in assets:out.write(f,f.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(dest.with_suffix('.part')) as check:
        for f in assets:assert hashlib.sha256(check.read(f.relative_to(ROOT).as_posix())).hexdigest()==sha(f)
    dest.with_suffix('.part').replace(dest)
    print('G local review verified',len(rows),orders,summary['estimated'],sha(dest),flush=True)
if __name__=='__main__':
    report()

