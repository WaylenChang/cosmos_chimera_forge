"""B works from the locked binary A and a reviewed three-view contact sheet."""
from sweep2 import *
PARENT='8f15921d44a28bc8789a214ef1138fc2b7615e000877845f55ccb4406c305675'

def edit():
    proof=json.loads((WORK/'A-validation.json').read_bytes())
    assert proof['sha']==PARENT==sha(OUT/'A'/(SLOT+'.glb'))
    assert not proof['contacts'] and proof['browser']['sha']==PARENT
    t,p,q,it,m=get('A',SLOT,'attack')
    # refn58 shows a low hold, a short step through the cut, then a sustained
    # low finish. Its grip and edge are obscured. Use only the visible beats.
    n=len(t);u=np.linspace(0,1,n)
    active=window(u,.016,.25,.715,.975)
    p0,q0,_,o0,m0=start('B')
    o=next(iter(it.values()))
    axis=matrix(o[:,3:7])[:,:,1]
    center=o[:,:3]-(p[:,12]+p[:,35])*.5
    idle=np.broadcast_to(q0,q.shape)
    q=blend(idle,q,window(u,.02,.185,.84,.985))
    h=p[:,1].copy()
    wind=smooth_peak(u,.012,.27,.465)
    transfer=smooth_peak(u,.238,.443,.64)
    drive=smooth_peak(u,.31,.508,.685)
    finish=smooth_peak(u,.45,.637,.883)
    recover=smooth_peak(u,.695,.838,.978)
    h+=col(-.034*wind+.035*drive+.023*finish,-.053*wind-.036*transfer-.042*finish,
           -.032*wind+.053*drive+.025*finish)
    for j,s in ((1,1.),(2,.98),(3,.95),(4,.94),(11,.94),(34,.94),(5,.52),(6,.18)):
        # Hip lead before the shoulders. Keep head movement smaller and look into the stroke.
        lead={1:.057,2:.032,3:.012}.get(j,0.)
        yaw=-12*wind+14*smooth_peak(u+lead,.262,.459,.641)+5*finish
        q[:,j]=spin(s*(4.1*drive+5.3*finish-1.5*wind),s*yaw,s*(-3.8*wind+4*drive))@q[:,j]
    # The grip centre is still driven by A. Widen the wind-up, extend the arc,
    # soften the low catch and lift into a restrained recovery.
    offset=o0-.5*(p0[12]+p0[35])
    center=mix(np.broadcast_to(offset,center.shape),center,window(u,.015,.141,.864,.985))
    center+=col(-.049*wind+.024*transfer-.008*finish,.069*wind-.024*finish-.041*recover,
                .013*wind+.012*transfer+.018*finish)
    elevation=11*wind-4*finish-8*recover
    shaftYaw=turn(axis)
    shaftPitch=np.rad2deg(np.arcsin(axis[:,1]))
    axis=ray(shaftYaw-9*wind+4*finish,shaftPitch+elevation)
    feet=np.array([p[:,9],p[:,32]])
    feet[1,:,0]-=.05*ramp(u,.073,.234)*(1-ramp(u,.73,.926))
    feet[1,:,2]+=.067*ramp(u,.299,.46)*(1-ramp(u,.735,.926))
    feet[1,:,1]+=.014*smooth_peak(u,.303,.389,.48)
    for slot,j in enumerate([9,32]):
        feet[slot]=mix(np.broadcast_to(p0[j],feet[slot].shape),feet[slot],window(u,0,.052,.954,1))
    poles=np.stack([p[:,13]-p[:,12],p[:,36]-p[:,35]],axis=1)
    scale=1+.16*wind-.339*np.exp(-((u-.442)/.072)**2)+.105*finish+.072*recover
    times=np.r_[0,np.cumsum(np.diff(t)*.5*(scale[:-1]+scale[1:]))]
    return dict(t=times,u=u,h=h,q=q,feet=feet,active=active,center=center,axis=axis,poles=poles,sourceFrame=np.array(m['sourceFrame']))
if __name__=='__main__':bake('B',edit())

