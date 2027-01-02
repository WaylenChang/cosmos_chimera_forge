"""Read only the verified J banks, audit receipts and matching browser receipts."""
from pathlib import Path
from urllib.request import urlopen
import csv,json,hashlib,struct,math,statistics,zipfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
BASE=ROOT/'.local/rebuild40'
DIR=BASE/'poles/J'
STEMS=['staff_2h','scythe','spear_2h','banner_2h','axe_2h','axe_hammer_2h','sword_2h']
url='http://127.0.0.1:19831/'
def sha(data):return hashlib.sha256(data).hexdigest()
def read(f):return json.loads(f.read_bytes())
def meta(f):
    with f.open('rb') as fp:
        fp.seek(12);n,_=struct.unpack('<II',fp.read(8))
        return json.loads(fp.read(n))
def table(name,rows):
    keys=dict.fromkeys(k for row in rows for k in row)
    with (DIR/name).open('w',newline='',encoding='utf-8-sig') as fp:
        ds=csv.DictWriter(fp,fieldnames=keys);ds.writeheader();ds.writerows(rows)
def summary():
    results={};rows=[];ports=[];assets=[DIR/'continuous.json',DIR/'replay-links.json']
    replays=read(DIR/'continuous.json')
    assert len(replays)==4 and all(r['finished'] and r['stop']==1 and not r['reversals'] and not r['remaining'] for r in replays)
    assert sum(len(r['beats'])==9 for r in replays)==2
    for stem in STEMS:
        audit=DIR/(stem+'.json');trace=DIR/('mounted-'+stem+'.json')
        d=read(audit);browser=read(trace)
        f=BASE/'B'/(stem+'_pJ.glb');parent=BASE/'B'/(d['parent']+'.glb')
        assets.extend([audit,trace,f,DIR/(stem+'-join.jpg')])
        assert d['hash']==browser['hash']==sha(f.read_bytes())==sha(urlopen(url+'B/'+f.name).read()),stem
        assert d['oldHash']==sha(parent.read_bytes())
        doc=meta(f);tags=doc['asset']['extras'];clips={a['name']:a['extras'] for a in doc['animations']}
        c=d['cases'];ids={k:e for k,e in clips.items() if not e.get('transition')}
        assert sorted(e['id'] for e in ids.values())==sorted(browser['compare']['ids'])
        assert d['seam'][0]<1e-5 and browser['compare']['seam']<1e-5 and browser['duel']['peak']<1e-5
        assert d['orders']==sum(browser['windows'].values())
        loop={e['route']:k for k,e in ids.items()}
        for k,r in c.items():
            v=clips[k];e=r['after'];b=r['before']
            assert e['samples']==2*v['frames']-1
            compare=url+'compare?view=linkJ&weapon='+stem+'&repeat=0&role='
            link=compare+clips[v['attack']]['route']+'&queue='+clips[v['target']]['route'] if v.get('combo') else compare+r['route'] if k in ids else ''
            out=dict(stem=stem,name=k,id=v['id'],route=r['route'],kind=r['kind'],url=link,depart=r.get('depart'),resume=r.get('resume'),samples=e['samples'])
            for field in ['cost','tipStep','bodyStep','angularStep','tipRms','velocity','step','elbow','crossings','nativeGripMm','halfGripMm','floorMm','soleMm','slip','quietMs']:
                out['parent_'+field]=b[field];out[field]=e[field]
            for field in ['armAccelMm','armJerkMm','hipAccelMm','angle','velocityAt','drawMm','leadMm','buttMm','reachHip']:
                out['parent_'+field]=b.get(field);out[field]=e.get(field)
            out.update(fixedSlip=e.get('fixedSlip'),pairs=e['pairs'],oldEdge=r.get('oldEdge'),newEdge=r.get('newEdge'))
            rows.append(out)
        for a,x in ids.items():
            for b,y in ids.items():
                # A non-attack or a late input takes the actual stance graph.
                seq=[a,*tags['transitions'][x['end']][y['start']],b]
                for l,r in zip(seq,seq[1:]):
                    assert clips[l]['end']==clips[r]['start']
                def peak(v):
                    return max(math.dist(c[l][v]['last'],c[r][v]['first']) for l,r in zip(seq,seq[1:]))
                row=dict(stem=stem,src=a,dst=b,soloPath=' > '.join(seq),soloParentStep=peak('before'),soloStep=peak('after'))
                if x['event'] and y['event']:
                    a1=loop['atk_whirlwind_finish'] if x['end']=='spin' else a
                    b1=loop['atk_whirlwind_start'] if y['start']=='spin' else b
                    if a1!=a and b1!=b:row.update(queued='direct',step=math.dist(c[a]['after']['last'],c[b]['after']['first']))
                    else:
                        k=tags['combinations'][a1][b1]
                        assert clips[k]['attack']==a1 and clips[k]['target']==b1
                        row.update(queued=k,step=max(c[k]['newEdge']),depart=clips[k]['depart'],resume=clips[k]['resume'])
                ports.append(row)
        results[stem]=dict(public=len(ids),actions=len(c),pairs=d['orders'],seam=d['seam'],phase=d['phase'],edge=d['edge'],hash=d['hash'],player=browser['windows'])
    sourceRows=[];movies=read(DIR/'review.json')
    with (BASE/'poles/G/sources.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            v=movies[r['weapon']][r['route']]
            assert v['id']==r['id'] and len(v['rig'])==5
            if r['film']:
                assert v['player']['clip']==r['film']
                r['decodedSeconds']=json.dumps([p['actual'] for p in v['samples']])
                r['playerRange']=json.dumps(v['player']['range'])
            for field in ['compare','rig','queue']:
                r[field]=r[field].replace('sourceG','sourceJ').replace('linkG','linkJ')
            r['adaptation']='J grip, contact, arm and support changes on the I performance. Track and film roles describe the G input stage.'
            sourceRows.append(r)
    assert len(sourceRows)==155
    table('sources.csv',sourceRows)
    assets.extend([DIR/'sources.csv',DIR/'review.json',*DIR.glob('*-atk_*.jpg')])
    table('actions.csv',rows);table('branches.csv',ports)
    assert len(rows)==2485 and sum(1 for r in ports if 'queued' in r)==2650
    review=[]
    for r in rows:
        flags=[]
        if r['crossings']:flags.append('sampled contact')
        if r['floorMm']<-.1:flags.append('prop below ground')
        if r['soleMm']<-1:flags.append('sole below ground')
        if r['armJerkMm']>14:flags.append('arm third difference')
        if r['step']>14:flags.append('wrist step')
        if r['step']>r['parent_step']+1:flags.append('increased wrist step')
        if r['elbow']>150:flags.append('elbow swivel')
        if r['slip']>100:flags.append('support travel')
        if r['slip']>r['parent_slip']+1:flags.append('increased support travel')
        if r['tipStep']>r['parent_tipStep']+.5:flags.append('increased tip velocity change')
        if r['armJerkMm']>r['parent_armJerkMm']+1:flags.append('increased arm difference')
        if flags:review.append(dict(notes=', '.join(flags),**r))
    table('review.csv',review)
    with (DIR/'arm-screen.csv').open(encoding='utf-8-sig') as fp:
        high=list(csv.DictReader(fp))
        assert len(high)==len(rows) and all(r['hash']==results[r['stem']]['hash'] for r in high)
    assets.extend([DIR/'review.csv',DIR/'arm-screen.csv',*DIR.glob('*-solve.json')])
    def stats(rs):
        return dict(count=len(rs),samples=sum(v['samples'] for v in rs),contacts=[sum(r[p+'crossings'] for r in rs) for p in ('parent_','')],
            change={k:[statistics.mean(r[p+k] for r in rs) for p in ('parent_','')] for k in ['armJerkMm','armAccelMm','hipAccelMm','tipStep','bodyStep','tipRms','cost','slip','step','quietMs']},
            peaks={k:max((r[k],r['stem'],r['name']) for r in rs) for k in ['tipStep','bodyStep','elbow','halfGripMm','step']},
            worse={k:sum(v[k]>v['parent_'+k]+inc for v in rs) for k,inc in [('crossings',0),('tipStep',.5),('bodyStep',.5),('slip',1),('step',1)]})
    report=dict(families=results,stats={k:stats([r for r in rows if r['kind']==k]) for k in ['public','stance','combo']},paths=len(ports),
        worstSolo=max((row['soloStep'],row['stem'],row['src'],row['dst']) for row in ports))
    (DIR/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    assert len(read(DIR/'details.json'))==9
    assets.extend([DIR/'brake.json',DIR/'support-windows.csv',DIR/'details.json',*DIR.glob('detail-*.jpg'),*DIR.glob('*-arc.json'),*DIR.glob('*-finish.json'),*DIR.glob('*-contact.json')])
    with (DIR.parent/'I/actions.csv').open(encoding='utf-8-sig') as fp:
        h={(r['stem'],r['name']):float(r['parent_slip']) for r in csv.DictReader(fp)}
    gate=[]
    for r in rows:
        parent=h[r['stem'],r['name']]
        if r['slip']>parent+1:
            gate.append(dict(H_mm=parent,I_mm=r['parent_slip'],J_mm=r['slip'],kind=r['kind'],stem=r['stem'],name=r['name'],url=r['url']))
    if gate:
        table('remaining-vs-H.csv',gate)
        assets.append(DIR/'remaining-vs-H.csv')
    from index_j import index
    index()
    assets.extend([DIR/'index.html',HERE/'review.html'])
    assets+=[DIR/f for f in ['summary.json','actions.csv','branches.csv']]
    assets+=list(HERE.glob('*.py'))+list(HERE.glob('*.cjs'))+list(HERE.glob('*.md'))
    assets+=[HERE.parent/f for f in ['compare.js','versions.js','G/check_g.py']]
    assets+=[ROOT/'tools/acg-character/check_poles_handoff.py',*(DIR/'before').glob('*')]
    assets=list(dict.fromkeys(assets))
    dest=DIR/'J-review.zip'
    with zipfile.ZipFile(dest.with_suffix('.partial'),'w',zipfile.ZIP_DEFLATED,compresslevel=2) as out:
        for f in assets:out.write(f,f.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(dest.with_suffix('.partial')) as archive:
        for f in assets:assert sha(archive.read(f.relative_to(ROOT).as_posix()))==sha(f.read_bytes())
    dest.with_suffix('.partial').replace(dest)
    print(len(rows),len(ports),sha(dest.read_bytes()),report['worstSolo'])
    print(report['stats'])
if __name__=='__main__':summary()



