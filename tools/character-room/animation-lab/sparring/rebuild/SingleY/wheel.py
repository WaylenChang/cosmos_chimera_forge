"""Optimize elbow plane and roll about the hilt. Preserve the complete tip path."""
from base_y import *
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
import torch as T
T.set_num_threads(1)
T.set_default_dtype(T.float64)

def normal(a):return a/T.linalg.vector_norm(a,dim=-1,keepdim=True).clamp(min=1.e-8)
def mult(a,b):return (a@b[...,None]).squeeze(-1)
def skew(a):
    x,y,z=a.unbind(-1);o=x*0
    return T.stack((o,-z,y,z,o,-x,-y,x,o),-1).reshape(-1,3,3)
def rotate(axis,a):
    k=skew(axis)
    return T.eye(3)+a.sin()[:,None,None]*k+(1-a.cos())[:,None,None]*(k@k)
def match(a,b):
    m=skew(T.linalg.cross(a,b))
    return T.eye(3)+m+(m@m)/(1+(a*b).sum(-1))[:,None,None].clamp(min=.00001)

def optimize(q,p,j,axis,mask,interval=5,cycle=None):
    s=1 if j==14 else -1
    n=len(q)
    knots=np.linspace(0,n-1,int(np.ceil(n/interval))+1)
    basis=T.tensor(CubicSpline(knots,np.eye(len(knots)),bc_type='natural')(np.arange(n)))
    mask=T.tensor(mask)
    root,elbow,wrist=[T.tensor(p[:,i]) for i in range(j-2,j+1)]
    chest,upper,lower,palm=[T.tensor(q[:,i]) for i in range(j-3,j+1)]
    blade=T.tensor(axis)
    pivot=mult(palm,T.tensor([s*.052,-.041,0]))
    center=wrist+pivot
    reach=normal(wrist-root)
    u0=normal(elbow-root);v0=normal(wrist-elbow)
    pole0=normal(u0-reach*(reach*u0).sum(-1,keepdim=True))
    xx=T.tensor([[1.,0,0]]).expand(n,3)
    def objective(z,render=False):
        param=T.tensor(z.reshape(-1,6),requires_grad=True)
        paths=(basis@param)*mask[:,None]
        roll,swivel,ua,la,pitch,yaw=paths.unbind(-1)
        turn=rotate(palm[:,:,0],pitch)@rotate(palm[:,:,1],yaw)@rotate(blade,roll)
        hand=turn@palm
        w=center-mult(turn,pivot)+.562520027*(blade-mult(turn,blade))
        ray=normal(w-root)
        pole=mult(rotate(ray,swivel)@match(reach,ray),pole0)
        dist=T.linalg.vector_norm(w-root,dim=1,keepdim=True)
        r=dist.clamp(.042,.4628)
        forward=(.24**2-.223**2+r*r)/(2*r)
        mid=ray*forward+pole*(.24**2-forward**2).clamp(min=1.e-8).sqrt()
        U=match(u0,normal(mid))@upper@rotate(xx,ua)
        L=match(v0,normal(ray*r-mid))@lower@rotate(xx,la)
        if render:return T.stack((U,L,hand),1).detach().numpy(),paths.detach().numpy(),dist.detach().numpy()
        local=T.stack((chest.mT@U,U.mT@L,L.mT@hand),1)
        dv=local.diff(dim=0)
        speed=(dv**2).sum((-1,-2))
        bend=local[:,2,0,0]
        loss=(T.relu(.38-bend)**2).sum()*13-.28*bend.sum()
        loss+=((paths**2)*T.tensor([.080,.064,.085,.055,11.,11.])).sum()
        loss+=.75*local[:,2,1,2].square().sum()*.06
        loss+=.4*local[:,2,2,1].square().sum()*.05
        loss+=4.e4*T.relu(dist-.4625).square().sum()
        loss+=8*speed.sum()+115*T.relu(speed-.031).square().sum()
        loss+=110*dv.diff(dim=0).square().sum()+12*paths.diff(dim=0).square().sum()
        loss+=.12*T.relu(10*mid[:,0]*-s).square().sum()
        if cycle:
            # Pin a single repeating parameter path across equal source phases.
            a,b,c=cycle
            loss+=40*(paths[a:b]-paths[b:c]).square().sum()
        loss.backward()
        return float(loss.detach()),param.grad.numpy().ravel()
    init=np.zeros((len(knots),6))
    def fit(x):
        return minimize(objective,x.ravel(),method='L-BFGS-B',jac=True,options={'maxiter':150,'ftol':1e-9,'maxcor':8})
    result=fit(init)
    def score(r):
        z=objective(r.x,True)[0]
        return np.degrees(np.arccos(np.clip(dot(z[:,1,:,0],z[:,2,:,0]),-1,1))).max()
    for angle0 in [-2.,2.]:
        if score(result)<92:break
        trial=init.copy()
        peak=np.argmax(bend(q,j))
        trial[:,0]=angle0*np.exp(-((knots-peak)/25)**2)
        test=fit(trial)
        if score(test)<score(result)-1 or score(test)<=score(result)+1 and test.fun<result.fun:result=test
    data,angles,dist=objective(result.x,True)
    return data,angles,float(dist.max())

@lru_cache(None)
def roll_series(j):
    from audit_x import tracks
    rows,edges,keys,meta=tracks('dual','X')
    seq=['atk_flurry_start','atk_flurry_loop','atk_flurry_loop','atk_flurry_finish']
    blocks=[];offset={};total=0;starts=[]
    for i,id in enumerate(seq):
        if i:
            v,c=edges['sq_'+seq[i-1]+'__'+id]
            middle=v[2:-2:2]
            blocks.append(middle);total+=len(middle)
        part=rows[id][0]
        start=2 if i else 0
        if i<3:part=part[:-2]
        starts.append(total-start)
        offset.setdefault(id,total-start)
        blocks.append(part[start:]);total+=len(part)-start
    x=np.vstack(blocks).astype(float)
    q=world(matrix(x[:,3:215].reshape(-1,N,4)))
    p=fk(q,x[:,:3]);i=215+(10 if j==14 else 0)
    axis=matrix(x[:,i+3:i+7])[:,:,1]
    frame=np.arange(len(q))
    mask=smoothstep(np.minimum(frame,frame[-1]-frame)/20)
    a,b,c=starts[1:]
    result=optimize(q,p,j,axis,mask,interval=4,cycle=(a,b,c))
    return result[1],offset
def apply_curve(q,p,j,axis,paths):
    s=1 if j==14 else -1
    root,elbow,wrist=[p[:,i] for i in range(j-2,j+1)]
    upper,lower,palm=[q[:,i] for i in range(j-2,j+1)]
    roll,swivel,ua,la,pitch,yaw=paths.T
    def rv(ax,a):return R.from_rotvec(ax*a[:,None]).as_matrix()
    turn=rv(palm[:,:,0],pitch)@rv(palm[:,:,1],yaw)@rv(axis,roll)
    lever=mul(palm,[s*.052,-.041,0])+axis*.562520027
    w=wrist+lever-mul(turn,lever)
    ref=unit(wrist-root);ray=unit(w-root)
    old=elbow-root
    pole=mul(rv(ray,swivel)@aim(ref,ray),unit(old-dot(old,ref)[:,None]*ref))
    r=norm(w-root)[:,None].clip(.042,.4628)
    x=(.24**2-.223**2+r*r)/(2*r)
    mid=ray*x+pole*np.sqrt(.24**2-x*x)
    U=aim(old,mid)@upper@spin(np.degrees(ua),0,0)
    L=aim(wrist-elbow,ray*r-mid)@lower@spin(np.degrees(la),0,0)
    return np.stack((U,L,turn@palm),1)
def fix(q,h,it,c,slot,log=False):
    p=fk(q,h)
    for k,v in it.items():
        s=side(k);j=14 if s==1 else 37
        axis=matrix(v[:,3:7])[:,:,1]
        frame=np.arange(len(q));mask=np.ones(len(q))
        if not slot.endswith(('loop','finish')):mask*=smoothstep(frame/20)
        if not slot.endswith(('loop','start')):mask*=smoothstep((frame[-1]-frame)/20)
        old=q[:,j].copy()
        before=bend(q,j).max()
        if slot.startswith('atk_flurry_'):
            curves,offset=roll_series(j)
            ix=np.arange(len(q))+offset[slot]
            angles=curves[ix]
            data=apply_curve(q,p,j,axis,angles)
            dist=0
        else:data,angles,dist=optimize(q,p,j,axis,mask)
        q[:,j-2:j+1]=data
        turn=q[:,j]@transpose(old)
        q[:,j+1:j+16]=turn[:,None]@q[:,j+1:j+16]
        v[:,:3]+=length(k)*(axis-mul(turn,axis))
        v[:,3:7]=quat(turn@matrix(v[:,3:7]))
        if slot.startswith('atk_flurry'):
            from axial import distribute
            distribute(q,j,slot,log)
        if log:
            print(slot,j,round(before,1),round(bend(q,j).max(),1),'step',np.round([angle(transpose(q[:,i-1])@q[:,i]).max() for i in range(j-2,j+1)],2),'corrections',np.round(np.degrees(abs(angles).max(0)),1),'reach',round(dist,3),flush=True)
if __name__=='__main__':
    capture('dual')
    for slot in ['atk_flurry','atk_flurry_start','atk_flurry_loop','atk_flurry_finish','atk_spin','atk_cross']:
        t,p,q,it,c=get('B',name('dual','X'),slot)
        fix(q,p[:,1],it,c,slot,True)
