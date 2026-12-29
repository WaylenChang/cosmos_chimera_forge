"""Require matched chronology and report any visible grid differences against 223."""
from cloth231 import room
from cloth223 import room as control
import json


def compare():
    result={}
    for tag in ['challenge','faces']:
        def clips(folder):
            return {c['name']:c['rows'] for c in json.loads((folder/tag/'result.json').read_bytes())}
        old,new=clips(control),clips(room)
        assert old.keys()==new.keys()
        for name,rows in new.items():
            changes=[]
            peaks={}
            for j,(a,b) in enumerate(zip(old[name],rows,strict=True)):
                assert a['t']==b['t']
                keys=[k for k in ['panels','walls','strain','bottoms','hits'] if a[k]!=b[k]]
                if keys:changes.append([j,keys])
                assert len(b['assemblies'])==7
                for k,values in b['assemblies'].items():
                    record=peaks.setdefault(k,[[0,0] for _ in values])
                    for i,x in enumerate(values):
                        if x>record[i][0]:record[i]=[x,j]
            result[name]=dict(poses=len(rows),changed=changes,peaks=peaks)
    assert len(result)==6 and sum(d['poses'] for d in result.values())==162
    (room/'assembly231.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print('Changed compared with 223',sum(len(d['changed']) for d in result.values()))
