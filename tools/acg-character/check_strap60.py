"""Compare matching strap60 and 59f measurements, without touching either room."""
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys

root = Path(__file__).resolve().parents[2] / 'Art/_incoming/astraArt18/fitting'
roles = ('roen', 'yeh_chengxi')
keys = {(r, s, c) for r in roles for s in ('original','alternate') for c in ('chr_walk','chr_run')}

def read(room, folder):
    directory = root / room
    evidence = directory / folder
    receipt = json.loads((evidence/'served.json').read_bytes())
    for name in ['studio.js', *(role+'-astra_fit.glb' for role in roles)]:
        data = (directory/name.replace('-astra_fit','')).read_bytes()
        if hashlib.sha256(data).hexdigest() != receipt[name]:
            raise ValueError(f'Served bytes differ for {name}')
        if name.endswith('.glb') and data != (root/'strap59f'/name.replace('-astra_fit','')).read_bytes():
            raise ValueError('Changed model or rig')
    results = {}
    for line in (evidence/'rows.jsonl').read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        key = row['role'],row['style'],row['clip']
        if key in results or len(row['fit']) != 6 or row['fps'] != 30:
            raise ValueError(key)
        results[key] = row
    if results.keys() != keys:
        raise ValueError(keys ^ results.keys())
    return results

def measure(rows):
    hits = []
    gaps = []
    for row in rows:
        for sample in row['fit']:
            if any(k.split('/')[1].split('.')[0] not in
                   ('Windbreaker','Balloon sleeve','Jersey','Blouse','Puffed cotton','Underlayer')
                   for k in sample['results']):
                raise ValueError('Unexpected contact including hood or collar')
            hits.append(sum(v[0] for v in sample['results'].values()))
            if len(sample['cloth']) != 2 or any(len(side)!=5 for side in sample['cloth']):
                raise ValueError('Missing shoulder section')
            gaps.extend(d for side in sample['cloth'] for d in side)
    return sum(hits),round(mean(gaps),3),max(gaps)

before = read('strap59f','test1')
after = read(sys.argv[1],'review')
for key in sorted(keys):
    if any(before[key][k] != after[key][k] for k in ('step','stop','D','index','fps')):
        raise ValueError('Mismatched playback')
    print(key,measure([before[key]]),measure([after[key]]))
for role in roles:
    for clip in ('chr_walk','chr_run'):
        print(role,clip,*(measure([v for k,v in data.items() if k[0]==role and k[2]==clip])
                         for data in (before,after)))
