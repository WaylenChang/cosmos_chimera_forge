"""Screen non-adjacent limbs on all proxy vertices. Exclude the normal shoulder fold."""
from armed6_check import *

def self_contact(name,dense,reader=read6):
    t,p,q,_,_,meta=reader(name,dense)
    world={}
    for j,(v,faces,_,_) in limbs.items():
        pts=p[:,j,None]+v@transpose(q[:,j])
        if j in (12,35):faces=faces[(abs(v[faces,0])).min(1)>.105]
        world[j]=(pts,faces,pts.min(1),pts.max(1))
    def query(g1,g2):
        for j in g1:
            if j not in world:continue
            a,F,lo,hi=world[j]
            for k in g2:
                if k not in world:continue
                b,G,L,H=world[k]
                ix=np.flatnonzero(((lo<=H)&(hi>=L)).all(1))
                if not len(ix):continue
                for r in ix:
                    A=a[r,F];B=b[r,G]
                    keep=(A.min(1)<=H[r])&(A.max(1)>=L[r])
                    A=A[keep.all(1)]
                    if not len(A):continue
                    keep=(B.min(1)<=A.max((0,1)))&(B.max(1)>=A.min((0,1)))
                    B=B[keep.all(1)]
                    if not len(B):continue
                    left,right=np.where(((A.min(1)[:,None]<=B.max(1))&(A.max(1)[:,None]>=B.min(1))).all(2))
                    if not len(left):continue
                    if len(intersects(A[left],B[right])[0]) or len(intersects(B[right],A[left])[0]):
                        yield BONES[j]+'/'+BONES[k],round(float(t[r]*30),3)
    issues={}
    for a,b in [(range(12,30),range(35,53)),(range(7,11),range(30,34)),([*range(12,30),*range(35,53)],[*range(1,11),*range(30,34)])]:
        for k,x in query(a,b):issues.setdefault(k,[]).append(x)
    return issues

if __name__=='__main__':
    out={}
    for name in codes:
        hits=out[name]=self_contact(name,'--dense' in sys.argv)
        if hits:print(name,str({k:(min(x),max(x)) for k,x in hits.items()})[:180],flush=True)
    (WORK/'r6-limbs.json').write_text(json.dumps(dict(sha256=sha(OUT/'B'/(SLOT6+'.glb')),dense='--dense' in sys.argv,clips=out)),encoding='utf8')
    print('Checked',len(out),'clips')
    if '--dense' in sys.argv:assert not any(out.values()),'Limb crossings remain'


