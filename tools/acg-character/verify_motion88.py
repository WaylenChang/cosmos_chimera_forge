"""Compare dressed climb samples against 87 and retain per-pose changes."""
import argparse
import json
from hashlib import sha256
from resume_amemori import ROOT, check_climb

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('dense')
parser.add_argument('contacts')
parser.add_argument('run', nargs='?')
args = parser.parse_args()
room = ROOT/'rain82motion88b'


def read(folder, name='result'):
    return json.loads((folder/(name+'.json')).read_bytes())


pins = read(room/args.dense, 'served')
for key, digest in pins.items():
    if sha256((room/key.replace('-astra_fit', '')).read_bytes()).hexdigest() != digest:
        raise ValueError(key)
control = ROOT/'rain82climb87/finalHit155625'
model = 'amemori_sumiha-astra_fit.glb'
if pins[model] != read(control, 'served')[model]:
    raise ValueError('Changed model')
for folder in filter(None, [args.contacts, args.run]):
    if read(room/folder, 'served') != pins:
        raise ValueError('Mismatched player')
rows = read(room/args.dense)['results']
check_climb(rows)
for field in ['area','armDistance']:
    values = [p[field] for row in rows for p in row['values']]
    print(field, min(values), max(values))
print('Minimum opening drop', min(p['columns'][-1]['drop'] for row in rows for p in row['values']))
before, after = (read(folder)['results'] for folder in (control, room/args.contacts))
changes = []
for a,b in zip(before,after,strict=True):
    if (a['name'],a['t']) != (b['name'],b['t']):
        raise ValueError('Clock drift')
    for key in sorted(a['hits'].keys() | b['hits'].keys()):
        x,y = a['hits'].get(key,0),b['hits'].get(key,0)
        if x != y:
            changes.append([a['name'],a['t'],key,x,y])
print('Totals',*[sum(sum(row['hits'].values()) for row in data) for data in (before,after)])
print('Worse',sum(x<y for *_,x,y in changes),'new',[row for row in changes if not row[-2]])
print('Largest increases',sorted(changes,key=lambda r:r[-2]-r[-1])[:4])
(room/args.contacts/'delta.json').write_text(json.dumps(changes,indent=2),encoding='utf8')
if args.run:
    print(read(room/args.run)['summary'])
