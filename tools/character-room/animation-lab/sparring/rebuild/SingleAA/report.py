"""Build the readback ledger and immutable delivery archive."""
from base_aa import *
import csv,zipfile
from urllib.request import urlopen
from html import escape
home='http://127.0.0.1:19831/'
def read(f):return json.loads((AA/f).read_bytes())
def csvout(file,rows):
    with (AA/file).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader();out.writerows(rows)
def compare(stem,i,j=''):
    return home+'compare?view='+('linkAA' if j else 'sourceAA')+'&weapon='+stem+'&role='+i+('&queue='+j+'&repeat=0' if j else '')+'&rate=0.5'
def report():
    banks={s:read(s+'.json') for s in STEMS}
    solo=[];edges=[];paths=[]
    for s,d in banks.items():
        assert d['sha']==sha(pathq(s,'AA'))
        for b in ('Z','AA'):
            f=pathq(s,b)
            assert urlopen(home+'B/'+f.name).read()==f.read_bytes()
        for i,v in d['AA'].items():
            a=d['Z'].get(i,{})
            row=dict(stem=s,slot=i,compare=compare(s,i))
            for name in v:row['AA_'+name]=v[name]
            for name in a:row['Z_'+name]=a[name]
            solo.append(row)
        for id,v in d['edges'].items():
            edges.append(dict(stem=s,edge=id,**v))
        for i,j,cut,out,into in d['paths']:
            paths.append(dict(stem=s,first=i,last=j,early=cut or '',recovery=out,entry=into,compare=compare(s,i,j)))
    assert len(solo)==199 and len(paths)==7959 and sum(bool(v['early']) for v in paths)==2186
    csvout('clips.csv',solo);csvout('edges.csv',edges);csvout('paths.csv',paths)
    stats={}
    for b in ['Z','AA','edges']:
        r=[v for d in banks.values() for v in d[b].values()]
        stats[b]={k:sum(v.get(k,0) for v in r) for k in ['samples','slide','lost','fingerFrames','cross','over14']}
        stats[b].update({k:max(v.get(k,0) for v in r) for k in ['peakSlide','grip','wrist','elbow','jerk','pinchGap']})
        stats[b]['inset']=min(v.get('inset',0) for v in r)
        stats[b]['floorMM']=min(v['floorMM'] for v in r)
    stats['minimumRatio']={k:min(r['AA_'+k]/r['Z_'+k] for r in solo if 'Z_'+k in r) for k in ['speed','arc','extent']}
    stats['increases']={k:sum(r['AA_'+k]>r['Z_'+k]+.01 for r in solo if 'Z_'+k in r) for k in ['wrist','elbow','slide']}
    stats['slideIncreasesOver10']=sum(r['AA_slide']>r['Z_slide']+10 for r in solo if 'Z_slide' in r)
    print(json.dumps(stats,indent=1))
    dump(AA/'summary.json',stats)
    (AA/'README.md').write_bytes((Path(__file__).parent/'README.md').read_bytes())
    html="""<!doctype html><meta charset=utf-8><title>Single-hand AA · Frame review</title>
<style>body{background:#102029;color:#e5eeef;font:15px/1.55 system-ui;margin:4vw}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:10px;border-bottom:1px solid #34525b}th{position:sticky;top:0;background:#1d3942}td:first-child,th:first-child{text-align:left}a{color:#86ebcf}tr:hover{background:#203b45}p{max-width:94ch}h1{font-size:32px}small{color:#a4c7d2}</style>
<h1>Z × AA · Single-hand review</h1>
<p><a href="http://127.0.0.1:19831/compare?view=linkAA&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;preset=side&amp;rate=0.5&amp;repeat=1">Takeoff → two wheels → landing</a> · <a href="http://127.0.0.1:19831/compare?view=linkAA&amp;weapon=dagger_wand_1h&amp;role=atk_rise&amp;queue=attack,atk_front,atk_rise&amp;focus=hilt&amp;rate=0.5&amp;repeat=1">Grip changes under load</a> · <a href="http://127.0.0.1:19831/compare?view=linkZ&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;rate=0.5&amp;repeat=0">Older Y / Z wheel</a> · <a href="http://127.0.0.1:19831/compare?view=linkAA&amp;weapon=sword_shield_guard&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=0.5&amp;repeat=0">Shield charge</a></p>
<p><a href="http://127.0.0.1:19831/compare?view=sourceAA&amp;weapon=sword_shield_guard&amp;role=atk_charged_spin&amp;rate=0.5">Sword and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=sourceAA&amp;weapon=axe_1h&amp;role=atk_charged_spin&amp;rate=0.5">Axe and shield pivot</a> · <a href="http://127.0.0.1:19831/compare?view=linkAA&amp;weapon=axe_1h&amp;role=atk_shield_charge_start&amp;queue=atk_shield_charge_loop,atk_shield_charge_finish&amp;rate=1&amp;repeat=1">Axe charge</a> · <a href="http://127.0.0.1:19831/?version=QAA&amp;weapon=dual&amp;opponent=sword_shield_guard&amp;policy=counter&amp;at=contact">AA duel</a> · <a href="https://gamewith.jp/mhwilds/461259">Aerial study source</a></p>
<p>199 clips · 2,186 early queues · 7,959 ordered recovery paths. Open an action for the two performances at half speed. The last column links a return into an attack. Use the queue selector for other destinations.</p>
<p><a href="contact.csv">Five-finger contact</a> · <a href="momentum.csv">Impact and facing</a> · <a href="shields.csv">Shield faces</a> · <a href="strokes.csv">Thrust speed</a> · <a href="grips.csv">In-motion changes</a> · <a href="wheel.csv">Wheel wrists</a> · <a href="amplitude.csv">Per-hand amplitude and speed</a> · <a href="balance.csv">Mass transfers</a> · <a href="lanes.csv">Strike directions</a> · <a href="seams.csv">Junction velocities</a> · <a href="clips.csv">Clip metrics</a> · <a href="edges.csv">Edge metrics</a> · <a href="paths.csv">All ordered pairs</a> · <a href="summary.json">Totals</a> · <a href="README.md">Method and limits</a></p>
<p>Near-floor travel accumulates horizontal motion of the lowest shoe vertex while below 12 mm, including toe roll. Lower travel can also mean less time near the ground. Strike directions are measured between contact −12 and +4 keys. Blade arc includes windup and return. A grip change is measured relative to the palm on the connecting curve. Peak turn is the largest local elbow or wrist step in degrees at 120 Hz. Arc is measured at the active tool tip. No opponent or full-skin certification.</p>
<table><thead><tr><th>Loadout / action</th><th>Travel mm · Z → AA</th><th>Peak turn · Z → AA</th><th>Arc retained</th><th>Queue</th></tr></thead><tbody>"""
    for r in solo:
        s=r['stem'];i=r['slot']
        arc=("%.2f%%"%(100*r['AA_arc']/r['Z_arc'])) if 'Z_arc' in r else '—'
        j='attack' if s=='axe_1h' else 'atk_rise'
        travel=' → '.join('%.1f'%r.get(b+'_slide',0) for b in ('Z','AA') if b+'_slide' in r)
        turn=' → '.join('%.1f°'%max(r[b+'_wrist'],r[b+'_elbow']) for b in ('Z','AA') if b+'_slide' in r)
        html+=f'<tr><td><small>{s}</small><br><a href="{escape(r["compare"])}">{i}</a></td><td>{travel}</td><td>{turn}</td><td>{arc}</td><td><a href="{escape(compare(s,i,j))}">{j}</a></td></tr>'
    def take(n):
        with (AA/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    info=[]
    for version in ('Z','AA'):
        pivots=[r for r in take('contact') if r['motion']=='pivot' and r['bank']==version]
        finish=next(r for r in take('momentum') if r['bank']==version and r['slot']=='atk_shield_charge_finish')
        info.append(f"{version} · {sum(int(r['under90']) for r in pivots):,} of {sum(int(r['n']) for r in pivots):,} pivot samples under 90° · minimum {min(float(r['minDeg']) for r in pivots):.1f}° · pelvis {float(finish['pelvisForwardMPS']):.2f} m/s forward · shield face {float(finish['shieldMPS']):.2f} m/s")
    html=html.replace('<table>','<h2>Grip opposition and shield impact</h2><p>'+'<br>'.join(info)+'</p><p>Opposition uses the widest angle between the contact centers of two different digits within 2 mm of the handle facets. Small local overlaps remain. The maximum measured inset is %.2f mm. The strongest sampled angle alone cannot determine grip force.</p>'%(-stats['edges']['inset'])+'<p><a href="dagger_wand_1h-flip-41.jpg">Hand close-up</a> · <a href="dual-atk_flurry_loop-21-side.jpg">Vertical pass</a> · <a href="sword_shield_guard-atk_shield_charge_finish-19-oblique.jpg">Shoulder drive</a> · <a href="axe_1h-atk_shield_charge_finish-19-oblique.jpg">Axe facing</a></p><table>')
    (AA/'index.html').write_text(html+'</tbody></table>',encoding='utf8')
if __name__=='__main__':report()
