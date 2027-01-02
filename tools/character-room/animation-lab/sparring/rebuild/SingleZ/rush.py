"""A cyclic two-step drive with a planted shield punch on release."""
from base_z import *
from motion import peak
from functools import lru_cache
from copy import deepcopy
@lru_cache(None)
def sequence(s):
    from actions import load_y,rotate,limb,mount
    _,hr,qr,tools,_=load_y(s,'run')
    _,hi,qi,base,c=load_y(s,'idle')
    _,_,guard,props,block=load_y(s,'block')
    x=np.arange(-88,217)
    n=len(x);r=x-88
    progress=smoothstep((x+65)/48)*(1-smoothstep((r-19)/51))
    brace=smoothstep((x+86)/47)*(1-smoothstep((r-43)/71))
    punch=peak(r,6,28,46)
    absorb=peak(r,27,42,72)
    wind=peak(x,-86,-52,-16)
    # Close an 88-frame gait, blending adjacent stride samples across the seam.
    phase=x%88
    def cycle(a):
        return mix(a[88+phase],a[phase],smoothstep(phase/88))
    local=signfix(quat(unpack_q(qr)))
    gait=world(matrix(cycle(local)))
    # Strip root distance before repeating the height, sway and transfer.
    drift=(hr[176]-hr[88])*[1,0,1]
    sw=hr-np.arange(len(hr))[:,None]*drift/88
    h=mix(hi[:n],cycle(sw),progress)
    h[:,1]-=.091*wind+.069*absorb+.025*brace+.037*peak(r,7,24,41)+.034*peak(x,-48,-29,-7)
    h[:,2]+=np.cumsum(progress)*drift[2]/88-.07*wind+.116*punch-.043*absorb
    q=blend(qi[:n],gait,progress)
    # Rear arm and rib cage take an independent beat. Keep the shield face
    # square by aiming its world frame independently of the running clavicle.
    sample=np.broadcast_to(guard[39],q.shape)
    phi=x*np.pi/44
    roll=brace*(3*np.cos(phi)-4)-6*wind+7*absorb
    yaw=brace*(3*np.sin(phi)-6)-16*punch+7*absorb
    pitch=brace*(3*np.cos(2*phi)-1)+7*wind+12*punch-8*absorb
    lean=spin(pitch,yaw,roll)
    for a,b in [(2,7),(11,30),(34,N)]:
        q[:,a:b]=blend(qi[:n,a:b],lean[:,None]@sample[:,a:b],brace)
    heavy=1 if s=='axe_1h' else 0
    limb(q,37,brace*(12+6*np.cos(phi))-17*punch,brace*(-34-7*heavy+9*np.sin(phi))+18*absorb,brace*(13+7*heavy)+13*punch)
    frame=spin(-4*brace+2*brace*np.sin(2*phi)-7*punch+6*absorb,brace*(-2+2*np.cos(phi)),3*brace)
    q[:,14:30]=blend(qi[:n,14:30],frame[:,None]@sample[:,14:30],brace)
    pos=fk(q,h)
    goal=h+np.c_[.076+.017*np.cos(phi)-.069*punch,.396+.017*np.sin(2*phi)+.049*punch,.443+.008*np.cos(phi)+.197*punch-.092*absorb-.056*wind]
    swivel(q,pos,12,mix(pos[:,14],goal,brace))
    # Explicit alternating support. Acceleration, full strides and the
    # short stopping step have different distances, but each landing keeps
    # the same world-space shoe until toe-off.
    original=fk(qi,hi)
    for j,side_sign in [(9,1),(32,-1)]:
        ankle=np.tile(original[0,j],(n,1))
        ao=np.tile(qi[0,j],(n,1,1))
        toe=np.tile(qi[0,j+1],(n,1,1))
        lifts=np.zeros(n)
        steps=[(-63,-18,0), (18,70,88),(106,160,216)] if j==9 else [(-86,-63,-44),(-26,26,44),(62,114,132),(146,195,216)]
        for lo,hi_x,land in steps:
            u=np.clip((x-lo)/(hi_x-lo),0,1)
            target=original[-1,j]+(h[-1]-hi[-1])*[1,0,1] if land==216 else np.array([.095*side_sign,0,h[land+88,2]+.038])
            if land in (-44,132):
                target[2]=h[88,2]+.038+land*drift[2]/88
            ankle=mix(ankle,np.tile(target,(n,1)),smoothstep(u))
            lifts+=np.sin(u*np.pi)**2*(.049 if land==-44 else .085 if land==216 else .17)
        swing=spin(145*lifts,0,0)
        q[:,j]=swing@ao
        q[:,j+1]=swing@toe
        pos=fk(q,h)
        y,_=shoes(pos,q,j)
        ankle[:,1]=pos[:,j,1]+.003-y+lifts
        swivel(q,pos,j-2,ankle)
    it={}
    for k,v in props.items():
        it[k]=np.tile(v[39],(n,1))
        it[k][:,3:7]=quat(blend(matrix(base[k][:n,3:7]),matrix(it[k][:,3:7]),brace))
    return q,h,it,c,block
def rush(s,slot):
    from actions import PHASES,mount,finish
    q,h,it,idle,block=sequence(s)
    which=PHASES.index(slot)
    a,b=[(0,88),(88,176),(176,304)][which]
    # Keep exact seam keys while tightening the running cadence.
    ticks=[72,60,110][which]
    u=np.arange(ticks+1)/ticks
    phase=a+u*(b-a)+((88/60)*ticks-(b-a))*(u*(1-u)*(1-2*u))
    h=gather(h,phase);h-=h[0]*[1,0,1]
    q=world(matrix(gather(signfix(quat(unpack_q(q))),phase)))
    it={k:gather(v,phase) for k,v in it.items()}
    k=next(k for k in it if 'shield' in k)
    c=deepcopy(idle)
    c.update(id='chr_atk_'+s+'_'+slot[4:],label=('劍盾' if s=='sword_shield_guard' else '斧盾')+'・重盾衝擊・'+['起勢','持續','結束'][which],
             hold='R',source='Z',selected='Z',donors=[idle['id'],block['id'],'run'],turns={k:[0]*len(q) for k in it},
             event=dict(mode='melee',tick=int(np.argmin(abs(phase-a-[78,44,28][which]))),key=k,accents={},surface='shield'),inputFrames=[0,66])
    mount(q,h,it,c)
    return finish(np.arange(len(h))/120,q,h,it,c,slot)

