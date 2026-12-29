"""Original dual-grip paddle, standing vessel and moving liquid for 479."""
import numpy as np
from motion465_prop import Mesh
from motion433_guard import rot

CAULDRON=np.array([-.018,0.,.411])
LEVEL=.794
RIM=.881
INSIDE=.173
FLOOR=.635
UPPER=.120
YAW={'Left':-35.,'Right':41.}
LOW=-.420

def geometry():
    stick=Mesh()
    brass=[.88,.47,.087]
    wood=[.38,.157,.067]
    dark=[.14,.060,.030]
    jade=[.033,.278,.254]
    iron=[.085,.133,.157]
    # The blade stirs below the surface. Its two narrow edges face +/-Z.
    stick.rings([(LOW,0),(LOW,.019),(-.410,.031),(-.396,.034),(-.338,.028),(-.315,.018),(-.302,.014)],wood,16)
    for j,(x,y,z) in enumerate(stick.pos):
        stick.pos[j][2]*=np.interp(y,[-.420,-.338,-.302],[.27,.34,1])
    stick.rings([(-.302,.014),(-.117,.014),(-.106,.018),(-.098,.018),(-.088,.0168),(-.076,.0174)],wood,16)
    join=len(stick.pos)
    stick.rings([(-.106,.0179),(-.103,.0186),(-.100,.0186),(-.098,.0179)],brass)
    # Tapered upper octagon and cylindrical lower grip. Both contact profiles are
    # aligned with the same local wrist calibration used by the rig solver.
    start=len(stick.pos)
    ends=[(-.076,.0174),(.055,.0174),(.065,.01654),(.175,.01825)]
    stick.rings(ends,dark,16)
    for j,(x,y,z) in enumerate(stick.pos[start:]):
        side='Left' if y<=.055 else 'Right'
        if side=='Right':
            r=.016+.003*(y-UPPER+.089)/.19
            if j%2==1:
                r*=np.cos(np.pi/8)
            x,z=np.array([x,z])*r/np.hypot(x,z)
        stick.pos[start+j]=rot(YAW[side])@np.array([x,y,z])
    for j in range(4):
        k=start+16*j
        shift=-2 if j<2 else 2
        stick.pos[k:k+16]=np.roll(np.array(stick.pos[k:k+16]),-shift,axis=0).tolist()
    stick.pos[join-16:join]=stick.pos[start:start+16]
    # Continue the upper profile into the rounded end cap with a short transition.
    stick.rings([(.175,.0182),(.190,.0188),(.205,.0185),(.227,.0178),(.230,.021),(.251,.021),(.257,.017),(.257,0)],wood,16)
    tail=16*(len(ends)-1)
    stick.pos[start+tail+16:start+tail+32]=stick.pos[start+tail:start+tail+16]
    stick.rings([(.229,.020),(.231,.022),(.236,.022),(.238,.0208)],brass)
    stick.rings([(.249,.0208),(.251,.0212),(.256,.018),(.257,.017),(.258,0)],jade)
    vessel=Mesh()
    vessel.rings([(0,0),(0,.155),(.024,.158),(.055,.136),(.084,.104),(.125,.084),
        (.444,.084),(.475,.097),(.501,.122),(.565,.139),(.573,.139),(.582,.123)],iron,48)
    vessel.rings([(.061,.126),(.070,.124),(.076,.116),(.084,.102)],brass,48)
    vessel.rings([(.415,.083),(.418,.089),(.432,.089),(.435,.083)],brass,48)
    vessel.rings([(.572,0),(.572,.108),(.591,.151),(.628,.185),(.695,.204),(.737,.209),
        (.785,.203),(.848,.187),(.859,.194),(.872,.196),(RIM,.188),(RIM,INSIDE),
        (FLOOR,INSIDE),(FLOOR,0)],jade,64)
    vessel.rings([(.846,.187),(.855,.197),(.872,.198),(.882,.188),(.882,.179),(.880,.179)],brass,64)
    vessel.rings([(.695,.203),(.699,.207),(.706,.208),(.710,.205)],brass,64)
    liquid=Mesh()
    liquid.rings([(0,r) for r in np.linspace(INSIDE-.0004,0,23)],[.48,.105,.74],64)
    # A mild spiral in the surface color reads at 1x with no secondary particles.
    for j,(x,y,z) in enumerate(liquid.pos):
        r=np.hypot(x,z)
        a=np.arctan2(z,x)
        t=(.5+.5*np.cos(3*a-62*r))**4*min(1.,r/.025)
        liquid.color[j]=[.35+.28*t,.062+.22*t,.56+.21*t]
    return {'paddle':stick.mesh(),'cauldron':vessel.mesh(),'liquid':liquid.mesh()}

def motion(t,paths,mounts):
    origin,rotation,_=map(np.array,zip(*paths))
    center=CAULDRON+[0,LEVEL,0]
    return dict(origin=origin,rotation=rotation,cauldron_origin=CAULDRON,
                liquid_origin=center,liquid_rotation=np.array([rot(360*f/t[-1]) for f in t]),
                mount=mounts['Right'],left_mount=mounts['Left'])
