"""Compare completed pairs only. Keep new local regressions even if totals drop."""
from survey313 import base,control
import sys,survey313,survey314,survey315
import json

def read(folder,expected):
    for f,value in expected.items():
        if json.loads((folder/f).read_bytes())!=value:raise ValueError(f)
    with (folder/'clips.jsonl').open('rb') as stream:
        for line in stream:
            if not line.endswith(b'\n'):break
            clip,=json.loads(line)
            yield clip

def compare(a,b):
    if any(a[k]!=b[k] for k in ('name','id','duration')):raise ValueError('Motion mismatch')
    result=dict(name=a['name'],poses=len(a['rows']),peaks={},new=[],extension={})
    for j,(old,new) in enumerate(zip(a['rows'],b['rows'],strict=True)):
        if old['t']!=new['t'] or old['pieces'].keys()!=new['pieces'].keys():raise ValueError('Pose mismatch')
        for key,x in new['extension'].items():
            result['extension'][key]=max(result['extension'].get(key,0),x)
        for name,p in new['pieces'].items():
            group=control_parts[name] if name.startswith('Knife_') else name
            q=old['pieces'][name]
            peaks=result['peaks'].setdefault(group,[[0.]*7,[0.]*7])
            for r,values in zip(peaks,(q,p)):
                for i,x in enumerate(values):r[i]=max(x,r[i])
            for i,label in enumerate(('warp','lining warp','width','lining width','reverse','opposed','gauge')):
                if p[i]>q[i]+.001:result['new'].append([j,name,label,q[i],p[i]])
        for key in ('thighs','hits'):
            def contacts(row):
                return {(name,tuple(hit)) for name,hits in row[key] for hit in hits} if key=='thighs' else {(i,tuple(hit)) for i,hits in enumerate(row[key]) for hit in hits}
            for target in contacts(new)-contacts(old):result['new'].append([j,key,target])
    return result

control_parts={name:p['part'] for name,p in control.PieceProgress().pieces.items()}
if __name__=='__main__':
    study={'313':survey313,'314':survey314,'315':survey315}[sys.argv[1] if len(sys.argv)>1 else '313']
    folder=study.room/('survey'+study.room.name[-3:])
    pairs=[compare(a,b) for a,b in zip(read(base/'survey309',control.inputs()),read(folder,study.inputs()))]
    if not pairs:raise ValueError('No matching complete actions yet')
    (folder/'comparison.json').write_text(json.dumps(pairs,indent=1))
    for r in pairs:
        print(r['name'],r['poses'],{k:round(v,6) for k,v in r['extension'].items() if k in ('trim','strap','hardware','Red skirt','Over skirt','Apron','ribbon')})
        print('Largest attachment edge',max(((v,k) for k,v in r['extension'].items() if k not in ('trim','strap','hardware','Red skirt','Over skirt','Apron','ribbon')),default=None))
        print('New orientation or contact', [e for e in r['new'] if e[1] in ('hits','thighs') or e[2] in ('opposed','reverse')][:8])
    print(pairs[0]['peaks'])
