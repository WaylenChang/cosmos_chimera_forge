"""Fit the five moving finger shells to the tapered octagonal handle in palm space."""
from base_w import *
import torch as t
t.set_num_threads(2)
t.set_default_dtype(t.float64)
def fit():
    n=65
    a=t.linspace(0,np.pi,n)
    curl=t.tensor([[25.,25.,12.]]+[[36.,59.,48.]]*4)
    release=t.sin(a[:,None,None])**2*t.tensor([0.,.62,.88,.94,.96])[None,:,None]
    rest=curl[None]*(1-release)
    yaw=t.zeros_like(rest);yaw[:,0,0]=7
    init=t.stack([rest,yaw],-1)
    z=init.clone().requires_grad_(True)
    origins=t.tensor((POS[15:30]-POS[14]).reshape(5,3,3)[:,0]*1000)
    links=t.tensor(LOCAL[15:30,:3,3].reshape(5,3,3)*1000)
    shell=t.tensor(np.stack([vertices(i) for i in range(15,30)]).reshape(5,3,-1,3)*1000)
    axis=t.stack([a.sin(),a*0,a.cos()],1)
    def run():
        bend,spread=(z*np.pi/180).unbind(-1)
        c,d=bend.cos(),bend.sin();u,v=spread.cos(),spread.sin()
        local=t.stack([u*c,u*d,v,-d,c,c*0,-v*c,-v*d,u],-1).reshape(n,5,3,3,3)
        q=[local[:,:,0]];p=[origins.expand(n,-1,-1)]
        for i in [1,2]:
            p.append(p[-1]+(q[-1]@links[None,:,i,:,None]).squeeze(-1))
            q.append(q[-1]@local[:,:,i])
        rot=t.stack(q,2)
        x=(shell@rot.transpose(-1,-2)+t.stack(p,2)[:,:,:,None,:]).flatten(2,3)-t.tensor([52.,-41.,0.])
        y=(x*axis[:,None,None]).sum(-1)
        u=x[:,:,:,1].abs()
        v=(x[:,:,:,0]*a.cos()[:,None,None]-x[:,:,:,2]*a.sin()[:,None,None]).abs()
        r=t.maximum(u,v)+.41421356237*t.minimum(u,v)
        gap=r-(15.7+(y+58.7)*2.9/122.)
        g=gap.amin(-1)
        loss=(t.relu(-gap+.055).square().sum(-1)*6+(g-.37).square()*(1-release.squeeze(-1))**8).mean()+.2*(g[:,1]-.37).square().mean()
        loss+=.002*((z-init)**2).mean()+2.2*(t.diff(z,n=2,dim=0)**2).mean()+.07*(t.diff(z,dim=0)**2).mean()
        loss+=.3*(t.relu(-bend*57.3-4)**2+t.relu(bend*57.3-91)**2+t.relu(spread.abs()*57.3-20)**2).mean()
        return loss,rot,g
    z.data.copy_(t.tensor(np.load(W/"angles.npy")))
    opt=t.optim.LBFGS([z],max_iter=240,line_search_fn='strong_wolfe')
    def closure():
        opt.zero_grad();loss,_,_=run();loss.backward();return loss
    opt.step(closure)
    loss,Q,g=run()
    print('shell minimum and maximum mm',g.amin(0).tolist(),g.amax(0).tolist(),flush=True)
    for s in [1,-1]:
        diag=np.diag([s,1.,1.])
        x=diag@Q.detach().numpy().reshape(n,15,3,3)@diag
        np.save(W/('grasp%d.npy'%s),quat(x))
    np.save(W/'angles.npy',z.detach().numpy())
if __name__=='__main__':fit()


