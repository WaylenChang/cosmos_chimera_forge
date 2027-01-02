"""Build the readback ledger and immutable delivery archive."""
from base_ad import *
import csv,zipfile
from urllib.request import urlopen
from html import escape
home='http://127.0.0.1:19831/'
def read(f):return json.loads((AD/f).read_bytes())
def csvout(file,rows):
    with (AD/file).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader();out.writerows(rows)
def compare(stem,i,j=''):
    return home+'compare?view='+('linkAD' if j else 'sourceAD')+'&weapon='+stem+'&role='+i+('&queue='+j+'&repeat=0' if j else '')+'&rate=0.5'
def report():
    banks={s:read(s+'.json') for s in STEMS}
    solo=[];edges=[];paths=[]
    for s,d in banks.items():
        assert d['sha']==sha(pathq(s,'AD'))
        for b in ('AC','AD'):
            f=pathq(s,b)
            assert urlopen(home+'B/'+f.name).read()==f.read_bytes()
        for i,v in d['AD'].items():
            a=d['AC'].get(i,{})
            row=dict(stem=s,slot=i,compare=compare(s,i))
            for name in v:row['AD_'+name]=v[name]
            for name in a:row['AC_'+name]=a[name]
            solo.append(row)
        for id,v in d['edges'].items():
            edges.append(dict(stem=s,edge=id,**v))
        for i,j,cut,out,into in d['paths']:
            paths.append(dict(stem=s,first=i,last=j,early=cut or '',recovery=out,entry=into,compare=compare(s,i,j)))
    assert len(solo)==199 and len(paths)==7959 and sum(bool(v['early']) for v in paths)==2186
    csvout('clips.csv',solo);csvout('edges.csv',edges);csvout('paths.csv',paths)
    stats={}
    for b in ['AC','AD','edges']:
        r=[v for d in banks.values() for v in d[b].values()]
        stats[b]={k:sum(v.get(k,0) for v in r) for k in ['samples','slide','lost','fingerFrames','cross','over14']}
        stats[b].update({k:max(v.get(k,0) for v in r) for k in ['peakSlide','grip','wrist','elbow','jerk','pinchGap']})
        stats[b]['inset']=min(v.get('inset',0) for v in r)
        stats[b]['floorMM']=min(v['floorMM'] for v in r)
    stats['minimumRatio']={k:min(r['AD_'+k]/r['AC_'+k] for r in solo if 'AC_'+k in r) for k in ['speed','arc','extent']}
    stats['increases']={k:sum(r['AD_'+k]>r['AC_'+k]+.01 for r in solo if 'AC_'+k in r) for k in ['wrist','elbow','slide']}
    stats['slideIncreasesOver10']=sum(r['AD_slide']>r['AC_slide']+10 for r in solo if 'AC_slide' in r)
    print(json.dumps(stats,indent=1))
    dump(AD/'summary.json',stats)
    (AD/'README.md').write_bytes((Path(__file__).parent/'README.md').read_bytes())
    html="""<!doctype html><meta charset=utf-8><title>Single-hand AD · Frame review</title>
<style>body{background:#102029;color:#e5eeef;font:15px/1.55 system-ui;margin:4vw}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:10px;border-bottom:1px solid #34525b}th{position:sticky;top:0;background:#1d3942}td:first-child,th:first-child{text-align:left}a{color:#86ebcf}tr:hover{background:#203b45}p{max-width:94ch}h1{font-size:32px}small{color:#a4c7d2}</style>
<h1>AC × AD · Single-hand review</h1>
<p>Start with the no-run jump. Follow the forward mass transfer into the bank, the alternating elbows and knees, and the small movement of the axis. Both blades turn once in the remaining launch interval and once per sustained loop. The landing strike coincides with foot contact at key 50 of the finish, before the knee settles and the head rises.</p>
<p>Play the same turn twice · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=dual&amp;role=atk_spin&amp;queue=atk_spin&amp;repeat=1&amp;rate=0.5">Dual</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=dagger_wand_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Dagger</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=sword_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Sword</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=sword_shield_guard&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Sword and shield</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=axe_1h&amp;role=atk_charged_spin&amp;queue=atk_charged_spin&amp;repeat=1&amp;rate=0.5">Axe and shield</a></p>
<p><a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;preset=side&amp;rate=0.5&amp;repeat=1">Takeoff → two wheels → landing</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=dagger_wand_1h&amp;role=atk_rise&amp;queue=attack,atk_front,atk_rise&amp;focus=hilt&amp;rate=0.5&amp;repeat=1">Grip changes under load</a> · <a href="http://127.0.0.1:19831/compare?view=linkAC&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;rate=0.5&amp;repeat=0">Previous AB / AC wheel</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=sword_shield_guard&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=0.5&amp;repeat=0">Shield charge</a></p>
<p><a href="http://127.0.0.1:19831/compare?view=sourceAD&amp;weapon=sword_shield_guard&amp;role=atk_charged_spin&amp;rate=0.5">Sword and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=sourceAD&amp;weapon=axe_1h&amp;role=atk_charged_spin&amp;rate=0.5">Axe and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=linkAD&amp;weapon=axe_1h&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=1&amp;repeat=1">Axe charge</a> · <a href="http://127.0.0.1:19831/?version=QAD&amp;weapon=dual&amp;opponent=sword_shield_guard&amp;policy=counter&amp;at=contact">AD duel</a> · <a href="https://tenor.com/view/jump-back-flip-jumping-flip-balancing-gif-14796998">Vertical impulse</a> · <a href="https://tenor.com/view/high-hurdle-track-and-field-high-jump-athlete-feat-gif-14265954">Lead leg</a> · <a href="https://tenor.com/view/spinning-evgeni-plushenko-international-olympic-committee250days-rotating-twirling-gif-19162855">Skating pivot</a> · <a href="https://tenor.com/view/deadpool-film-superhero-landing-gina-carano-angel-dust-bad-for-knees-superhero-landing-deadpool-gina-carano-angel-dust-gif-9229610868331760585">Low finish</a></p>
<p>199 clips · 2,186 early queues · 7,959 ordered recovery paths. Open an action for the two performances at half speed. The last column links a return into an attack. Use the queue selector for other destinations.</p>
<p><a href="mechanics.csv">Mass, axis, joint and sole samples</a> · <a href="findings.csv">Per-phase review</a> · <a href="jump.csv">Standing jump and low landing</a> · <a href="queued-roll.csv">Two queued repeats and every seam</a> · <a href="winding.csv">Continuous turns</a> · <a href="bridge-support.csv">Matched bridge support</a> · <a href="axis.csv">Takeoff and landing</a> · <a href="inertia.csv">Momentum around horizontal axis</a> · <a href="waist.csv">Hip and chest lead</a> · <a href="charge.csv">Shield load and support</a> · <a href="support.csv">Rim and sole tracks</a> · <a href="pivot.csv">Rotating grip distances</a> · <a href="impulses.csv">Native impulse groups</a> · <a href="chest.csv">Chest-relative motion</a> · <a href="contact.csv">Five-finger contact</a> · <a href="momentum.csv">Impact and facing</a> · <a href="shields.csv">Shield faces</a> · <a href="strokes.csv">Thrust speed</a> · <a href="grips.csv">In-motion changes</a> · <a href="wheel.csv">Wheel wrists</a> · <a href="amplitude.csv">Per-hand amplitude and speed</a> · <a href="balance.csv">Mass transfers</a> · <a href="lanes.csv">Strike directions</a> · <a href="seams.csv">Junction velocities</a> · <a href="clips.csv">Clip metrics</a> · <a href="edges.csv">Edge metrics</a> · <a href="paths.csv">All ordered pairs</a> · <a href="summary.json">Totals</a> · <a href="README.md">Method and limits</a></p>
<p>Near-floor travel accumulates horizontal motion of the lowest shoe vertex while below 12 mm, including toe roll. Lower travel can also mean less time near the ground. Strike directions are measured between contact −12 and +4 keys. Blade arc includes windup and return. A grip change is measured relative to the palm on the connecting curve. Peak turn is the largest local elbow or wrist step in degrees at 120 Hz. Arc is measured at the active tool tip. No opponent or full-skin certification.</p>
<table><thead><tr><th>Loadout / action</th><th>Travel mm · AC → AD</th><th>Peak turn · AC → AD</th><th>Arc retained</th><th>Queue</th></tr></thead><tbody>"""
    for r in solo:
        s=r['stem'];i=r['slot']
        arc=("%.2f%%"%(100*r['AD_arc']/r['AC_arc'])) if 'AC_arc' in r else '—'
        j='attack' if s=='axe_1h' else 'atk_rise'
        travel=' → '.join('%.1f'%r.get(b+'_slide',0) for b in ('AC','AD') if b+'_slide' in r)
        turn=' → '.join('%.1f°'%max(r[b+'_wrist'],r[b+'_elbow']) for b in ('AC','AD') if b+'_slide' in r)
        html+=f'<tr><td><small>{s}</small><br><a href="{escape(r["compare"])}">{i}</a></td><td>{travel}</td><td>{turn}</td><td>{arc}</td><td><a href="{escape(compare(s,i,j))}">{j}</a></td></tr>'
    def take(n):
        with (AD/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    info=[]
    for version in ('AC','AD'):
        pivots=[r for r in take('contact') if r['motion']=='pivot' and r['bank']==version]
        finish=next(r for r in take('momentum') if r['bank']==version and r['slot']=='atk_shield_charge_finish')
        info.append(f"{version} · {sum(int(r['under90']) for r in pivots):,} of {sum(int(r['n']) for r in pivots):,} pivot samples under 90° · minimum {min(float(r['minDeg']) for r in pivots):.1f}° · pelvis {float(finish['pelvisForwardMPS']):.2f} m/s forward · shield face {float(finish['shieldMPS']):.2f} m/s")
    html=html.replace('<table>','<h2>Grip opposition and shield impact</h2><p>'+'<br>'.join(info)+'</p><p>Opposition uses the widest angle between the contact centers of two different digits within 2 mm of the handle facets. Small local overlaps remain. The maximum measured inset is %.2f mm. Angles cannot determine grip force. AC and AD both use 480 Hz grip changes. Both are also measured at half steps.</p>'%(-stats['edges']['inset'])+'<p><a href="dagger_wand_1h-flip-41.jpg">Hand close-up</a> · <a href="dual-atk_flurry_loop-21-side.jpg">Vertical pass</a> · <a href="sword_shield_guard-atk_shield_charge_finish-19-oblique.jpg">Shoulder drive</a> · <a href="axe_1h-atk_shield_charge_finish-19-oblique.jpg">Axe facing</a></p><table>')
    if (AD/'bridge-support.csv').exists():
        comparisons=take('bridge-support')
        summary=[]
        for bank in ('AC','AD'):
            radius=np.array([float(r['estimatedL']) for r in take('inertia') if r['bank']==bank])
            charge=sum(float(r['nearFloorMM']) for r in take('charge') if r['stem']=='axe_1h' and r['bank']==bank)
            roll=[r for r in take('axis') if r['bank']==bank and r['action']=='atk_flurry_start' and int(r['tick'])<64 and float(r['soleMM'])<12][-1]
            steps=sum(float(r[bank+'mm']) for r in comparisons)
            summary.append(f"<tr><td>{bank}</td><td>{roll['tick']}</td><td>{float(roll['axisDeg']):.1f}°</td><td>{radius.std()/radius.mean():.2%}</td><td>{charge:.2f} mm</td><td>{steps/len(comparisons):.2f} mm</td></tr>")
        losses=[r for r in comparisons if float(r['deltaMM'])>10]
        worst=max(comparisons,key=lambda r:float(r['deltaMM']))
        review=f"<h2>Remaining support changes</h2><p>{len(losses)} of {len(comparisons):,} transitions added more than 10 mm of accumulated near-ground travel. The largest increase occurs in {worst['stem']} · {worst['slot']} ({float(worst['ACmm']):.2f} to {float(worst['ADmm']):.2f} mm). These values include toe roll. <a href='bridge-support.csv'>All paired measurements</a>.</p>"
        title=review+'<h2>Takeoff, one complete turn and loaded steps</h2>'
        head='<table><thead><tr><th>Bank</th><th>Release key</th><th>Chest from vertical</th><th>Estimated momentum CV</th><th>Three charge phases</th><th>Mean per bridge</th></tr></thead><tbody>'
        html=html.replace('<table>',title+head+''.join(summary)+'</tbody></table><p>Release is the last sample with a boot below 12 mm during launch. The momentum statistic covers one complete loop and uses the mass estimates in the method. Bridge travel uses the same 240 Hz grid. The in-place charge test includes one sustained cycle.</p><h2>Action ledger</h2><table>',1)
    evidence=take('bridge-support')
    totals=[sum(float(v[b+'mm']) for v in evidence) for b in ('AC','AD')]
    band=f'<p>Measured on the same 240 Hz grid, total near-floor travel on {len(evidence):,} transitions changed from {totals[0]/1000:.2f} to {totals[1]/1000:.2f} m ({100*(1-totals[1]/totals[0]):.1f}% less). The measurement includes loaded toe rolls.</p>'
    intro='<h2>Moving axis and support</h2>'+band+'<p>The axis follows a repeatable low-frequency path. The torso drifts less than 6 degrees from horizontal through the repeating turn. The takeoff moves 28 cm farther forward than AC. Keep this displacement in mind when comparing hit reach.</p>'
    html=html.replace('<h2>Grip opposition',intro+'<h2>Grip opposition')
    (AD/'index.html').write_text(html+'</tbody></table>',encoding='utf8')
if __name__=='__main__':report()
