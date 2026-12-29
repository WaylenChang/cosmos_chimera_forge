"""Optional 742 family re-solve in a separate output, without changing 742."""
from motion746_body import *
import motion742_body as prior
import motion742_arm as prior_arm
from contextlib import ExitStack
def leverage(shoulder, E, W, hand, s, ground=False):
    import torch as t
    norm=t.nn.functional.normalize
    f=norm(W-E)
    u=norm(E-shoulder)
    normal=norm(t.linalg.cross(f,u))
    radial=norm(-u+f*(f*u).sum(1,keepdim=True))
    axis=hand[:,:,0]*(s*.99951)-hand[:,:,1]*.0313
    z=hand[:,:,2]
    thumb=z-(axis+f)*(z*f).sum(1,keepdim=True)/(1+(axis*f).sum(1,keepdim=True)).clamp_min(.18)
    c=(radial*thumb).sum(1)
    err=3.5*solver.elbow_cost(shoulder,E,W,hand,s,ground=False)
    err=err+65000*t.relu(.062-c).square().sum()
    for v in (normal,radial,f,u,thumb):
        err=err+5500*t.relu(t.linalg.vector_norm(v.diff(dim=0),dim=1)-.067).square().sum()
        err=err+780*v.diff(n=2,dim=0).square().sum()
    return err
def run():
    dest=OUT.parent/'firm742'
    (dest/'body').mkdir(exist_ok=True,parents=True)
    clips=tuple(body.CLIPS)
    with ExitStack() as s:
        s.enter_context(patch.multiple(body,OUT=dest/'body',prop=prop,study=prior.study,arms=prior_arm.arms))
        s.enter_context(patch.multiple(prior,OUT=dest,prop=prop))
        s.enter_context(patch.object(prior_arm,'prop',prop))
        if 'check' in sys.argv:
            import motion742_check as check
            with patch.multiple(check,OUT=dest,prop=prop):check.run()
            return
        raw,d,a=read(SRC/'amemori_sumiha.glb')
        assert sha256(raw).hexdigest()==MODEL
        for k in (body.GROUND,body.FRONT,body.SWEEP,body.BURST,body.DASH):
            if len(sys.argv)==1 or k in sys.argv:
                with patch.object(body,'CLIPS',(k,)):body.solve(d,a,leverage)
        solver.measure(d,a)
if __name__=='__main__':run()
