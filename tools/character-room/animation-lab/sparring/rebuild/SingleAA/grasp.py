"""Fit the actual finger shells around two opposite handle facets in palm space."""
from base_aa import *
import torch as t
t.set_default_dtype(t.float64)
t.set_num_threads(2)
def fit():
    n=65
    a=t.linspace(0,np.pi,n)
    u=a/np.pi
    init=t.tensor(np.load(W/'angles.npy'))
    init[:,0,0,0]=73-59*t.exp(-((u-.704)/.155)**2)
    init[:,0,1,0]=14
    init[:,0,2,0]=12
    init[:,0,:,1]=0
    init[:,0,0,1]=0
    # Thumb opposition changes its bend plane around the palm.
    phi=(t.exp(-((u-.75)/.095)**2)*52).requires_grad_(True)
    init[:,1:,0,0]+=10*t.sin(a[:,None]).square()
    z=init.clone().requires_grad_(True)
    origins=t.tensor((POS[15:30]-POS[14]).reshape(5,3,3)[:,0]*1000)
    links=t.tensor(LOCAL[15:30,:3,3].reshape(5,3,3)*1000)
    shell=t.tensor(np.stack([vertices(i) for i in range(15,30)]).reshape(5,3,-1,3)*1000)
    axis=t.stack([a.sin(),a*0,a.cos()],1)
    across=t.stack([a.cos(),a*0,-a.sin()],1)
    def smooth(x):
        v=x.clamp(0,1);return v*v*(3-2*v)
    # The thumb passes the load to the index, with the ulnar pair
    # supporting the opposite facet until the thumb locks again.
    low=smooth((.6-u)/.14)
    high=smooth((u-.63)/.17)
    inner=t.stack([low,smooth((u-.22)/.23),u*0,u*0,u*0],1)
    outer=t.stack([high,smooth((.24-u)/.2),smooth((.35-u)/.25)+smooth((u-.76)/.24)*0,smooth((.61-u)/.21),smooth((.8-u)/.12)],1)
    contact_weight=t.maximum(inner,outer)
    contact_weight[:,0:2]=1
    contact_weight=t.maximum(contact_weight,(1-t.sin(a).square())[:,None]**3)
    def run():
        bend,spread=(z*np.pi/180).unbind(-1)
        c,d=bend.cos(),bend.sin();u,v=spread.cos(),spread.sin()
        local=t.stack([u*c,u*d,v,-d,c,c*0,-v*c,-v*d,u],-1).reshape(n,5,3,3,3)
        twist=t.stack([phi,*[0*phi]*4],1)*np.pi/180
        ci,si=twist.cos(),twist.sin()
        rot0=t.stack([ci*0+1,ci*0,ci*0,ci*0,ci,-si,ci*0,si,ci],-1).reshape(n,5,3,3)
        q=[rot0@local[:,:,0]];p=[origins.expand(n,-1,-1)]
        for i in [1,2]:
            p.append(p[-1]+(q[-1]@links[None,:,i,:,None]).squeeze(-1))
            q.append(q[-1]@local[:,:,i])
        rot=t.stack(q,2)
        pts=shell@rot.transpose(-1,-2)+t.stack(p,2)[:,:,:,None,:]
        x=pts.flatten(2,3)-t.tensor([52.,-41.,0.])
        y=(x*axis[:,None,None]).sum(-1)
        perp=(x*across[:,None,None]).sum(-1)
        u=x[:,:,:,1].abs();v=perp.abs()
        gap=t.maximum(t.maximum(u,v)+.41421356237*t.minimum(u,v)-(15.7+(y+58.7)*2.9/122.),t.maximum(-58.7-y,y-63.3))
        g=gap.amin(-1)
        # Target a pad, not a single vertex near the knuckle. Two sides
        # of the cylinder must remain occupied even at the half turn.
        w=t.softmax(-gap*1.1,dim=-1)
        facet=(perp*w).sum(-1)
        pad=gap[:,:,18:].amin(-1)
        loss=(t.relu(.04-gap).square().sum(-1)*penalty+contact_weight*(g-.22).square()*6).mean()
        loss+=.025*(contact_weight*(pad-.45).square()).mean()
        loss+=.095*(inner*t.relu(12+facet).square()+outer*t.relu(12-facet).square()).mean()
        loss+=.01*(t.relu(10-facet.amax(1)).square()+t.relu(10+facet.amin(1)).square()).mean()
        # Do not tunnel the index through the guard when it points across the palm.
        guard=t.maximum(t.maximum(u-25,v-115),t.maximum(59-y,y-156))
        loss+=.04*t.relu(-guard).square().mean()
        loss+=.001*((z-init)**2).mean()+6*(t.diff(z,n=2,dim=0)**2).mean()+.15*(t.diff(z,dim=0)**2).mean()
        loss+=.6*(t.relu(-bend*57.3-6)**2+t.relu(bend*57.3-98)**2+t.relu(spread.abs()*57.3-28)**2).mean()
        loss+=.02*t.diff(phi).square().mean()+1.3*t.diff(phi,n=2).square().mean()+.0003*phi.square().mean()
        loss+=.3*t.relu(phi.abs()-68).square().mean()
        return loss,rot,g,facet
    for iters,penalty in [(180,.15),(230,2),(200,19)]:
        opt=t.optim.LBFGS([z,phi],max_iter=iters,line_search_fn='strong_wolfe')
        def closure():
            opt.zero_grad();loss,*_=run();loss.backward();return loss
        opt.step(closure)
        loss,Q,g,fac=run()
        print('loss',loss.item(),'range',g.min().item(),g[:,:2].max().item(),flush=True)
    np.save(AA/'abduction.npy',phi.detach().numpy())
    print('maxDelta',t.diff(z,dim=0).abs().max().item());print('mm',np.c_[g.detach().numpy()[::8],fac.detach().numpy()[::8]].round(1))
    for s in [1,-1]:
        diag=np.diag([s,1.,1.])
        x=diag@Q.detach().numpy().reshape(n,15,3,3)@diag
        np.save(AA/('grasp%d.npy'%s),quat(x))
    np.save(AA/'angles.npy',z.detach().numpy())
if __name__=='__main__':fit()
