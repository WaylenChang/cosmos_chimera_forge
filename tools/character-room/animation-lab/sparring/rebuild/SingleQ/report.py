"""Publish a local, portable source ledger and direct comparison links."""
from bake import *
import csv,zipfile
from html import escape
here=Path(__file__).resolve().parent
room=here.parent
base='http://127.0.0.1:19831/'
def link(s,k,v):
    return base+'compare?view='+v+'&weapon='+s+'&role='+k+'&rate=0.5'
pins=json.loads((OUT/'sources.json').read_bytes())['CombatMelee']
kay=OUT/'sources/CombatMelee.glb'
assert sha(kay)==pins['sha256'] and pins['license']=='CC0'
source=load(kay)
refs={}
for a in source['animations']:
    if a['name'] in ('Melee_1H_Attack_Stab','Melee_Dualwield_Attack_Stab','Melee_Block_Hit','Melee_Block_Attack'):
        refs[a['name']]=max(source['accessors'][x['input']]['max'][0] for x in a['samplers'])
rows=[];files=[]
for s in STEMS:
    bank=pathq(s,'V')
    receipt=D/(s+'-V-audit.json')
    audit=json.loads(receipt.read_bytes())
    assert sha(bank)==audit['sha']
    files.extend([receipt,D/(s+'.json.gz')]+[pathq(s,b) for b in '0DQTUV'])
    for a,r in zip(load(bank)['animations'],audit['rows'],strict=True):
        c=a['extras'];k=a['name']
        assert c['id']==r['id'] and not r['clash']
        shown=[x for x in c['mounted'] if not ('shield' in x and s=='sword_1h' and not k.startswith('wpn_'))]
        rows.append(dict(stem=s,id=c['id'],slot=k,source='828C project',frames30='0..'+str(c['inputFrames'][1]),mounts=' + '.join(shown),
            revision=c['selected'],strike=c['grip'] or 'retained',event120=c['event'].get('tick',''),gripMM=r['gripMM'],ankleMM=r['slipMM'],
            comparison=link(s,k,'sourceV'),prototype=link(s,k,'draftQ')))
assert len(rows)==len(set(r['id'] for r in rows))==189
with (D/'catalog.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
html="""<!doctype html><meta charset=utf-8><title>Single-hand V</title><style>body{font:15px/1.55 system-ui;color:#153342;background:#f4f8f8;margin:3vw}h1{font-size:32px}table{width:100%;border-collapse:collapse;background:white}td,th{padding:9px;text-align:left;border-bottom:1px solid #dae4e4}th{position:sticky;top:0;background:#163746;color:white}a{color:#006962}p{max-width:92ch}tr:hover{background:#e0f7f3}</style><h1>Single-hand V · 189 project actions</h1>
<p>Every take uses the listed 828C action and inclusive 30 Hz interval. The new thrusts, pivots and stance changes are authored. All motion and equipment retain project terms. Open a name for the source transfer and V, or use the draft link. The local comparison service must be running.</p>
<p>94,669 poses · 16 forward thrusts · 25 reverse stabs · 61 sampled bridges. Grip is a palm proxy. Ankle travel is a near-floor screen in mm per 120 Hz step. Neither measures full skin contact.</p>"""
html+='<p>Reference candidates only · Kay Lousberg, KayKit 1.1, CC0 · <a href="'+base+'donor/CombatMelee.glb">local rig</a> · '+escape(str(refs))+' seconds from zero. No reverse-grip finger capture.</p>'
html+='<table><tr>'+''.join('<th>'+t+'</th>' for t in ['828C action','Frames','Visible tools','Strike','Pass','Grip mm','Ankle mm','Draft'])+'</tr>'
for r in sorted(rows,key=lambda r:(r['strike']=='retained',r['stem'],r['id'])):
    html+='<tr><td><a href="{comparison}">{id}</a></td><td>{frames30}</td><td>{mounts}</td><td>{strike}</td><td>{revision}</td><td>{gripMM}</td><td>{ankleMM}</td><td><a href="{prototype}">0 / D</a></td></tr>'.format(**r)
(D/'index.html').write_text(html+'</table>',encoding='utf8')
dump(D/'inputs.json',dict(referenceOnly=pins,intervalsSeconds=refs,project=rig.BANK['pins']))
files+=list(here.glob('*.*'))+list((D/'before').glob('*.*'))+[D/x for x in ['index.html','catalog.csv','inputs.json','other-ids.json','playback.json','bridge-audit.json','joins.json','close.jpg','draft.jpg']]
files+=[room/'compare.js',room/'versions.js',room/'G/check_g.py',room.parents[3]/'acg-character/check_poles_handoff.py',room.parents[3]/'acg-character/check_melee_handoff.py']
files+=list(D.glob('*-T-audit.json'))+list(D.glob('*-U-audit.json'))
root=room.parents[4]
out=D/'SingleQ-V.zip'
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
    for f in files:z.write(f,f.relative_to(root))
with zipfile.ZipFile(out) as z:
    for f in files:assert z.read(f.relative_to(root).as_posix())==f.read_bytes()
print(refs,len(files),out.stat().st_size,sha(out))
