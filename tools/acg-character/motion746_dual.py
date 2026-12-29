"""Optional 742 family re-solve in a separate output, without changing 742."""
from motion746_body import *
import motion742_body as prior
import motion742_arm as prior_arm
from contextlib import ExitStack
def run():
    dest=OUT.parent/'wide742'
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
        for k in clips:
            if len(sys.argv)==1 or k in sys.argv:
                with patch.object(body,'CLIPS',(k,)):body.solve(d,a,solver.elbow_cost)
        solver.measure(d,a)
if __name__=='__main__':run()
