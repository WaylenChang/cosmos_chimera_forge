from clearance import selfcheck
from readback import get
from mount import *
import seal
import csv,zipfile

def limb(t,p):
    joints=[8,9,13,14,31,32,36,37]
    dirs=unit(p[:,joints]-p[:,[PARENTS[j] for j in joints]])
    # Match the real, potentially non-uniform, animation time. Suppress both rest length and DC offset.
    samples=np.stack([np.interp(np.linspace(0,t[-1],61),t,v) for v in dirs.reshape(len(t),-1).T],1)
    return samples-samples.mean(axis=0)

def diff(x,y):
    return round(float(np.mean(np.square(x-y))**.5),7)
def measure():
    for i,act in enumerate(actors):
        stem=act['stem']
        for role in ids:
            normalized={v:limb(*get(v,stem,role)[:2]) for v in ['oldA','oldB','A','B']}
            distances={a+'_'+b:diff(normalized[a],normalized[b]) for a,b in [('A','oldA'),('A','oldB'),('B','oldA'),('B','oldB'),('B','A')]}
            assert min(distances.values())>1e-6,(stem,role,distances)
            clear={v:selfcheck(v,i,role) for v in ('A','B')}
            yield i,role,distances,clear
        if (i+1)%10==0:print('Rechecked old and new banks',i+1,flush=True)
sys.path.insert(0,str(ROOT/'tools/acg-character'))
import motion_source_coverage as cov

def readjson(file):
    return json.loads((OUT/file).read_bytes())
def save(file,obj):
    tmp=(OUT/file).with_suffix('.partial')
    tmp.write_text(json.dumps(obj,indent=1,ensure_ascii=False,allow_nan=False),encoding='utf8')
    tmp.replace(OUT/file)
def segment(k):
    group,a=source[k];doc,raw,off=files[group]
    ids={s['input'] for s in a['samplers']}
    idx=max(ids,key=lambda i:doc['accessors'][i]['count'])
    acc=doc['accessors'][idx];view=doc['bufferViews'][acc['bufferView']]
    t=np.frombuffer(raw,'<f4',acc['count'],off+view.get('byteOffset',0)+acc.get('byteOffset',0))
    assert np.allclose(t,np.arange(len(t))/24,atol=1e-5)
    return dict(clip=k,file='sources/'+group+'.glb',sha256=pins[group],source_fps=24,
                start0=0,end0=len(t)-1,seconds=duration(k),license='CC0',url=origin+group+'.glb')
def mkmap(i,role,details):
    f=families[i];ks=schedule(i,role)
    if role not in ('idle','run'):ks=ks+schedule(i,'idle')
    segments=[segment(k) for k in ks]
    r=dict(segments[0])
    r['segments']=segments
    r['match']=dict(transfer='KayKit keyframed family adaptation with authored weapon and IK',
        axes='metres, Y up and Z forward on target',actor='Rig_Medium',sourceClock='0-based inclusive, 24 Hz',
        mirror=f=='fist' and role=='follow' or f=='pistols' and i%2==0,
        entry='run to action at phase .245 to .36' if role=='follow' else 'single',
        bowJoin='draw to release at phase .54 to .60' if f=='bow' and role in ('attack','follow') else None,
        blend='native cycle' if role in ('idle','run') else 'with stance at entry and recovery',
        loadout=actors[i]['stem'],clip=role,keys=details)
    r['regions']=dict(root='fixed origin',hips='scaled translation with keyed travel',
        trunk='T-pose transfer with authored turns',head='retargeted with reduced turn',
        shoulders='chest-led',elbows='two-link IK with pole',wrists='grip constraints or authored release',
        fingers='designed, static on sustained holds',legs='retargeted' if role=='run' else 'stepped foot goals, IK',
        feet='retargeted' if role=='run' else 'authored supports',neck='reduced retarget')
    return r
def inventory():
    records={}
    for ver in ('A','B'):
        manifest=readjson(ver+'/manifest.json')
        checks=readjson(ver+'-check.json')
        assert checks['sha256']==sha(OUT/ver/'manifest.json')
        assert checks['files']==readjson(ver+'-play.json')['files']
        for n,row in enumerate(manifest['rows']):
            path=OUT/ver/(row['stem']+'.glb')
            digest,bones,tracks=cov.measure(path)
            assert digest==checks['files'][n]==row['sha256'] and BONES==bones and set(tracks)==set(ids)
            if ver=='B':assert row['parent']==sha(OUT/'A'/path.name)
            for role,d in tracks.items():
                active=[k for k,v in d['rotation_span_deg'].items() if v>.01]
                assert len(d['rotation_span_deg'])==53 and len(active)>4
                records.setdefault(row['clips'][role]['id'],{})[ver]=dict(
                    track=d['track_hash'],glb=ver+'/'+path.name,sha256=digest,active=len(active),
                    fingerRotation=sum(bool(cov.FINGER.fullmatch(k)) for k in active))
        print('Skeleton activity',ver,len(records),flush=True)
    assert len(records)==360 and all(x['A']['track']!=x['B']['track'] for x in records.values())
    return records
special={
    'chain':'鎖鐮甩鏈與收回，繩長與右手收力為手工控制',
    'boom':'回力鏢離手、回旋與迎接，回程與握點為推定',
    'sling':'投石索迴旋、囊袋與投石分離為手工控制',
    'harpoon':'魚叉繩索、回拉和肩部反力為手工控制',
    'blow':'吹管口距、口型與吹氣時點未有專用動捕'}
edits=dict(attack='蓄力、轉髖、出手、制動',follow='跑入銜接、重心轉移、追擊煞停',
    guard='站距與持械角度',block='承重、退讓與回穩',parry='反向轉體與外撥',
    evade='先移重心、錯步後撤、落地回穩',hit='衝擊與復位',run='胸髖反向轉動',idle='呼吸與持械穩定')
def main():
    from refine import approved
    seal.verify()
    approved()
    ex=readjson('exchange.json')
    assert sum(ex[v]['n'] for v in 'AB')==16000 and ex['comparisons']==240
    activity=inventory()
    names=dict(zip(ids,labels));mappings={};public=[];diffs=[];heads=[];used=set()
    ab={v:{r['id']:r for r in readjson(v+'-check.json')['rows']} for v in 'AB'}
    for i,role,dist,clr in measure():
        act=actors[i];stem=act['stem'];key=act['ids'][role];f=families[i]
        row=mkmap(i,role,activity[key]);mappings[key]=row
        used.update(s['clip'] for s in row['segments'])
        assert all(tr[1]>.08 for tr in clr.values()),(key,clr)
        heads.extend([dict(bank=v,id=key,prop=x[0],weightedMetres=x[1],frame=x[2]) for v,x in clr.items() if x[0]!='none'])
        diffs.append(dict(id=key,role=role,**dist))
        donors=' + '.join(schedule(i,role))
        view=f'http://127.0.0.1:19831/compare?weapon={stem}&role={role}' if role in ids[1:7] else f'http://127.0.0.1:19831/?weapon={stem}&version=B'
        row['adaptation']=special.get(f,'依武器配置設計持械和手腳約束')
        public.append({'配置':act['label'],'類型':names[role],'動作 ID':key,'A 主來源':donors,'A 手工調整':row['adaptation'],
            'B 精修':edits[role],'A 對舊 B 擺動 RMS':dist['A_oldB'],'B 對舊 B 擺動 RMS':dist['B_oldB'],
            'B 對 A 擺動 RMS':dist['B_A'],'B 對 A 位置 RMS mm':ab['B'][key]['poseRmsMm'],'比較':view})
    assert len(public)==len(mappings)==360
    save('mapping.json',mappings)
    save('coverage.json',dict(source='KayKit Character Animations 1.1 — CC0',files=readjson('sources.json'),
        authored='同類動作重定向，手臂、手指、武器及腳步另行設計。沒有從舊版或參考影片複製動作。',
        jointOrder=BONES,donors=sorted(used),rows=public))
    with (OUT/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(public[0]));w.writeheader();w.writerows(public)
    stats={v:dict(manifest=sha(OUT/v/'manifest.json'),count=len(ab[v]),
        browser=readjson(v+'-play.json')['live'],maxJointStepDegrees=max(s['angle'] for s in ab[v].values()),
        minimumFloorMetres=min(s['foot'] for s in ab[v].values()),
        maxTwoHandSolverResidualMetres=max(s['grip'] for s in ab[v].values()),
        nearestPropSample=min((x for x in heads if x['bank']==v),key=lambda x:x['weightedMetres'])) for v in 'AB'}
    md=dict(configurations=len(actors),perBank=len(public),corePerBank=sum(x['role'] in ids[1:7] for x in diffs),
        donors=len(used),legacyFiles=len(readjson('legacy.json')),bank=stats,
        method='RMS of mean-centred world unit directions of both forearms, upper arms, thighs and shins on 61 matched normalized timestamps. No translation, bone length or constant offsets.',
        minimum={k:min(d[k] for d in diffs) for k in ['A_oldA','A_oldB','B_oldA','B_oldB','B_A']},
        exclusions='Head screen uses weighted vertex distances only. The timing simulator uses target capsules. No production mesh, full contact, cloth, cancel, buffering, Unity or adoption approval.',
        exchange=ex,limbDifferences=diffs)
    save('checks.json',md)
    print('Core',md['corePerBank'],'sources',len(used),'min',md['minimum'])
    paths=['sources.json','mapping.json','comparison.csv','coverage.json','checks.json','legacy.json','exchange.json','sources/kaykit.txt']
    paths+=['sources/'+k+'.glb' for k in pins]
    for v in 'AB':
        paths+=[v+'-check.json',v+'-play.json',v+'/manifest.json']
        paths+=[v+'/'+a['stem']+'.glb' for a in actors]
    tmp=OUT/'combat-rebuilt-AB.partial'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
        for path in paths:archive.write(OUT/path,path)
        for name in ['direction.json','README.md','reference-gaps.md']:archive.write(HERE/name,name)
    with zipfile.ZipFile(tmp) as archive:
        assert archive.testzip() is None
        for v in 'AB':
            for row in readjson(v+'/manifest.json')['rows']:
                assert hashlib.sha256(archive.read(v+'/'+row['stem']+'.glb')).hexdigest()==row['sha256']
    dest=OUT/'combat-rebuilt-AB.zip'
    tmp.replace(dest)
    (OUT/'package.sha256').write_text(sha(dest)+'  '+dest.name+'\n',encoding='utf8')
    print('Verified zip',dest.stat().st_size,sha(dest))
if __name__=='__main__':main()

