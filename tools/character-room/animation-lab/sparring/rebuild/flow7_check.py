"""R7 checks on independent GLB readback, including each moving state boundary."""
from flow7 import *
from armed6_check import sample_glb,audit
from armed6_limbs import self_contact

def read7(k,midpoint):
    raw=get('B',SLOT7,role(k))
    assert raw[4]['revision']==7 and raw[4]['route']==k
    return sample_glb(*raw,midpoint)
def screen(body=False):
    results={}
    for k in public+list(links):
        if body:
            r=results[k]=self_contact(k,True,reader=read7)
            if r:print(k,{i:(min(a),max(a)) for i,a in r.items()},flush=True)
        else:
            r=results[k]=audit(k,True,reader=read7)
            if r['contacts'] or max(v or 0 for v in r['gripMm'])>1.5 or max(r['wristDeg'])>90 or (r['edgeDeg'] or 0)>3 or r['bodyMm']<0 or r['floorMm']<0:
                print(k,r['gripMm'],r['bodyMm'],r['floorMm'],r['wristDeg'],r['edgeDeg'],list(r['contacts']),flush=True)
    kind='limbs' if body else 'validation'
    (WORK/f'r7-{kind}.json').write_text(json.dumps(dict(sha256=sha(DEST7),clips=results),indent=1),encoding='utf8')
    print(kind,len(results),'finished',flush=True)
if __name__=='__main__':screen('--limbs' in sys.argv)
