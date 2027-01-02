"""Compare the pinned A/B bytes with the C readback, tests and playback frames."""
from poles_c import *
import csv
import zipfile
from poles_pack import summarize

def read(file):
    return json.loads(file.read_bytes())

def aggregate(rows):
    results=summarize(rows)
    return dict(results,worstWristDeg=max(max(r['wristDeg']) for r in rows),
                above90=sum(max(r['wristDeg'])>90 for r in rows),
                above120=sum(max(r['wristDeg'])>120 for r in rows),
                worstElbowDeg=max(max(r['elbowStepDeg']) for r in rows),
                load=sum(r['loadProjection'][0]<.5<r['loadProjection'][1] for r in rows if 'loadProjection' in r))

def main(seal):
    url='http://127.0.0.1:19831/'
    original=WORKP/'two-hand-review.zip'
    assert sha(original)=='cee6691114dc276a8d38c0432a817027d31bcdc838b60dda24c7f544fb4deb07'
    rows=[];cases=[];assets=[];stats={};regressions=[];orders=0;peak=0;total=0
    lines=['# Two-handed melee C','','Local review version for the original 53-joint mannequin. All six families retain the same 828C action IDs, impact samples, cut windows and duration as B. The existing 828C, A, B and R10 banks remain available.',
      '','[A/B/C focus examples](focus.json) · [Playback tests](players.json) · [Per-take CSV](comparison.csv) · [Local job log](progress.log)',
      '','## Playback and intersections','',
      '| Weapon | Views | IDs | Changed | Public A → B → C | Transfers B → C |','|---|---|---:|---:|---:|---:|']
    if seal:
        players=read(CROOT/'players.json');solo=read(CROOT/'solo.json')
        assert len(read(CROOT/'controls.json'))==3
        assert len(read(CROOT/'focus.json'))>=20
    for stem in PROFILES:
        w=Weapon(stem)
        prev=read(WORKP/(stem+'-audit.json'))
        audit=read(CROOT/(stem+'-audit.json'))
        actions=audit['public'];links=audit['transitions']
        assert set(actions)==set(prev['public'])==set(w.rows)
        assert set(links)==set(prev['transitions'])
        assert audit['orders']==prev['orders']==len(w.attacks)**2
        assert max(audit['prefixErrors'])[0]<1e-5
        orders+=audit['orders']
        peak=max(peak,audit['worstSeam'][0])
        edits=read(CROOT/(stem+'-edits.json'))
        total+=len(edits)
        if seal:
            test=players[stem]
            assert test['digest']==audit['hashes']['C'] and test['compare']['pairs']==audit['orders']
            assert test['duel']['peak']<1e-5 and test['compare']['peak']<1e-5
            assert solo[stem]['count']==len(actions) and solo[stem]['peak']<1e-5
        for stage,digest in audit['hashes'].items():
            file=path(stem,stage)
            assert sha(file)==digest
            if seal:
                with urlopen(url+'B/'+file.name,timeout=25) as response:
                    assert hashlib.sha256(response.read()).hexdigest()==digest
            if stage=='C':assets.append(file)
        assets.extend([CROOT/(stem+'-'+suffix+'.json') for suffix in ('edits','audit','wrists')])
        cases.extend((stem,k,False,prev['public'][k]['A'],prev['public'][k]['B'],c,edits.get(w.slot(k),{})) for k,c in actions.items())
        cases.extend((stem,k,True,None,prev['transitions'][k],c,edits.get(k,{})) for k,c in links.items())
        public=[sum(a[stage]['crossingSamples'] for a in prev['public'].values()) for stage in ('A','B')]
        public.append(sum(a['crossingSamples'] for a in actions.values()))
        transfers=[sum(a['crossingSamples'] for a in group.values()) for group in (prev['transitions'],links)]
        comp=url+'compare?zoom=0.78&weapon='+stem
        role='atk_whirlwind_finish' if 'axe' in stem else 'adv_roll_right'
        views=f'[Solo]({comp}&view=refine&role={role}&rate=0.5) · [Queue]({comp}&view=polish&role=atk_roll_backward&queue=atk_whirlwind&repeat=0&rate=0.5) · [Duel]({url}?version=PC&weapon={stem}&opponent={"scythe" if stem!="scythe" else "axe_2h"})'
        lines.append(f"| {stem} | {views} | {len(actions)} | {len(edits)} | {' → '.join(map(str,public))} | {' → '.join(map(str,transfers))} |")
    for i,label,j in [(0,'Public A',3),(0,'Public B',4),(0,'Public C',5),(1,'Transfers B',4),(1,'Transfers C',5)]:
        stats[label]=aggregate([case[j] for case in cases if case[2]==i])
    for stem,k,link,a,b,c,method in cases:
        assert c['crossingSamples']<=b['crossingSamples']
        row=[stem,k,c['id'],'transfer' if link else 'public',method.get('method','B')]
        for item in (a,b,c):
            row+=['']*9 if not item else [item['crossingSamples'],item['nativeCrossings'],item['midGripMm'],item['wristDeg'][0],item['wristDeg'][1],max(item['elbowStepDeg']),distance(item),item['minWeaponMm'],item['minBodyMm']]
        for when in ['before','after']:
            item=c.get(when)
            row+=([item[side][key] for side in ('left','right') for key in ('localStepDeg','peakPalmRollDeg','elbowStepMm')]+[item['tipArcM'],item['minSpanM']]) if item else ['']*8
        rows.append(row+['|'.join(c['contacts'])])
        if a and (b['crossingSamples']>a['crossingSamples'] or distance(b)>distance(a)+.01):
            regressions.append(f"| {stem} / {k} | "+' → '.join(str(r['crossingSamples']) for r in (a,b,c))+' | '+' → '.join(f'{distance(r):.2f}' for r in (a,b,c))+' |')
    assert len(cases)==2142 and orders==2289 and peak<1e-5
    cols='stem route id group method'.split()
    for stage in 'ABC':cols.extend(stage+'_'+v for v in 'samples native gripMm wristL wristR elbowDeg shoeMm weaponFloorMm bodyFloorMm'.split())
    for stage in 'BC':cols.extend(stage+'_'+v for v in 'wristStepL palmRollL elbowMmL wristStepR palmRollR elbowMmR tipArcM minSpanM'.split())
    with (CROOT/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols+['remainingPairs']);writer.writerows(rows)
    scores=dict(orders=orders,edits=total,seam=peak,groups=stats)
    for name,test in {
        'moreCrossingsThanA':lambda a,b,c:a and c['crossingSamples']>a['crossingSamples'],
        'moreCrossingsThanB':lambda a,b,c:c['crossingSamples']>b['crossingSamples'],
        'gripImprovedVsB':lambda a,b,c:c['midGripMm']<b['midGripMm']-.01,
        'gripWorseVsB':lambda a,b,c:c['midGripMm']>b['midGripMm']+.01,
        'wristImprovedVsB':lambda a,b,c:max(c['wristDeg'])<max(b['wristDeg'])-1,
        'wristWorseVsB':lambda a,b,c:max(c['wristDeg'])>max(b['wristDeg'])+1,
        'addedShoeTravelVsB':lambda a,b,c:distance(c)>distance(b)+.01}.items():
        scores[name]=sum(bool(test(*v[3:6])) for v in cases)
    scores['publicPasses']=sum(1 for v in cases if not v[2] and v[-1])
    scores['branchPasses']=total-scores['publicPasses']
    scores['changedTransfers']=sum(len(read(CROOT/(stem+'-wrists.json'))) for stem in PROFILES)
    wraps=list(CROOT.glob('*-twist.json'))
    assets.extend(wraps)
    scores['twistTransfers']=sum(len(read(file)) for file in wraps)
    scores['beyond120BeforeFinal']=sum(max(r['wristDeg'])>120 for stem in PROFILES for r in read(CROOT/'pre-wrist'/(stem+'-audit.json'))['transitions'].values())
    dump(CROOT/'results.json',scores)
    print(json.dumps(scores,indent=1),flush=True)
    lines+=['','An intersection sample counts once per time instant, even with several body regions involved. Both sides use local glTF interpolation with a full forward pass on the original hierarchy. The mesh screen checks the whole weapon against the mannequin at 120 Hz and at every halfway point. Only hand contact against the shaft is excluded.',
    '','| Bank | Samples | Crossings | Clips affected | Worst half-step grip (mm) | Worst wrist angle (deg) | Clips above 120° | Mean shoe travel (mm) |',
    '|---|---:|---:|---:|---:|---:|---:|---:|']
    for k,s in stats.items():
        lines.append(f"| {k} | {s['poses']} | {s['collisionSamples']} | {s['collisionTakes']} | {s['gripMidMm']:.3f} | {s['worstWristDeg']:.1f} | {s['above120']} | {s['avgSlipMm']:.3f} |")
    lines+=['',f"Tested {orders} orders. Changed {total} takes and links. Maximum seam or stance-port component difference was {peak:.3g}. For committed chains the two samples at both ends of each link must agree with the public clips after root travel compensation.",
        '','## Priority clips','','| Weapon and action | Crossings B → C | Grip B → C (mm) | Wrist B → C (deg) |','|---|---:|---:|---:|']
    for stem,k,link,a,b,c,method in cases:
        if (stem=='scythe' and ('roll' in k and not link or k=='link_roll_backward__whirlwind')) or ('axe' in stem and k in ['adv_roll','adv_roll_right','atk_whirlwind','atk_whirlwind_finish','link_roll_right__sweep_r','link_sweep_r__whirlwind','link_dash__jump']) or k=='link_jump_left__sweep' and stem=='staff_2h':
            lines.append(f"| {stem} / {k} | {b['crossingSamples']} → {c['crossingSamples']} | {b['midGripMm']:.2f} → {c['midGripMm']:.2f} | {max(b['wristDeg']):.1f} → {max(c['wristDeg']):.1f} |")
    lines+=['','## Public clips where B added crossings or shoe travel relative to A','',
      '| Weapon and action | Crossings A → B → C | Shoe travel A → B → C (mm) |','|---|---:|---:|',*regressions,
      '','## Tradeoffs and outstanding review','',
      f"Against B, {scores['gripImprovedVsB']} clips reduced peak half-step grip error by over 0.01 mm and {scores['gripWorseVsB']} increased it. Maximum wrist angle fell by over one degree in {scores['wristImprovedVsB']} clips and increased in {scores['wristWorseVsB']}. See the per-hand measurements in the CSV. A small wrist angle by itself does not prove that a pose looks comfortable.",
      '','Grip is radial alignment of the palm centre with the handle. Sliding along the shaft is allowed. Wrist angle compares the forearm direction with the mirrored hand axis. The CSV separates local wrist rotation from roll about the handle and also lists elbow travel. Shoe travel follows the lowest shoe material point when both ends of the interval are within 12 mm of the floor.',
      '']
    for title,score in [('crossings',lambda r:r['crossingSamples']),('half-step grip mm',lambda r:r['midGripMm']),('wrist angle',lambda r:max(r['wristDeg'])),('peak shoe slip mm',lambda r:max(v['peakMm'] for v in r['shoes'].values()))]:
        top=sorted(cases,key=lambda v:-score(v[5]))[:3]
        lines.append('- Highest '+title+' — '+', '.join(f'{v[0]} / {v[1]} ({score(v[5]):.2f})' for v in top))
    lines+=['','This is a motion study. The screen does not certify all inter-frame times, finger pressure, full self-contact, fitted skin or clothing, live physics throughput, opponent contact geometry or Unity. No release pointer has been changed.']
    lines+=['',f"The approximate load projection moves across the middle of the support line on {stats['Transfers C']['load']} transfers in C and {stats['Transfers B']['load']} in B. These are two observations per transfer. They do not measure pressure or stability.",'',
        f"The wrist pass refined {scores['changedTransfers']} transfers. A final check against alternative palm paths and shaft alignment accepted {scores['twistTransfers']} changes. The count with peak wrist angle above 120 degrees moved from {scores['beyond120BeforeFinal']} to {stats['Transfers C']['above120']}."]
    lines+=['','## Remaining large wrist angles','']
    for stem,k,link,a,b,c,method in cases:
        if max(c['wristDeg'])>120:
            lines.append(f"- {stem} / {k} — {max(c['wristDeg']):.1f} degrees, {c['crossingSamples']} crossing samples")
    if stats['Transfers C']['above120']==0:lines.append('No transfer exceeded 120 degrees on this screen.')
    if not seal:return
    (CROOT/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    assets += [CROOT/name for name in ['report.md','results.json','comparison.csv','players.json','controls.json','solo.json','focus.json','progress.log']]
    assets += [CROOT/row['name'] for row in read(CROOT/'focus.json')]
    assets += [Path(__file__).with_name(name) for name in ['poles_c.md','poles_c_wrist.py','poles_c.py','poles_c_job.py','poles_c_check.py','poles_c_report.py','poles_c_focus.cjs','compare.js','versions.js','exchange.js','poles_test.cjs','poles_solo.cjs','poles_controls.cjs']]
    package=CROOT/'two-hand-C.zip'
    tmp=package.with_suffix('.partial')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for file in assets:z.write(file,file.name)
    with zipfile.ZipFile(tmp) as z:
        for file in assets:assert hashlib.sha256(z.read(file.name)).hexdigest()==sha(file)
    tmp.replace(package)
    print(len(assets),'verified',sha(package))
if __name__=='__main__':main('seal' in sys.argv)

