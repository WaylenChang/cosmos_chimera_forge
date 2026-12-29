"""775 offline, explicit distinction between available film and selected controller input."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
import csv,json,re
import motion727_evidence as prior
P=prior.P
T=Path(__file__).parent
OUT=P/'motion775'
D,C=prior.D,prior.C
UP={x['clip']:x for x in C('765/actions')}
OLD={x['clip']:x for x in C('727/coverage')}
CAND={'chr_weapon_draw':769,'chr_weapon_sheathe':769,'chr_crouch_block':770,'chr_atk_sword_1h_front':771}
JOIN=' | '
join=lambda v:JOIN.join(sorted(set(x for x in v if x)))
def urls(g):
    return set(re.findall(r'https?://[^\s"<>]+',json.dumps(g)))
def films(k,f,sel):
    u=set()
    for i in f.split(JOIN):
        path=P/i
        if path.suffix=='.csv':
            rows=list(csv.DictReader(path.open(encoding='utf-8-sig')))
            for r in rows:
                if r.get('clip',k)==k and ('596/' not in i or r['source']in sel.split(', ')):u.update(urls(r))
            continue
        if not path.is_file() or 'pose.json' in i:continue
        d=json.loads(path.read_text('utf-8-sig'))
        if 'landmarks' in i:
            g=d['events'].get(k,[])
            if isinstance(g,dict) and 'one_hand_shield' in g:g=g['one_hand_shield']
        elif '459/' in i:g=[x for x in d['records'] if x['clip']==k and x['shot']in sel.split(', ')]
        elif '519/' in i:g=[d[n]for n in sel.split(', ')]
        elif '487/' in i:g=[x for x in d if x['id']==k]
        else:g=d
        u.update(urls(g))
    return u
def script(n,k):
    options=list(T.glob(f'motion{n}_*.py'))
    names=[a.name for a in options if not any(f'_{v}' in a.name for v in ['check','view','audit','room','review','test','prop','verify','stage','study','video','contact','finger','capture','event','feet'])]
    want=[i for i in names if i.endswith(('_body.py','_solve.py','_build.py','_candidate.py'))]
    if n==746:want=['motion746_advance.py','motion746_body.py']
    if n==757:want+=['motion742_body.py','motion610_body.py']
    if n==763:want+=['motion752_body.py']
    if n in (743,748):want+=['motion732_body.py']
    return join(want or names)
def row(k):
    old=OLD.get(k,{})
    a=UP.get(k)
    n=int(a['design']) if a else CAND.get(k)
    hist=old.get('applied','')
    arm=old.get('arm_file','')
    file=old.get('body_file','')
    note=old.get('limitations','')
    count=int(old.get('applied_chain',0))
    frames=int(old.get('applied_frames',0))
    part=any(int(old.get('applied_'+j,0)) for j in ['shoulder','elbow','wrist'])
    sel=old.get('baseline_selection','')
    u=films(k,hist,sel) if hist else set()
    state='prior727'
    proxy=False
    trace='Historical applied-side counts. No new controller replay.'
    grade='prior track comparison'
    if n:
        state='765'if a else '772'
        candidates=sorted((P/f'motion{n}').rglob(k+'*.npz'),key=lambda p:-p.stat().st_size)
        picks=[q for q in candidates if (not a and 'body'in q.parts or a and sha256(q.read_bytes()).hexdigest()==a['source_npz_sha256'])]
        file=arm=picks[0].relative_to(P).as_posix()if picks else ''
        grade=('765 SHA match' if a else '772 candidate integrated')if picks else 'missing'
        trace='Existing measured set. Only a subset drives the new controls.'
    if n==731:
        src=[z for z in C('731/links') if z['clip']==k]
        take={(z['source'],z['frame'])for z in src}
        refs=[z for z in C('646/observations')if (z['source'],z['frame30'])in take and z['clip']==k]
        count=frames=len({(r['source'],r['frame30']) for r in refs})
        hist='motion646/observations.csv | motion731/links.csv'
        u=urls(refs)
        note='Tentative screen-side labels. Active side assignment may be mirrored.'
        trace='731 links select limb vectors by source and frame.'
    if n==740:
        data=D('740/evidence')['traces'][k]
        frames=len(data);count=0;part=any(any('elbow'in z or 'wrist'in z for z in q['pts'])for q in data)
        hist='motion503/landmarks.json | motion740/evidence.json'
        u=films(k,'motion503/landmarks.json','')
        trace='740 traces omit shoulders. Project and wait elbow offsets supply shared normalization.'
        note='The retained cue set does not establish a complete local arm at impact.'
    if n in (743,748):
        v=D(f'{n}/design')[k.removeprefix('chr_atk_ranged_') if n==743 else k]
        data=v.get('traces',v.get('paper',[]))
        count=sum(bool(q.get('A')or q.get('B'))for q in data)
        frames=len(data);u=urls(data)
        hist=f'motion647/observations.csv | motion{n}/design.json'
        trace='647 shoulder, elbow and wrist triples retained by pistol controller.'
        proxy=True
        note='Gun and sword view. No confirmed dual switching, revolver or wand take.'
        if n==743 and '_line_'not in k:
            ref='chr_atk_cannon_2h_'+k.split('_')[-2]
            hist+=' | motion603/landmarks.json'
            u.update(urls(D('603/landmarks')['events'][ref][0]))
            trace+=' Secondary muzzle and elbow rise from 603.'
    if n in (752,763,747):
        proxy=True
        if n==747:
            x=D('747/evidence')
            frames=len(x['observed']);count=sum(all('right_'+b in r['points']for b in ['shoulder','elbow','wrist'])for r in x['observed'])
            u={x['source']};hist='motion603/landmarks.json | motion747/evidence.json'
            trace='Near arm and bore lift drive response.'
        else:
            x=D(f'{n}/'+k);u={x['clip']}
            refs=[r for r in C('647/observations')if r['clip']==k]
            if x['supplement']:u.update(urls(refs))
            count=len(set(z['f30']for z in x['supplement']))
            frames=len(x['frames'])+count
            hist='motion603/landmarks.json | '+('motion647/observations.csv | 'if count else '')+f'motion{n}/'+k+'.json'
            trace='603 upper-body drop and elbow spread. Same-side triples only counted from linked 647 lift features.'
        part=True
        note='Shared bowgun or firearm study. Equipment-specific operation and recoil inferred.'
    if n==746:
        if 'sweep'in k:
            rows=[x for x in C('733/observations')if x['clip']==k and x['chain_A']=='1']
            frames=len(rows);count=frames
            hist+=' | motion733/observations.csv'
            trace='Near arm tracks. F46/72 belt and F72/83 wrist differences drive the load and sweep.'
            note='Far arm obscured. Same hammer shot as generic melee.'
        else:
            count=0;part=True;frames=len(D('746/wide/inputs')[k]['poses'])
            trace='746 keyed differences use elbow, wrist or belt. No full chain feature.'
            if 'block'in k:u={D('746/wide/inputs')[k]['url']}
    if n==757:
        trace='610 phase controls via 742, with event locations from 742. Full limb curve input unverified.'
        if k=='chr_atk_dash':
            rows=[x for x in C('648/observations')if x['clip']==k and x['frame']in ('214','224','233','247','258')]
            hist+=' | motion648/observations.csv';u.update(urls(rows));count=len(rows);frames=count
            trace='742 study uses the five 648 shoulder, elbow and wrist vectors.'
    if n==741:
        trace='620 near wrist descent 116–120. Complete chains are only historical observations.'
        count=0;part=True
    if n in (769,770):
        hist=f'motion{646 if n==769 else 648}/observations.csv'
        count=int(old['chain']);frames=int(old['frames'])
        u=films(k,hist,'')
        if n==770:hist+=' | motion561/landmarks.json'
        trace='772 linked to supplement. Counts include sparse observations beyond the selected controls.'
        note='Anatomical side uncertain. Visibility does not establish insertion or contact.'
    if n==771:
        hist='motion771/observations.csv | motion771/reference.json'
        u={D('771/reference')['video']}
        count=1;frames=4;trace='Right shoulder, elbow and wrist at f13 drive ready. F25,27,28 use body or stance.'
        note='Sword wrist obscured at contact. No measured impact chain.'
    if not n:
        n={'chr_shield_break':454,'chr_gather_chop':437,'chr_gather_dig':440}.get(k)or int(re.search('motion([0-9]+)',file).group(1))
    tool=script(n,k)
    if k=='chr_block':tool='motion570_body.py | motion579_stage.py'
    if k=='chr_gather_dig':tool='motion434_dig_body.py | motion441_spade.py';n=441
    if k=='chr_gather_chop':u={'https://commons.wikimedia.org/wiki/File:Wood_chopping_competition_(standing_block_cut).webm'}
    if n==713:tool+=' | motion562_body.py'
    if not u:
        ref=int(re.search(r'motion(\d+)',hist).group(1))
        f=P/('motion695/standoff/README.md' if ref==695 else f'motion{ref}/README.md')
        if f.is_file():
            for line in f.read_text('utf8').splitlines():
                if (ref==434 or ref==596 and k.split('_')[-1] in line or ref==568 and 'live-action reference' in line or ref==654 and line.startswith('- **') and any(s in line for s in ('Grass','Ramp','Wilds')) or ref==694 and line.startswith('|[') or ref==695 and 'demonstration' in line):
                    u.update(re.findall(r'https?://[^ )]+',line))
    if k in ('chr_trap_place','chr_atk_harpoon_reel','chr_sup_war_banner_plant','chr_atk_harpoon_reel','chr_atk_melee_burst'):proxy=True
    status='same_side' if count else 'partial'if part else 'unresolved'
    if proxy:status='proxy'
    return dict(clip=k,state=state,design=n,tier=status,frames=frames,same_side_samples=count,
        source=hist,video=join(u),body_file=file,arm_file=arm,program=tool,verification=grade,
        linkage=trace,limitations=note)
def verify(rows):
    import numpy as np
    def sample(path):
        raw,d,a=prior.read(path)
        result={}
        for clip in d['animations']:
            slots={}
            result[clip['name']]=slots
            for c in clip['channels']:
                b=d['nodes'][c['target']['node']]['name']
                if c['target']['path']=='translation' and b=='Hips':b='hip'
                elif c['target']['path']!='rotation':continue
                sampler=clip['samplers'][c['sampler']]
                slots[b]=(a(sampler['input']).ravel().copy(),a(sampler['output']).copy())
        return result
    current=sample(P/'motion765/Amemori-428-motions.glb')
    final=sample(P/'motion773/Amemori-428-motions.glb')
    assert sha256((P/'motion773/Amemori-428-motions.glb').read_bytes()).hexdigest()==D('773/manifest')['sha256']
    receipts={r['clip']:r for r in C('773/review')}
    from scipy.spatial.transform import Rotation,Slerp
    expanded={}
    previous=sample(P/'astraArt18/fitting/motion723/amemori_sumiha.glb')
    for row in rows:
        k=row['clip']
        body=P/row['body_file']
        assert body.is_file() and (P/row['arm_file']).is_file()
        row['original765']=('motion765/Amemori-428-motions.glb#'+k)
        source=previous.get(k,{})
        if row['state']!='prior727':
            with np.load(body)as q:
                source={s:(q['time'],q[s]) for s in current[k]if s in q}
        match=0;final_count=0
        row['room']=receipts[k]['room']
        row['source_sha256']=sha256(body.read_bytes()).hexdigest()
        row['grid']='full'
        for b,(t,x) in current[k].items():
            if b not in source:continue
            u,y=source[b]
            t2,x2=final[k][b]
            if len(t2)==2*len(u)-1:
                # Independently rebuild the motion745_stage.sample grid. The GLB
                # patch passes float32 source times and computes double midpoints.
                assert k in ('chr_atk_spear_2h_dash','chr_wpn_spear_2h_idle')
                src=u.astype('<f4')
                grid=np.empty(2*len(src)-1,dtype=np.float64)
                grid[::2]=src
                grid[1::2]=.5*(grid[:-1:2]+grid[2::2])
                if b=='hip':
                    values=np.column_stack([np.interp(grid,src,col) for col in y.T])
                else:
                    values=Slerp(src,Rotation.from_quat(y))(grid).as_quat()
                u=grid
                y=values.astype('<f4')
                assert np.isfinite(y).all() and np.all(np.diff(t2)>0)
                dt=np.abs(t2-u)
                error=np.abs(x2-y).max(axis=1)
                if b!='hip':error=np.minimum(error,np.abs(x2+y).max(axis=1))
                assert dt.max()<1.e-7 and error.max()<1.e-6,(k,b,dt.max(),error.max())
                record=expanded.setdefault(k,dict(source=row['body_file'],source_sha256=row['source_sha256'],
                    source_keys=len(src),keys_773=len(u),added_midpoints=len(src)-1,channels={}))
                record['channels'][b]=dict(max_clock_error_s=float(dt.max()),peak_component_error=float(error.max()),
                    peak_midpoint_error=float(error[1::2].max()),worst_key=int(error.argmax()))
                row['grid']=f'full 240 Hz / {len(u)} keys / {len(src)-1} midpoints'
                row['verification']='765 SHA match / 773 all keys including reconstructed 745 midpoints'
            if len(t2)==len(u)and np.allclose(t2,u,atol=1e-6):
                error=np.max(np.abs(y-x2),axis=1)
                if b!='hip':error=np.minimum(error,np.max(np.abs(y+x2),axis=1))
                final_count+=int(error.max()<=1e-5)
            if len(t)!=len(u)or not np.allclose(t,u,atol=1e-6):continue
            err=np.max(np.abs(y-x),axis=1)
            if b!='hip':err=np.minimum(err,np.max(np.abs(y+x),axis=1))
            match+=int(err.max()<=1e-5)
        row['tracks_match_765']=match
        row['tested_tracks']=len(current[k])
        row['tracks_match_773']=final_count
        assert all((P/f).is_file() for f in row['source'].split(JOIN))
        assert all((T/f).is_file() for f in row['program'].split(JOIN))
        if final_count!=len(final[k]):
            row['tier']='unresolved'
            row['verification']+=' / channel mismatch'
    assert len(expanded)==2 and all(len(x["channels"])==54 for x in expanded.values())
    for k,x in expanded.items():
        x['peak_abs_component']=max(t['peak_component_error']for t in x['channels'].values())
        x['peak_clock_s']=max(t['max_clock_error_s']for t in x['channels'].values())
        print(k,x['keys_773'],x['added_midpoints'],x['peak_abs_component'],x['peak_clock_s'])
    (OUT/'midpoints.json').write_text(json.dumps(dict(library_sha256=D('773/manifest')['sha256'],clips=expanded),indent=2))
    print(Counter((r['state'],r['tracks_match_765'],r['tracks_match_773']) for r in rows))
    for row in rows:
        k=row['clip']
        score='P3';task='Retain linkage. Confirm contact-side visibility during later review.'
        if row['tier']=='unresolved':score='P0';task='Recover the missing source or resolve the track mismatch.'
        elif k in ('chr_atk_sword_2h_front','chr_atk_sword_2h_sweep','chr_atk_melee_sweep'):
            score='P0';task='Review 733 shoulder, elbow and wrist intervals against the older solve before obtaining new footage.'
        elif k in ('chr_atk_sword_1h_front','chr_atk_axe_hammer_2h_front','chr_atk_melee_front','chr_atk_spear_2h_dash','chr_atk_spear_2h_front','chr_atk_spear_2h_sweep','chr_atk_scythe_reap'):
            score='P0';task='Resolve a working-side shoulder, elbow and wrist through attack contact and drive the solve from those cues.'
        elif row['tier']=='proxy':score='P1';task='Find the actual equipment and action with a visible working arm. Retain the proxy until then.'
        elif row['tier']=='partial':score='P1';task='Identify missing same-side joints at use and recovery. Recheck original phase first.'
        elif int(row['same_side_samples'])<3:score='P2';task='Extend short arm observation to adjoining frames.'
        row['priority']=score
        row['next_step']=task

def main():
    OUT.mkdir(exist_ok=True)
    rows=[row(k)for k in sorted(OLD.keys()|UP.keys())]
    assert len(rows)==124
    verify(rows)
    with (OUT/'coverage.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader();writer.writerows(rows)
    queue=sorted([r for r in rows if r['priority']!='P3'],key=lambda x:(x['priority'],x['clip']))
    with (OUT/'queue.csv').open('w',encoding='utf-8-sig',newline='')as f:
        names=['clip','priority','tier','source','video','program','next_step']
        writer=csv.DictWriter(f,fieldnames=names,extrasaction='ignore')
        writer.writeheader();writer.writerows(queue)
    count=Counter(r['tier']for r in rows)
    p0=[r['clip'] for r in queue if r['priority']=='P0']
    assert all(r['tracks_match_773']==54 for r in rows)
    (OUT/'README.md').write_text(f"""# 775 | Equipped motion provenance on the 773 library

[Coverage](coverage.csv) covers 124 equipped IDs from the 218-clip motion773 library, player 772. [Queue](queue.csv) gives the next actions. Run tools/acg-character/motion775_sources.py offline. No new recordings were collected.

## File checks

The 773 animation library SHA-256 matches its manifest. For all 124 rows, 54 channels match on the source key grid. This compares hip translation and 53 local rotations with quaternion sign equivalence and a 1e-5 component tolerance. The two upsampled spear clips also pass the independent [240 Hz check](midpoints.json). The dash has 217 keys including 108 midpoints. The idle has 473 keys including 236 midpoints. Every one of the 54 channels was checked at each time. Motion745's sampler rule was reconstructed with float32 source times, double-precision half-steps, linear hip interpolation and quaternion SLERP before float32 conversion. The maximum absolute component difference was 2.23e-16 or less and the largest clock difference was below 5.97e-8 seconds. The 18,576 additional channel samples all passed 1e-6 component and 1e-7 second limits. Each referenced local observation, program, arm and body path exists. Program names are relative to tools/acg-character, data to Art/_incoming.

- 78 prior727 rows match motion723. The original arm and trunk source attribution remains the historical 727 channel comparison. The current test compares the two GLBs. The source hash identifies the local body artifact. The listed tool may only be a downstream solver or correction wrapper.
- 42 rows from motion765/actions.csv match the declared NPZ SHA-256 and the 773 channels. The five added firearms are included.
- Four rows marked 772 are integrated. The 769 draw and stow, 770 crouch block and 771 sword front NPZs match all 54 channels on 773. The tracks_match_765 column retains the prior package comparison and shows the earlier differences. A few matching components alone do not imply the same action.

## Reading the evidence

|Tier|Rows|Meaning|
|---|---:|---|
|same_side|{count['same_side']}|At least one selected or historically linked observation contains a shoulder, elbow and wrist on one screen limb.|
|partial|{count['partial']}|A joint, body or tool cue informs the design. A complete same-arm contribution remains unverified.|
|proxy|{count['proxy']}|A related action, weapon or shared firearm reference informs the design. This overrides the arm count.|
|unresolved|{count['unresolved']}|No sufficient link or a channel mismatch was identified.|

This is an evidence index. A same-side label does not guarantee an anatomical side, continuous footage, simultaneous bilateral motion, coverage of impact, complete 3D capture or direct joint-by-joint retargeting. Counts refer to the linked observation set or a documented subset. They are not the number of 428 animation keys or a measure of motion quality. An unknown working side or obscured frame remains unknown. URL lists may include the source page as well as its movie or comparison views. Historical links were not independently downloaded or retested. A rigidly matching exported skeleton does not verify the original pose reading.

The 771 sword front uses one right-arm triple for the ready pose at f13. The sword wrist is unclear from f25. The 740 spear evidence filters out shoulders and derives common adjustments from project and wait observations. The 752 and 763 firearm controls use torso drop and shoulder/elbow spread from 603. Only linked 647 triples count toward those rows. Reused bowgun shots cannot establish the handling specific to a rifle, revolver or launcher. In 746 the hammer sweep uses measured 733 wrist and belt shifts. Counting the linked near-arm series does not imply all its joints were targets.

## First follow-ups

{len(p0)} P0 IDs are {', '.join(p0)}.

Review the existing 733 greatsword and hammer readings first. For the remaining attack gaps, establish an identifiable working arm at contact and a neighboring frame. Record the actual side, target and confidence before the next solve. P1 includes apparatus substitutions and partial observations. P2 is short coverage. P3 is a retained link with no immediate change requested. This review makes no game adoption, clothing, collision or live playback decision.
""",encoding='utf8')
    for key in ['state','tier','verification']:print(key,Counter(r[key]for r in rows))
    for key in ['video','program','body_file']:print(key,[r['clip']for r in rows if not r[key]])
if __name__=='__main__':main()
