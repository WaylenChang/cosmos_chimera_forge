"""Summarize raw viewer evidence for each exported wardrobe."""
import json
from hashlib import sha256
from html import escape
from math import dist
from build_static_fitting import art, PROFILES

root=art/'fitting'


def read(name):
    return json.loads((root/name).read_bytes())


def build():
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Wardrobe and release checks</title><style>
body{font:16px/1.55 system-ui;margin:3em auto;max-width:1120px;background:#12212b;color:#e1ebef;padding:0 2vw}
a,summary,h2{color:#83deca}td,th{padding:.45em;text-align:left;border-bottom:1px solid #36505e}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
img{width:24%;height:auto}summary{cursor:pointer;padding:1em 0}small{color:#b6cad7;overflow-wrap:anywhere}</style>
<h1>Wardrobe and release checks</h1>
<p>Local Astra fitting copies · 158 clips per role · 12 samples per second plus endpoints.
The original and travel meshes were sampled separately, including optional items. The body probe uses the full hidden skin.
An edge crossing another layer's triangle is a diagnostic, including contact at seams and attachments.
Nearby centroid selection can miss intersections. These counts do not measure penetration depth or visible defects.</p>
<p>Stretch is the sampled edge length divided by its rest length. Counts vary with sampling and changed geometry.
The garment pass uses skeletal motion and sleeve drape. It excludes grip corrections, secondary collisions,
mixed outfit combinations and interrupted transitions. The throw pass checks the dressed hand separately.</p>''']
    for role in PROFILES:
        previous='pre-roen-neck' if role=='roen' else 'pre-digit40b'
        prior=art/previous/'fitting'/(role+'-cloth-reviewed.json')
        before=json.loads(prior.read_bytes()) if prior.exists() else read(role+'-cloth-before.json')
        after=read(role+'-cloth-reviewed.json')
        assert sha256((root/(role+'.glb')).read_bytes()).hexdigest()==after['sha256']
        assert len(after['clips'])==158
        assert [c['clip'] for c in after['clips']]==[c['clip'] for c in before['clips']]
        parts.append(f'<h2>{role}</h2><small>GLB SHA-256 {after["sha256"]}</small><p>')
        for label in ['card','bead','cube','getup']:
            image=role+'-motion-'+label+'.jpg'
            parts.append(f'<a href="{image}"><img alt="{label}" src="{image}"></a> ')
        parts.append('</p><table><tr><th>Build</th><th>Frames</th><th>Edge probes</th><th>Peak stretch</th><th>Skin hits</th><th>Layer hits</th></tr>')
        for tag,d in [('before',before),('reviewed',after)]:
            href=('../'+previous+'/fitting/'+role+'-cloth-reviewed.json' if tag=='before' and prior.exists()
                  else role+'-cloth-'+tag+'.json')
            frames=sum(c['frames'] for c in d['clips'])
            peak=max(c['worst']['ratio'] for c in d['clips'])
            skin,cloth=[sum(v[0] for c in d['clips'] for k,v in c['hits'].items() if ('/skin' in k)==test) for test in [True,False]]
            print(role,tag,frames,round(peak,2),skin,cloth)
            parts.append(f'<tr><td><a href="{href}">{tag}</a></td><td>{frames}</td><td>{d["edges"]}</td><td>{peak:.2f}×</td><td>{skin}</td><td>{cloth}</td></tr>')
        parts.append('</table><h3>Throw events</h3><table><tr><th>Item</th><th>Release</th><th>Velocity (x, y, z) m/s</th><th>Peak inside estimate</th><th>Replay difference</th></tr>')
        world=dict(read(role+'-world.json'))
        for throw in read(role+'-flights.json'):
            key=throw['suffix']
            trace=throw['trace']
            assert trace[2]['parent']=='Socket_HandR_Prop' and trace[3]['parent']=='flight'
            repeat=dist(trace[6]['pos'],trace[8]['pos'])*1000
            assert repeat<.1 and throw['velocity'][2]>0
            assert len(world[key])==5 and all(len(row)==5 for _,row in world[key])
            depth=max(pair[1] for _,row in world[key] for pair in row.values())
            speed=', '.join(f'{v:.2f}' for v in throw['velocity'])
            parts.append(f'<tr><td>{key}</td><td>{trace[3]["time"]:.3f} s</td><td>{speed}</td><td>{depth:.2f} mm</td><td>{repeat:.3f} mm</td></tr>')
        parts.append(f'''</table><p><a href="{role}-world.json">Finger samples</a> · <a href="{role}-flights.json">World positions</a>.
Distance and single-ray parity for five digit meshes at −100, −25, −1, +20 and +70 ms.
A zero estimate cannot rule out triangle crossings or missed frames. Replay compares the position at +180 ms after seeking back.</p>''')
        parts.append('<details><summary>Stretch by slot, then all clips by peak stretch</summary><table><tr><th>Slot</th><th>Original</th><th>Travel</th></tr>')
        for j,layer in enumerate(after['layers'][1:],1):
            values=[max(c['peak'][s][j] for c in after['clips']) for s in range(2)]
            parts.append('<tr><td>'+layer+'</td>'+''.join(f'<td>{v:.2f}×</td>' if v else '<td>No eligible edge</td>' for v in values)+'</tr>')
        parts.append('</table><table><tr><th>Clip</th><th>Peak stretch</th><th>Piece</th><th>Time</th><th>Most frequent pair (first example)</th></tr>')
        for c in sorted(after['clips'],key=lambda x:-x['worst']['ratio']):
            w=c['worst']
            hit=max(c['hits'].values(),key=lambda v:v[0],default=None)
            pair=escape(hit[2]+' / '+hit[3]) if hit else '—'
            parts.append(f'<tr><td>{escape(c["clip"])}</td><td>{w["ratio"]:.2f}×</td><td>{escape(w["piece"])}</td><td>{w["time"]:.3f} s</td><td>{pair}</td></tr>')
        parts.append('</table></details>')
    (root/'wardrobe-motion.html').write_text('\n'.join(parts),encoding='utf8')


if __name__=='__main__':
    build()
