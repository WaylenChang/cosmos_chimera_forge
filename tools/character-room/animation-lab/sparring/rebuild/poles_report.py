"""Create a readable, per-take index from the sealed local evidence."""
from poles import *
import csv
import zipfile

def create():
    report=json.loads((WORKP/'summary.json').read_bytes())
    players=json.loads((WORKP/'players.json').read_bytes())
    prev=json.loads((WORKP/'first'/'summary.json').read_bytes())
    rows=list(csv.DictReader((WORKP/'review.csv').read_text(encoding='utf-8-sig').splitlines()))
    public=list(csv.DictReader((WORKP/'public.csv').read_text(encoding='utf-8-sig').splitlines()))
    read=lambda f:json.loads((WORKP/f).read_bytes())
    pack=WORKP/'two-hand-review.zip'
    lines=['# Two-handed melee review results','',
        'Review candidates on the 53-joint mannequin. Each family uses the mounted 828C performance. Ranged attacks, dual wielding and other loadouts are outside this pass.',
        '',f"Checked {len(public)} public IDs and {report['orders']} attack orders in the comparison player. See [scope and methods](../../../tools/character-room/animation-lab/sparring/rebuild/poles.md), [inventory](inventory.csv), [A to B](public.csv), [B details](review.csv) and [both players](players.json).",
        '','## Playback','',
        '| Weapon | Views | IDs | Attacks | Orders | Transfer clips | Duel outcomes with an open target |',
        '|---|---|---:|---:|---:|---:|---|']
    tests=[]
    with zipfile.ZipFile(pack) as z:
        for stem in PROFILES:
            stats=report['byStem'][stem]
            data=read(stem+'-audit.json')
            test=players[stem]
            assert data['hashes']['B']==test['digest']==sha(path(stem,'B'))==hashlib.sha256(z.read(path(stem,'B').name)).hexdigest()
            assert json.loads(z.read(stem+'-audit.json'))==data
            assert stats['orders']==test['compare']['pairs'] and max(stats['duelSeam'],stats['worstSeam'][0],test['compare']['peak'])<.00001
            url='http://127.0.0.1:19831/'
            comp=url+'compare?weapon='+stem
            links=f'[Solo]({comp}&view=poles&role=atk_sweep_r&trail=1) · [Queue]({comp}&view=chain&role=atk_jump&queue=atk_jump_right,atk_sweep_r,atk_dash&repeat=0&rate=0.5) · [Duel]({url}?version=PB&weapon={stem}&opponent={stem})'
            lines.append(f"| {stem} | {links} | {stats['public']} | {stats['attacks']} | {stats['orders']} | {stats['transfersResults']['count']} | {' / '.join(test['duel']['cases']['open'])} |")
            jump=data['public']['atk_jump']['B']
            landing=jump['landing']
            vals=list(data['transitions'].values())
            loads=sum(r['loadProjection'][0]<.5<r['loadProjection'][1] for r in vals)
            tests.append(f"| [{stem}]({stem}-audit.json) | {stats['publicResults']['collisionTakes']} | {stats['transfersResults']['collisionTakes']} | {loads}/{len(vals)} | {min(landing['soleAt172Mm']):.2f} | {landing['hipAt172Mm']:.1f} → {landing['hipAt191Mm']:.1f} | {stats['duelSeam']:.2e} |")
    lines+=['','## Surface and tread measurements','',
        'Native and interpolated samples are combined. 828C has a different sampling grid. Use the matched 240 Hz A and B rows for direct comparisons. Fixed slip follows A contact intervals. Each actual value follows its own shoe contacts. Totals include both feet and rolling contact. Distances are in millimetres.',
        '', '| Bank | Takes | Samples | Takes with crossings | Samples with crossings | Worst midpoint grip | Mean actual slip | Peak interval slip | Weapon below floor |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for k,title in [('0','828C transfer at 60 Hz'),('A','Prototype A'),('B','Refined B'),('transfers','B connectors and stance changes')]:
        a=report['summary'][k]
        lines.append(f"| {title} | {a['count']} | {a['poses']} | {a['collisionTakes']} | {a['collisionSamples']} | {a['gripMidMm']:.3f} | {a['avgSlipMm']:.3f} | {a['peakSlipMm']:.3f} | {a['belowFloor']} |")
    A,B,T=[report['summary'][k] for k in ('A','B','transfers')]
    lines+=['',f"Mean B slip on the fixed A mask was {B['avgFixedMm']:.3f} mm. Actual travel increased on {report['increasedSlip']} takes and decreased on {report['reducedSlip']}. Crossing counts increased on {report['increasedContacts']} takes, with {report['newContacts']} previously clear.",
      '',f"The bounded clearance and support passes changed public crossing samples from {prev['summary']['B']['collisionSamples']} to {B['collisionSamples']} and transfer crossing samples from {prev['summary']['transfers']['collisionSamples']} to {T['collisionSamples']}.",
      '','## Support and residuals','',
      'The projection column counts transfers where the estimated centre of mass crosses toward the receiving foot between 14% and 56.5% of the clip. This is a diagnostic based on assumed masses. The sole and hip measurements refer to the forward jumping strike at 120 Hz. The duel seam value is the maximum sampled matrix component difference.',
      '','| Family | Public clips with crossings | Transfers with crossings | Load projection | Lowest sole at 172 (mm) | Hips at 172 → 191 (mm) | Duel seam |',
      '|---|---:|---:|---:|---:|---:|---:|',*tests,
      '','### Public regressions relative to A','',
      '| Action | Crossing samples A → B | Actual slip A → B (mm) |','|---|---:|---:|']
    for r in public:
        if int(r['contactsA'])<int(r['contactsB']) or float(r['slipAmm'])<float(r['slipBactualMm']):
            lines.append(f"| {r['id']} | {r['contactsA']} → {r['contactsB']} | {r['slipAmm']} → {r['slipBactualMm']} |")
    previous=0
    present=0
    for stem in PROFILES:
        for filename in ['clearance/'+stem+'-audit.json',stem+'-audit.json']:
            if not (WORKP/filename).is_file():continue
            items=read(filename)['transitions'].values()
            count=sum(t['loadProjection'][0]<.5<t['loadProjection'][1] for t in items)
            if filename.startswith('clearance/'):previous+=count
            else:present+=count
    lines+=['','### Transfer check','',
        f"The load projection crossed toward the receiving foot in {present} of {T['count']} transfers. The preceding clearance bank had {previous}.",
        '', 'The final trial protected the two-key seams. The extra shoe travel allowance was 1.5 mm per transfer. The arm-only twist trial increased some forearm crossings and was discarded.',
        '', '### Largest remaining issues','']
    for field in ['crossingSamples','midGripMm','peakSlipMm','worstWristDeg','elbowStepDeg']:
        worst=sorted(rows,key=lambda r:-float(r[field]))[:3]
        lines.append('- '+field+' — '+', '.join(f"{r['stem']} / {r['id']} ({r[field]})" for r in worst))
    floor=[v for v in rows if float(v['weaponMinMm'])<0]
    for v in floor:
        lines.append(f"- Below ground — {v['stem']} / {v['id']} ({v['weaponMinMm']} mm)")
    solo=WORKP/'solo.json'
    if solo.exists():
        data=json.loads(solo.read_bytes())
        lines+=['','## Solo playback','', f"Tested {sum(v['count'] for v in data.values())} solo wraps. The largest matrix component error after travel compensation was {max(v['peak'] for v in data.values()):.2e} for hips, wrists, feet and props. See [solo checks](solo.json) and [control checks](controls.json)."]
    lines+=['', 'The geometry screen excludes hand contact on the shaft. Grip errors measure palm-centre distance to the shaft axis. Shaft slide, local wrist rotations, finger pressure, projected balance and movement quality need separate visual review. The mannequin screen does not certify fitted characters, live clothing, full physics performance, melee damage windows or Unity integration.',
        '', 'Verified review package SHA-256', '', '`'+sha(pack)+'`']
    (WORKP/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print('\n'.join(lines[16:]),flush=True)
if __name__=='__main__':create()