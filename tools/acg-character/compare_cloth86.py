"""Compare matched Swing 85 and Cloth 86 triangle screen results."""
import json
import sys
from pathlib import Path
from stage_strap76 import BASE

def read(name):
    folder = BASE / 'rain82cloth86' / name
    rows = json.loads((folder/'result.json').read_bytes())['results']
    data = {(r['name'], r['t']): r['hits'] for r in rows}
    if len(rows) != 6 or len(data) != 6:
        raise ValueError('Incomplete or duplicate samples')
    return data

def family(name):
    if '|' not in name:
        return 'self'
    return '|'.join(sorted(n.split('.')[0] for n in name.split('|')))

def compare(before, after):
    if before.keys() != after.keys():
        raise ValueError('Different samples')
    report = {}
    for pose, old in before.items():
        new = after[pose]
        for key in sorted(old.keys() | new.keys()):
            a,b = old.get(key,0),new.get(key,0)
            row = report.setdefault(family(key),dict(before=0,after=0,new=[],worse=[],cleared=[]))
            row['before'] += a
            row['after'] += b
            change = 'new' if not a and b else 'worse' if b>a else 'cleared' if a and not b else None
            if change:
                row[change].append([*pose,key,a,b])
    return report

if __name__ == '__main__':
    print(json.dumps(compare(read(sys.argv[1]),read(sys.argv[2])),indent=2))
