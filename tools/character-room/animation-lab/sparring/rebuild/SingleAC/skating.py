"""One sustained turn. Transfer momentum to the implement from a single pivot."""
from action_ac import *
from scipy.interpolate import CubicHermiteSpline
def curve(x,rows):
    t,y,d=np.array(rows,float).T
    return CubicHermiteSpline(t,y,d)(x.clip(t[0],t[-1]))
def yaw(v):
    return np.degrees(np.unwrap(np.arctan2(v[:,0],v[:,2])))
def turns(s,q,h,it,c):
    i=c['event']['tick'];t=np.arange(len(h));x=t-i
    paired=s=='dual'
    mass={'dual':0.,'dagger_wand_1h':.2,'sword_1h':.5,'sword_shield_guard':.82,'axe_1h':1.}[s]
    u=x/(.94+.065*mass)
    # No second wind after the hit. Keep angular velocity positive through
    # the back half until the free foot sets down. The rib cage catches up.
    hips=curve(u,[(-60,-22,0),(-36,-19,1),(-22,12,3.2),(0,98,4.8),
                   (19,195,5.25),(39,291,4.0),(58,349,1.65),(78,362,0)])
    chest=curve(u,[(-55,-54,0),(-35,-43,1.8),(-20,4,4.4),(0,107,5.7),
                    (20,215,5.1),(40,307,3.8),(59,360,1.6),(78,373,0)])
    envelope=smoothstep((u+72)/30)*(1-smoothstep((u-64)/35))
    target=hips
    dh=(target-yaw(q[:,1,:,2]))*envelope
    dc=(chest-yaw(q[:,4,:,2]))*envelope
    before=fk(q,h)
    for a,b,f in [(1,2,0),(2,3,.35),(3,4,.68),(4,7,1),(11,30,1),(34,N,1),(7,11,0),(30,34,0)]:
        rotate(q,a,b,spin(0,(1-f)*dh+f*dc,0))
    # Extend from the single support. Preserve the original lead boot
    # station as the other foot travels with the rotating pelvis.
    p=fk(q,h)
    w=smoothstep((u+39)/18)*(1-smoothstep((u-55)/20))
    gate=smoothstep((u+49)/19)*(1-smoothstep((u-58)/22))
    h[:,1]+=w*(.724+.009*np.cos((u-7)/14)-h[:,1])
    # All of the turn is taken on the same forefoot. Keeping its lowest
    # vertex stationary allows a changing heel angle without a moving skate.
    anchor=np.array([.041,.002,.245 if paired else -.021])
    h+=w[:,None]*(anchor-h)*[1,0,1]
    roll=spin(0,hips-hips[i],0)
    for j in (1,7,8):
        q[:,j]=blend(q[:,j],roll@q[i,j],w)
    foot=spin(27,hips+8,6)
    for j in (9,10):
        q[:,j]=blend(q[:,j],foot,gate)
    p=fk(q,h)
    targets={}
    for j in (9,32):
        y,step=shoes(p,q,j)
        goal=p[:,j].copy()
        if j==9:
            pts=np.vstack([vertices(9),vertices(10)+LOCAL[10,:3,3]])
            ball=pts[(pts@spin(27,0,6).T)[:,1].argmin()]
            goal=mix(before[:,j],anchor-mul(foot,ball),gate)
            goal[:,1]=p[:,j,1]-y+.002+(.023*4*gate*(1-gate))
        else:
            goal=mix(before[:,j],goal,w)
            goal[:,1]=np.maximum(p[:,j,1],p[:,j,1]-y+.002)
            # Load the outside foot during the short heel-to-toe transfer.
            transfer=(smoothstep((u+63)/14)*(1-smoothstep((u+30)/19))
                      +smoothstep((u-41)/17)*(1-smoothstep((u-80)/15)))
            pos=goal.copy()
            pos[:,1]=p[:,j,1]-y+.002
            for at,amp in [(-40,-1),(69,1)]:
                on=(u*amp>0)
                ground=i+int(at*(.94+.065*mass))
                pos[on,0]=np.clip(pos[ground,0],-.19,-.083)
                pos[on,2]=np.clip(pos[ground,2],h[ground,2]-.095,h[ground,2]+.095)
            goal=mix(goal,pos,transfer)
        targets[j]=goal
    reach(q,h,targets)
    p=fk(q,h)
    feet={j:p[:,j]+slip_correct(p,q,j) for j in (9,32)}
    # A change of support must carry the entire unweighted foot between
    # the two anchored toe positions, including any accumulated toe roll.
    for j in (9,32):
        high=shoes(p,q,j)[0]>.015
        changes=np.diff(np.r_[0,high,0])
        for start,end in zip(*[np.flatnonzero(changes==v) for v in (1,-1)]):
            if start<2 or end>=len(t)-2 or end-start>34:continue
            lo=start-1;hi=end
            for coord in [0,2]:
                z=feet[j][:,coord]
                z[lo:hi+1]=curve(t[lo:hi+1],[(lo,z[lo],z[lo]-z[lo-1]),(hi,z[hi],z[hi+1]-z[hi])])
    reach(q,h,feet)
    # Carry the working point on one arc. The shoulder leads only while
    # approaching the beat. Release that lead continuously into recovery.
    k=c['event']['key'];j=37
    p=fk(q,h);v=it[k]
    tip=p[:,j]+mul(q[:,j],seat(-1,k))+length(k)*(q[:,j]@matrix(v[:,3:7]))[:,:,1]
    shoulder=p[:,35]
    angle=yaw(tip-shoulder)
    a=angle[i]
    omega=8.85-.66*mass
    path=curve(u,[(-51,-97,0),(-32,-122,0),(-22,-111,2.4),(-10,-70,5.4),
                  (0,0,omega),(11,72,5.45),(28,153,4.7),(49,237,3.3),
                  (69,276,1.2),(95,308,.95)])
    w=smoothstep((u+60)/29)*(1-smoothstep((u-77)/45))
    shift=(a+path-angle)*w
    rotate(q,35,N,spin(0,shift,0))
    if paired:
        rotate(q,12,30,spin(0,.6*shift,0))
    elif s in SHIELDS:
        rotate(q,12,30,spin(0,.32*shift,0))
