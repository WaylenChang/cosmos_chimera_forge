"""746 compact hammer attack design with a physical advancing and returning foot sequence."""
from motion746_body import *
from motion746_compact import targets, geometry
import motion746_advance_arm as link
from motion746_firm import leverage
from motion746_prop import LEFT,RIGHT,TAIL,GRIP,palm,shape,model
from functools import lru_cache
from types import SimpleNamespace
from motion746_mass import ROOT
import motion746_mass as mass

DEST=ROOT/'advance'
D=.27
@lru_cache(None)
def compact(k):return geometry(k,D)
def mark(k):
    x=compact(k)[0]
    rim=x[x[:,2]>x[:,2].max()-.0001]
    return .5*(rim.min(0)+rim.max(0))
tool=SimpleNamespace(geometry=compact,model=model,LEFT=LEFT,RIGHT=RIGHT,GRIP=GRIP,palm=palm,shape=shape,mark=mark)
DIST={F:.50,S:.425}
def arc(f,i,j,k,l):return body.ramp(f,i,j)-body.ramp(f,k,l)

def phase(k,f,s):
    offset=EVENT[k]-16
    if s<0:
        return arc(f,0,8+offset,25+offset,33+offset)
    return arc(f,7+offset,15+offset,18+offset,26+offset)

def step(k,f):
    if k not in DIST:return f*0
    return .5*DIST[k]*(phase(k,f,-1)+phase(k,f,1))

def walk(k,f,s):
    if k not in DIST:return f*0,f*0
    offset=EVENT[k]-16
    p=arc(f,0,7.5+offset,25.5+offset,33+offset) if s<0 else arc(f,8+offset,15+offset,18+offset,25+offset)
    return DIST[k]*p,.073*np.sin(p*np.pi)

def planted(k,f,s,B0,x,side):
    advance,lift=walk(k,f,s)
    sole=x[(x[:,1]<.06)&(s*x[:,0]>0)]-B0[side+'Foot'][:3,3]
    boot=body.rot('y',18*s-4+0*f)
    h=-sole[:,1].min()
    return np.stack([.143*s+0*f,h+lift,.056*s+advance],1),boot

def step_study(k):
    q=study(k)
    if k not in DIST:return q
    f=np.arange(len(q))/4
    a,b=phase(k,f,-1),phase(k,f,1)
    split=abs(a-b)
    # Drop centre when feet straddle the two planted footprints.
    q[:,8]-=.037*split**2
    q[:,10]+=.023*(np.sin(b*np.pi)**2-np.sin(a*np.pi)**2)
    w=arc(f,EVENT[k]-8,EVENT[k]-1,EVENT[k]+2,EVENT[k]+10)
    q[:,6]+=w*(25 if k==F else 20)
    q[:,7]+=4*w
    q[:,10]+=.052*w
    q[:,9]+=.04*w
    q[:,0]+=.077*w
    q[:,1]-=.026*w
    q[:,2]+=.049*w
    return q

def run():
    (DEST/'body').mkdir(parents=True,exist_ok=True)
    clips=tuple(EVENT)
    with patch.multiple(body,OUT=DEST/'body',KEY=design(),CLIPS=clips,EVENT=EVENT,prop=tool,
            arms=link.arms,FRONT=F,SWEEP=S,study=step_study,support=planted,travel=step),patch.multiple(link,prop=tool):
        if 'check' in sys.argv:
            import motion742_check as check
            with patch.multiple(check,OUT=DEST,prop=tool):check.run(clips)
            return
        with patch.object(mass,'geometry',compact):
            masses={k:mass.estimate(clip)for k,clip in [('hammer',F),('axe',B)]}
        (DEST/'mass.json').write_text(json.dumps(masses,indent=1))
        raw,d,a=read(SRC/'amemori_sumiha.glb')
        assert sha256(raw).hexdigest()==MODEL
        target,times=targets()
        report={}
        for k in clips:
            if len(sys.argv)==1 or k in sys.argv:
                with patch.object(body,'CLIPS',(k,)):
                    body.solve(d,a,leverage)
            file=DEST/'body'/f'{k}_{4*max(body.KEY[k])+1}.npz'
            if not file.exists():continue
            q=np.load(file)
            p=compact(k)[0]
            M=q['rotation'];o=q['origin']
            current=o+M@mark(k)
            low=(M[:,1]@p.T).min(1)+o[:,1]
            report[k]=dict(low_m=low.min(),sha256=sha256(file.read_bytes()).hexdigest())
            if k in DIST:
                i=times[k]
                v=(current[i+1]-current[i-1])*60
                report[k].update(target=target[k].tolist(),point=current[i].tolist(),
                     diff_mm=(1000*(current[i]-target[k])).tolist(),velocity=v.tolist(),
                     alignment=float(v@M[i,:,2]/np.linalg.norm(v)),step_m=DIST[k])
                print(report[k],flush=True)
        (DEST/'event.json').write_text(json.dumps(report,indent=1))
        if len(report)==4:solver.measure(d,a)
if __name__=='__main__':run()
