"""Combine the full inventory with a dense, per-phase check of the priority pairs."""
import csv,json,sys,subprocess
from pathlib import Path
from collections import Counter
from compare_walk66 import BASE, compare

tag=sys.argv[1]
assert tag in ('67a','67b','67c','67d')
dest=BASE/('hang61walk'+tag)
compare(tag)
assert (dest/'walk.json').is_file()
def read(name):
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('replay67.py'),name,'check'],check=True)
    return {(r['role'],r['style']):r for r in map(json.loads,(BASE/('hang61walk'+name)/'dense/rows.jsonl').read_bytes().splitlines())}
old,new=read('66c'),read(tag)
assert set(old)==set(new)
pairs={'yeh_chengxi':[('Crystal','Satchel'),('Crystal','Netting'),('Refraction','Satchel'),('Refraction','Netting')],
       'amemori_sumiha':[('Waist sling','Knife pleat'),('Waist sling','Fingerless glove'),('Waist sling','Thumb gusset'),('Waist sling','Knuckle'),('Hip pocket','Utility strap')]}
table=[];ledger=[];motion=[]
def spans(row,part):
    pts=[f['info'][part] for f in row['fit'] if f['mode']=='on']
    assert len(pts)==34
    return [max(axis)-min(axis) for axis in zip(*pts,strict=True)]
def counts(frame):
    result=Counter()
    for k,n in frame['hits'].items():
        result[tuple(t.split('/')[-1].split('.')[0] for t in k.split('|'))]+=n
    return result
for key,ref in old.items():
    role,style=key
    trial=new[key]
    assert trial['peaks']==ref['peaks']
    parts=['bottoms/Waist sling','bottoms/Waist sling.001'] if role=='amemori_sumiha' else ['pack/Crystal','pack/Crystal.001','pack/Crystal.002']
    for part in parts:
        motion.append([role,style,part,*spans(ref,part),*spans(trial,part)])
    stats={k:[] for k in pairs[role]}
    for a,b in zip(ref['fit'],trial['fit'],strict=True):
        assert (a['mode'],a['i'])==(b['mode'],b['i'])
        for frame in (a,b):
            assert all(any(t.split('/')[-1].split('.')[0]==k for t in frame['info'] if '|' not in t)
                       for k in (['Waist sling','Hip pocket'] if role=='amemori_sumiha' else ['Crystal','Refraction']))
        x,y=counts(a),counts(b)
        for k,series in stats.items():
            series.append((x[k],y[k]))
            ledger.append([role,style,b['mode'],b['i'],' / '.join(k),x[k],y[k]])
    for k,series in stats.items():
        x,y=zip(*series)
        table.append([role,style,' / '.join(k),len(x),sum(bool(v) for v in x),sum(bool(v) for v in y),sum(x),sum(y)])
with (dest/'dense.csv').open('w',encoding='utf8',newline='') as out:
    w=csv.writer(out);w.writerow(['role','style','pack','index','pair','66c',tag]);w.writerows(ledger)
block=['<section><h2>Full walk cycle · priority pairs</h2>',
       '<p>34 timestamps including the endpoint, with the pack mounted for Yeh and both pack states for Amemori. Pocket-to-strap contact is intentional. These are discrete samples, not a continuous sweep.</p>',
       '<a href="dense.csv">Every sampled phase</a><table><tr><th>Role<th>Style<th>Pair<th>Samples<th>Hit frames 66c<th>Hit frames '+tag+'<th>Cuts 66c<th>Cuts '+tag+'</tr>']
for line in table:
    block.append('<tr>'+''.join('<td>'+str(v) for v in line)+'</tr>')
block.append('</table></section>')
block.append('<section><h2>Travel during walk</h2><p>Peak-to-peak travel of the skinned bounding box centre in character space, pack mounted, rounded to millimetres. These spans include skeletal motion.</p><table><tr><th>Role<th>Style<th>Part<th colspan=3>66c · X / Y / Z<th colspan=3>'+tag+' · X / Y / Z</tr>')
for line in motion:
    block.append('<tr>'+''.join('<td>'+str(v) for v in line)+'</tr>')
block.append('</table></section>')
index=dest/'index.html'
html=index.read_text(encoding='utf8')
index.write_text(html.replace('<section>', ''.join(block)+'<section>',1),encoding='utf8')
