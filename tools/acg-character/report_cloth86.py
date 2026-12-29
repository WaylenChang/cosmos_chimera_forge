"""Check matched local run receipts and summarize contact changes."""
import json
import sys
from compare_cloth86 import BASE, compare, read

root = BASE / 'rain82cloth86'
catalog, worn, before, after = sys.argv[1:]
def load(folder, key):
    return json.loads((root / folder / (key+'.json')).read_bytes())
pins = load(worn,'served')
if any(load(folder,'served')!=pins for folder in (after,catalog)):
    raise ValueError('Mismatched player or GLB')
if load(before,'served')!=json.loads((BASE/'rain82swing85/test150624/served.json').read_bytes()):
    raise ValueError('Mismatched control')
state = load(catalog,'result')['summary']
probe = load(worn,'result')['summary']
if state['clips']!=159 or state['elements']!=39 or probe['paired']!=8:
    raise ValueError('Incomplete replay')
if max(probe[k] for k in ['repeat','garment','bones'])>1e-3:
    raise ValueError('Repeated pose or remount drift')
if not all(value>0 for value in probe['effect'].values()):
    raise ValueError('Inactive clothing family')
report=compare(read(before),read(after))
(root/after/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf8')
for key,v in report.items():
    print(key,v['before'],v['after'],'new',v['new'],'worse',len(v['worse']),'cleared',len(v['cleared']))
print(probe)
