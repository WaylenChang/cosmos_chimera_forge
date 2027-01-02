"""Build the readback ledger and immutable delivery archive."""
from base_af import *
import csv,zipfile
from urllib.request import urlopen
from html import escape
home='http://127.0.0.1:19831/'
def read(f):return json.loads((AF/f).read_bytes())
def csvout(file,rows):
    with (AF/file).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader();out.writerows(rows)
def compare(stem,i,j=''):
    return home+'compare?view='+('linkAF' if j else 'sourceAF')+'&weapon='+stem+'&role='+i+('&queue='+j+'&repeat=0' if j else '')+'&rate=0.5'
def report():
    banks={s:read(s+'.json') for s in STEMS}
    solo=[];edges=[];paths=[]
    for s,d in banks.items():
        assert d['sha']==sha(pathq(s,'AF'))
        for b in ('AD','AF'):
            f=pathq(s,b)
            assert urlopen(home+'B/'+f.name).read()==f.read_bytes()
        for i,v in d['AF'].items():
            a=d['AD'].get(i,{})
            row=dict(stem=s,slot=i,compare=compare(s,i))
            for name in v:row['AF_'+name]=v[name]
            for name in a:row['AD_'+name]=a[name]
            solo.append(row)
        for id,v in d['edges'].items():
            edges.append(dict(stem=s,edge=id,**v))
        for i,j,cut,out,into in d['paths']:
            paths.append(dict(stem=s,first=i,last=j,early=cut or '',recovery=out,entry=into,compare=compare(s,i,j)))
    assert len(solo)==199 and len(paths)==7959 and sum(bool(v['early']) for v in paths)==2186
    csvout('clips.csv',solo);csvout('edges.csv',edges);csvout('paths.csv',paths)
    stats={}
    for b in ['AD','AF','edges']:
        r=[v for d in banks.values() for v in d[b].values()]
        stats[b]={k:sum(v.get(k,0) for v in r) for k in ['samples','slide','lost','fingerFrames','cross','over14']}
        stats[b].update({k:max(v.get(k,0) for v in r) for k in ['peakSlide','grip','wrist','elbow','jerk','pinchGap']})
        stats[b]['inset']=min(v.get('inset',0) for v in r)
        stats[b]['floorMM']=min(v['floorMM'] for v in r)
    stats['minimumRatio']={k:min(r['AF_'+k]/r['AD_'+k] for r in solo if 'AD_'+k in r) for k in ['speed','arc','extent']}
    stats['increases']={k:sum(r['AF_'+k]>r['AD_'+k]+.01 for r in solo if 'AD_'+k in r) for k in ['wrist','elbow','slide']}
    stats['slideIncreasesOver10']=sum(r['AF_slide']>r['AD_slide']+10 for r in solo if 'AD_slide' in r)
    print(json.dumps(stats,indent=1))
    dump(AF/'summary.json',stats)
    (AF/'README.md').write_bytes((Path(__file__).parent/'README.md').read_bytes())
    html="""<!doctype html><meta charset=utf-8><title>Single-hand AF · Frame review</title>
<style>body{background:#102029;color:#e5eeef;font:15px/1.55 system-ui;margin:4vw}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:10px;border-bottom:1px solid #34525b}th{position:sticky;top:0;background:#1d3942}td:first-child,th:first-child{text-align:left}a{color:#86ebcf}tr:hover{background:#203b45}p{max-width:94ch}h1{font-size:32px}small{color:#a4c7d2}</style>
<h1>AD × AF · Single-hand review</h1>
<p>Start with the no-run jump. Follow the forward mass transfer into the bank, the alternating elbows and knees, and the changing tilt of the axis. Both blades turn once in the remaining launch interval and once per sustained loop. The landing strike coincides with foot contact at key 50 of the finish, before the knee settles and the head rises.</p>
<p>Play the same turn twice · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=dual&amp;role=atk_spin&amp;queue=atk_spin&amp;repeat=1&amp;rate=0.5">Dual</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=dagger_wand_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Dagger</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=sword_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Sword</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=sword_shield_guard&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Sword and shield</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=axe_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Axe and shield</a></p>
<p><a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;preset=side&amp;rate=0.5&amp;repeat=1">Takeoff → two repeats → landing</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=dagger_wand_1h&amp;role=atk_rise&amp;queue=attack,atk_front,atk_rise&amp;focus=hilt&amp;rate=0.5&amp;repeat=1">Grip changes under load</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;rate=0.5&amp;repeat=0">AC / AD control</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=sword_shield_guard&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=0.5&amp;repeat=0">Shield charge</a></p>
<p><a href="http://127.0.0.1:19831/compare?view=sourceAF&amp;weapon=sword_shield_guard&amp;role=atk_charged_spin&amp;rate=0.5">Sword and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=sourceAF&amp;weapon=axe_1h&amp;role=atk_charged_spin&amp;rate=0.5">Axe and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=linkAF&amp;weapon=axe_1h&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=1&amp;repeat=1">Axe charge</a> · <a href="http://127.0.0.1:19831/?version=QAF&amp;weapon=dual&amp;opponent=sword_shield_guard&amp;policy=counter&amp;at=contact">AF duel</a> · <a href="https://tenor.com/view/jump-back-flip-jumping-flip-balancing-gif-14796998">Vertical impulse</a> · <a href="https://tenor.com/view/high-hurdle-track-and-field-high-jump-athlete-feat-gif-14265954">Lead leg</a> · <a href="https://tenor.com/view/spinning-evgeni-plushenko-international-olympic-committee250days-rotating-twirling-gif-19162855">Skating pivot</a> · <a href="https://tenor.com/view/deadpool-film-superhero-landing-gina-carano-angel-dust-bad-for-knees-superhero-landing-deadpool-gina-carano-angel-dust-gif-9229610868331760585">Low finish</a></p>
<p>199 clips · 2,186 early queues · 7,959 ordered recovery paths. Open an action for the two performances at half speed. The last column links a return into an attack. Use the queue selector for other destinations.</p>
<p><a href="mechanics.csv">Mass, axis, joint and sole samples</a> · <a href="findings.csv">Per-phase review</a> · <a href="jump.csv">Standing jump and low landing</a> · <a href="queued-roll.csv">Two queued repeats and every seam</a> · <a href="winding.csv">Continuous turns</a> · <a href="bridge-support.csv">Matched bridge support</a> · <a href="axis.csv">Takeoff and landing</a> · <a href="inertia.csv">Momentum around horizontal axis</a> · <a href="waist.csv">Hip and chest lead</a> · <a href="charge.csv">Shield load and support</a> · <a href="support.csv">Rim and sole tracks</a> · <a href="pivot.csv">Rotating grip distances</a> · <a href="impulses.csv">Native impulse groups</a> · <a href="chest.csv">Chest-relative motion</a> · <a href="contact.csv">Five-finger contact</a> · <a href="momentum.csv">Impact and facing</a> · <a href="shields.csv">Shield faces</a> · <a href="strokes.csv">Thrust speed</a> · <a href="grips.csv">In-motion changes</a> · <a href="wheel.csv">Wheel wrists</a> · <a href="amplitude.csv">Per-hand amplitude and speed</a> · <a href="balance.csv">Mass transfers</a> · <a href="lanes.csv">Strike directions</a> · <a href="seams.csv">Junction velocities</a> · <a href="clips.csv">Clip metrics</a> · <a href="edges.csv">Edge metrics</a> · <a href="paths.csv">All ordered pairs</a> · <a href="summary.json">Totals</a> · <a href="README.md">Method and limits</a></p>
<p>Near-floor travel accumulates horizontal motion of the lowest shoe vertex while below 12 mm, including toe roll. Lower travel can also mean less time near the ground. Strike directions are measured between contact −12 and +4 keys. Full-action arc in the action ledger includes windup and return. The horizontal table separately isolates the strike. A grip change is measured relative to the palm on the connecting curve. Peak turn is the largest local elbow or wrist step in degrees at 120 Hz. Arc is measured at the active tool tip. No opponent or full-skin certification.</p>
<table><thead><tr><th>Loadout / action</th><th>Travel mm · AD → AF</th><th>Peak turn · AD → AF</th><th>Arc retained</th><th>Queue</th></tr></thead><tbody>"""
    for r in solo:
        s=r['stem'];i=r['slot']
        arc=("%.2f%%"%(100*r['AF_arc']/r['AD_arc'])) if 'AD_arc' in r else '—'
        j='attack' if s=='axe_1h' else 'atk_rise'
        travel=' → '.join('%.1f'%r.get(b+'_slide',0) for b in ('AD','AF') if b+'_slide' in r)
        turn=' → '.join('%.1f°'%max(r[b+'_wrist'],r[b+'_elbow']) for b in ('AD','AF') if b+'_slide' in r)
        html+=f'<tr><td><small>{s}</small><br><a href="{escape(r["compare"])}">{i}</a></td><td>{travel}</td><td>{turn}</td><td>{arc}</td><td><a href="{escape(compare(s,i,j))}">{j}</a></td></tr>'
    def take(n):
        with (AF/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    info=[]
    for version in ('AD','AF'):
        pivots=[r for r in take('contact') if r['motion']=='pivot' and r['bank']==version]
        finish=next(r for r in take('momentum') if r['bank']==version and r['slot']=='atk_shield_charge_finish')
        info.append(f"{version} · {sum(int(r['under90']) for r in pivots):,} of {sum(int(r['n']) for r in pivots):,} pivot samples under 90° · minimum {min(float(r['minDeg']) for r in pivots):.1f}° · pelvis {float(finish['pelvisForwardMPS']):.2f} m/s forward · shield face {float(finish['shieldMPS']):.2f} m/s")
    html=html.replace('<table>','<h2>Grip opposition and shield impact</h2><p>'+'<br>'.join(info)+'</p><p>Opposition uses the widest angle between the contact centers of two different digits within 2 mm of the handle facets. Small local overlaps remain. The maximum measured inset is %.2f mm. Angles cannot determine grip force. AD and AF both use 480 Hz grip changes. Both are also measured at half steps.</p>'%(-stats['edges']['inset'])+'<p><a href="dagger_wand_1h-flip-41.jpg">Hand close-up</a> · <a href="dual-atk_flurry_loop-21-side.jpg">Vertical pass</a> · <a href="sword_shield_guard-atk_shield_charge_finish-19-oblique.jpg">Shoulder drive</a> · <a href="axe_1h-atk_shield_charge_finish-19-oblique.jpg">Axe facing</a></p><table>')
    if (AF/'bridge-support.csv').exists():
        comparisons=take('bridge-support')
        summary=[]
        for bank in ('AD','AF'):
            radius=np.array([float(r['estimatedL']) for r in take('inertia') if r['bank']==bank])
            charge=sum(float(r['nearFloorMM']) for r in take('charge') if r['stem']=='axe_1h' and r['bank']==bank)
            roll=[r for r in take('axis') if r['bank']==bank and r['action']=='atk_flurry_start' and int(r['tick'])<64 and float(r['soleMM'])<12][-1]
            steps=sum(float(r[bank+'mm']) for r in comparisons)
            summary.append(f"<tr><td>{bank}</td><td>{roll['tick']}</td><td>{float(roll['axisDeg']):.1f}°</td><td>{radius.std()/radius.mean():.2%}</td><td>{charge:.2f} mm</td><td>{steps/len(comparisons):.2f} mm</td></tr>")
        losses=[r for r in comparisons if float(r['deltaMM'])>10]
        worst=max(comparisons,key=lambda r:float(r['deltaMM']))
        review=f"<h2>Remaining support changes</h2><p>{len(losses)} of {len(comparisons):,} transitions added more than 10 mm of accumulated near-ground travel. The largest increase occurs in {worst['stem']} · {worst['slot']} ({float(worst['ADmm']):.2f} to {float(worst['AFmm']):.2f} mm). These values include toe roll. <a href='bridge-support.csv'>All paired measurements</a>.</p>"
        title=review+'<h2>Takeoff, one complete turn and loaded steps</h2>'
        head='<table><thead><tr><th>Bank</th><th>Release key</th><th>Chest from vertical</th><th>Estimated momentum CV</th><th>Three charge phases</th><th>Mean per bridge</th></tr></thead><tbody>'
        html=html.replace('<table>',title+head+''.join(summary)+'</tbody></table><p>Release is the last sample with a boot below 12 mm during launch. The momentum statistic covers one complete loop and uses the mass estimates in the method. Bridge travel uses the same 240 Hz grid. The in-place charge test includes one sustained cycle.</p><h2>Action ledger</h2><table>',1)
    evidence=take('bridge-support')
    totals=[sum(float(v[b+'mm']) for v in evidence) for b in ('AD','AF')]
    band=f'<p>Measured on the same 240 Hz grid, total near-floor travel on {len(evidence):,} transitions changed from {totals[0]/1000:.2f} to {totals[1]/1000:.2f} m (change of {totals[1]-totals[0]:+.2f} mm). The measurement includes loaded toe rolls.</p>'
    intro='<h2>Moving axis and support</h2>'+band+'<p>The axis follows a repeatable low-frequency path. The chest long axis moves about 2.7–8.8 degrees from horizontal during the loop. The entry keeps the AD mass path. Limb excursions and wrist peaks change.</p>'
    html=html.replace('<h2>Grip opposition',intro+'<h2>Grip opposition')
    links={v['s']:escape(v['url']) for v in read('circles.json')}
    cuts=take('level')
    turns='<h2>Stroke only · signed horizontal angle</h2><p>Choose a weapon for half-speed playback with the trail limited to the marked frames. The table measures the tip relative to the pelvis. Each weapon retains its AD height and pitch profile while it turns. The spatial path can finish above or below its starting point. The fixed-center angle checks the orbit independently. Neither angle includes windup or recovery. <a href="horizontal.csv">Half steps</a> · <a href="level.csv">Strike measurements</a></p>'
    turns+='<table><thead><tr><th>Weapon</th><th>Keys</th><th>Tip AD</th><th>Tip AF</th><th>Fixed center AF</th><th>Hilt AF</th><th>Vertical span</th><th>Frame</th></tr></thead><tbody>'
    for r in cuts:
        if r['bank']!='AF':continue
        s=r['stem']
        old=next(x for x in cuts if x['tool']==r['tool'] and x['bank']=='AD')
        title={'sword_1h':'Sword','dagger_wand_1h':'Dagger','sword_shield_guard':'Sword with shield','axe_1h':'Axe with shield','dual':'Dual '+('left' if 'left' in r['tool'] else 'right')}[s]
        turns+=f'<tr><td><a href="{links[s]}">{title}</a></td><td>{int(float(r["first"]))}–{int(float(r["last"]))}</td><td>{float(old["tipTravel"]):.1f}°</td><td>{float(r["tipTravel"]):.1f}°</td><td>{float(r["fixedTravel"]):.1f}°</td><td>{float(r["hiltTravel"]):.1f}°</td><td>{float(r["tipHeightMM"]):.1f} mm</td><td><a href="{s}-circle.jpg">View</a></td></tr>'
    turns+='</tbody></table>'
    flight='<h2>Balance through the roll</h2>'
    links=read('reload.json')
    air=read('air.json')
    for ix,pair in [(0,'AD × AF'),(4,'AE × AF')]:
        flight+='<p>'+pair+' · <a href="'+escape(links[ix]['url'])+'">Full speed</a> · <a href="'+escape(air[1+ix//2]['url'])+'">Side at half speed</a> · <a href="'+escape(air[4+ix//4]['url'])+'">Synchronized loop</a></p>'
    flight+='<p>Follow the free boot and opposite elbow. The pelvis and chest turn at different times. Both hands keep their original contact markers. <a href="dual-atk_flurry_loop-47-side.jpg">Free leg</a> · <a href="dual-atk_flurry_loop-21-oblique.jpg">Counterbalance</a> · <a href="balance-control.csv">Three versions</a> · <a href="pose-control.csv">Height and pitch errors against AD</a></p>'
    flight+='<table><thead><tr><th>Loop</th><th>Chest tilt</th><th>RMS tilt</th><th>Knee excursion L / R</th><th>Elbow excursion L / R</th></tr></thead><tbody>'
    for r in take('balance-control'):
        flight+=f'<tr><td>{r["bank"]}</td><td>{float(r["minTilt"]):.1f}°–{float(r["maxTilt"]):.1f}°</td><td>{float(r["rmsTilt"]):.1f}°</td><td>{float(r["kneeL"]):.1f}° / {float(r["kneeR"]):.1f}°</td><td>{float(r["elbowL"]):.1f}° / {float(r["elbowR"]):.1f}°</td></tr>'
    flight+='</tbody></table>'
    html=html.replace('<p>Play the same turn twice',flight+turns+'<p>Play the same turn twice')
    (AF/'index.html').write_text(html+'</tbody></table>',encoding='utf8')
if __name__=='__main__':report()
