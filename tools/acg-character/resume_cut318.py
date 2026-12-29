"""Read-only audit of 318. Never launch a browser, server or worker."""
import hashlib,sys
from urllib.request import urlopen
import continuation318 as candidate
from check318 import read,control,ref
from resume_cloth312 import MODEL,GLB,require
PIN='128655c65717b285db985c8539e5438bfbc12079be59b413692e33e40a8bf88f'
def audit():
    candidate.verify()
    for name,digest in [('studio.js',PIN),(MODEL,GLB)]:
        path=candidate.room/name.replace('-astra_fit','')
        require(hashlib.sha256(path.read_bytes()).hexdigest()==digest,path)
        if '--live' in sys.argv:
            with urlopen(f'http://127.0.0.1:19119/{name}',timeout=15) as res:
                require(hashlib.sha256(res.read()).hexdigest()==digest,name)
    base=control()
    actual=read(318,'reach')|read(318,'layers')|read(318,'control')
    require(actual.keys()==base.keys(),'motions')
    counts=[[0,0,0],[0,0,0]]
    new=lost=0
    for k,c in actual.items():
        for a,b in zip(base[k]['rows'],c['rows'],strict=True):
            require((a['step'],a['t'])==(b['step'],b['t']),'phase')
            require(a['pieces'].keys()==b['pieces'].keys(),'cuts')
            for h,r in enumerate((a,b)):
                for j,v in enumerate(ref.metrics(r)[:3]):counts[h][j]+=v
            x,y=ref.contacts(a),ref.contacts(b)
            new+=(y-x).total()
            lost+=(x-y).total()
    require(counts==[[3935,1421,5119],[3479,1295,4569]],counts)
    require((lost,new)==(3831,3281),(lost,new))
    print('317 -> 318',counts,'lost',lost,'new',new)
if __name__=='__main__':audit()
