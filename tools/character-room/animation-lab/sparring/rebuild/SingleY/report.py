"""Build the readback ledger and immutable delivery archive."""
from base_y import *
import csv,zipfile
from urllib.request import urlopen
from html import escape
home='http://127.0.0.1:19831/'
def read(f):return json.loads((Y/f).read_bytes())
def csvout(file,rows):
    with (Y/file).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader();out.writerows(rows)
def compare(stem,i,j=''):
    return home+'compare?view='+('linkY' if j else 'sourceY')+'&weapon='+stem+'&role='+i+('&queue='+j+'&repeat=0' if j else '')+'&rate=0.5'
def report():
    banks={s:read(s+'.json') for s in STEMS}
    solo=[];edges=[];paths=[]
    for s,d in banks.items():
        assert d['sha']==sha(pathq(s,'Y'))
        for b in 'XY':
            f=pathq(s,b)
            assert urlopen(home+'B/'+f.name).read()==f.read_bytes()
        for i,v in d['Y'].items():
            a=d['X'][i]
            row=dict(stem=s,slot=i,compare=compare(s,i))
            for name in a:
                row['X_'+name]=a[name];row['Y_'+name]=v[name]
            solo.append(row)
        for id,v in d['edges'].items():
            edges.append(dict(stem=s,edge=id,**v))
        for i,j,cut,out,into in d['paths']:
            paths.append(dict(stem=s,first=i,last=j,early=cut or '',recovery=out,entry=into,compare=compare(s,i,j)))
    assert len(solo)==189 and len(paths)==7181 and sum(bool(v['early']) for v in paths)==1952
    csvout('clips.csv',solo);csvout('edges.csv',edges);csvout('paths.csv',paths)
    stats={}
    for b in ['X','Y','edges']:
        r=[v for d in banks.values() for v in d[b].values()]
        stats[b]={k:sum(v.get(k,0) for v in r) for k in ['samples','slide','lost','fingerFrames','cross','over14']}
        stats[b].update({k:max(v.get(k,0) for v in r) for k in ['peakSlide','grip','wrist','elbow','jerk','pinchGap']})
        stats[b]['inset']=min(v.get('inset',0) for v in r)
        stats[b]['floorMM']=min(v['floorMM'] for v in r)
    stats['minimumRatio']={k:min(r['Y_'+k]/r['X_'+k] for r in solo if 'Y_'+k in r) for k in ['speed','arc','extent']}
    stats['increases']={k:sum(r['Y_'+k]>r['X_'+k]+.01 for r in solo) for k in ['wrist','elbow','slide']}
    stats['slideIncreasesOver10']=sum(r['Y_slide']>r['X_slide']+10 for r in solo)
    print(json.dumps(stats,indent=1))
    dump(Y/'summary.json',stats)
    html="""<!doctype html><meta charset=utf-8><title>Single-hand Y · Frame review</title>
<style>body{background:#102029;color:#e5eeef;font:15px/1.55 system-ui;margin:4vw}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:10px;border-bottom:1px solid #34525b}th{position:sticky;top:0;background:#1d3942}td:first-child,th:first-child{text-align:left}a{color:#86ebcf}tr:hover{background:#203b45}p{max-width:94ch}h1{font-size:32px}small{color:#a4c7d2}</style>
<h1>Y × Y · Single-hand review</h1>
<p><a href="http://127.0.0.1:19831/compare?view=linkY&amp;weapon=dual&amp;role=atk_flurry_start&amp;queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&amp;rate=0.5&amp;repeat=0">Takeoff → two wheels → landing</a> · <a href="http://127.0.0.1:19831/compare?view=linkY&amp;weapon=dagger_wand_1h&amp;role=attack&amp;queue=atk_front,atk_rise&amp;rate=0.5&amp;repeat=1">Grip changes under load</a></p>
<p>189 clips · 1,952 early queues · 7,181 ordered recovery paths. Open an action for the two performances at half speed. The last column links a return into an attack. Use the queue selector for other destinations.</p>
<p><a href="wheel.csv">Wheel wrists</a> · <a href="amplitude.csv">Per-hand amplitude and speed</a> · <a href="balance.csv">Mass transfers</a> · <a href="lanes.csv">Strike directions</a> · <a href="seams.csv">Junction velocities</a> · <a href="clips.csv">Clip metrics</a> · <a href="edges.csv">Edge metrics</a> · <a href="paths.csv">All ordered pairs</a> · <a href="summary.json">Totals</a> · <a href="README.md">Method and limits</a></p>
<p>Near-floor travel accumulates horizontal motion of the lowest shoe vertex while below 12 mm, including toe roll. Lower travel can also mean less time near the ground. Strike directions are measured between contact −12 and +4 keys. Blade arc includes windup and return. Peak turn is the largest local elbow or wrist step in degrees at 120 Hz. Arc is measured at the active tool tip. No opponent or full-skin certification.</p>
<table><thead><tr><th>Loadout / action</th><th>Travel mm · Y → Y</th><th>Peak turn · Y → Y</th><th>Arc retained</th><th>Queue</th></tr></thead><tbody>"""
    for r in solo:
        s=r['stem'];i=r['slot']
        arc=("%.2f%%"%(100*r['Y_arc']/r['X_arc'])) if 'X_arc' in r else '—'
        j='attack' if s=='axe_1h' else 'atk_rise'
        travel=' → '.join('%.1f'%r[b+'_slide'] for b in 'XY')
        turn=' → '.join('%.1f°'%max(r[b+'_wrist'],r[b+'_elbow']) for b in 'XY')
        html+=f'<tr><td><small>{s}</small><br><a href="{escape(r["compare"])}">{i}</a></td><td>{travel}</td><td>{turn}</td><td>{arc}</td><td><a href="{escape(compare(s,i,j))}">{j}</a></td></tr>'
    (Y/'index.html').write_text(html+'</tbody></table>',encoding='utf8')
if __name__=='__main__':report()
