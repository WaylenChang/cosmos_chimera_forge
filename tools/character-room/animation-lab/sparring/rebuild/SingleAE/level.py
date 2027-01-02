"""A level strike inside the original planted spin. All times in native keys."""
from action_ae import *
from skating import curve

ENTRY,EXIT=-20,48
def phase(x,secondary):
    # The full measured revolution excludes both the incoming drop and
    # the outgoing lift. Ensure nonzero speed well outside both ends.
    rows=[(-48,-168,0),(-22,-121,3.1),(-12,-78,5.1),
          (0,0,9.6),(11,76,5.25),(31,179,4.94),(50,262,3.3),(84,319,.3)]
    if secondary:
        rows=[(-48,-190,0),(-22,-128,4.6),(-10,-59,5.7),
              (0,0,5.8),(16,93,5.84),(34,190,5.05),(50,267,3.7),(84,309,0)]
    return curve(x,rows)
def turns(s,q,h,it,c):
    hit=c['event']['tick'];x=np.arange(len(h))-hit
    c['level']=[hit+ENTRY,hit+EXIT]
    w=smoothstep((x+61)/39)*(1-smoothstep((x-50)/53))
    p=fk(q,h)
    for k,v in it.items():
        if 'shield' in k:continue
        d=side(k);second=d==1
        j=12 if second else 35
        phi=phase(x,second)
        reach=spin(0,phi,0)
        # Use the authored contact elbow and its bend plane as the
        # rotating template. Move the two hands on separate high/low lines.
        aim0=q[hit,j+2]@matrix(v[hit:hit+1,3:7])[0]
        axis=aim0[:,1]
        level=aim(axis[None],(axis*[1,0,1])[None])[0]
        turn=reach@level
        r=q.copy()
        r[:,j:j+18]=turn[:,None]@q[hit,j:j+18]
        pp=fk(r,h)
        goal=pp[:,j+2].copy()
        baseline=1.225 if second else 1.005 if s=='dual' else 1.093
        goal[:,1]=baseline+.012*np.sin(np.deg2rad(phi))-mul(r[:,j+2],seat(d,k))[:,1]
        radial=unit((goal-p[:,j])*[1,0,1])
        goal+=radial*(.034+.014*np.cos(np.deg2rad(phi)))[:,None]
        swivel(r,pp,j,goal)
        # Only transition the upper arm, forearm and wrist in local
        # space. The digits keep their parent-relative grasp.
        seg=slice(j,j+3)
        L=unpack_q(q);A=signfix(quat(L[:,seg]));B=signfix(quat(unpack_q(r)[:,seg]))
        for i in (-42,76):
            ix=hit+i
            mask=(x<0) if i<0 else (x>=0)
            B[mask]*=np.where((A[ix]*B[ix]).sum(-1,keepdims=True)<0,-1,1)
        if second:
            # Shape the preparatory roll before the free hand opens.
            # The old raised sweep has a different pronation in this span.
            pre=(x>-61)&(x<-22)
            # Keep the two tangents. In the middle, unwind directly
            # between the stable endpoints of the two poses.
            u=x[pre]
            left=hit-61+3*np.tanh((u+61)/3)
            right=hit-22+3*np.tanh((u+22)/3)
            A[pre]=unitq(gather(A,left));B[pre]=unitq(gather(B,right))
            B[pre]*=np.where((A[hit-42]*B[hit-42]).sum(-1,keepdims=True)<0,-1,1)
        L[:,seg]=matrix(mix(A,B,w))
        q[:,j:j+18]=world(L)[:,j:j+18]

