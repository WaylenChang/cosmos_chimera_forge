"""Transfer load across both feet, keep the carrier on the weapon rim."""
from movement import *
from impact import arm
@lru_cache(None)
def phases(s):
    parts=[load_aa(s,id) for id in PHASES]
    def join(a,b,c):return np.concatenate([a[:-1],b[:-1],c])
    a,b,d=[x[1] for x in parts]
    h=join(a,b+a[-1]-b[0],d+a[-1]-b[0]+b[-1]-d[0])
    q=join(*(x[2] for x in parts))
    it={k:join(*(x[3][k] for x in parts)) for k in parts[0][3]}
    x=np.arange(len(h))-72;r=x-60
    w=smoothstep((x+67)/34)*(1-smoothstep((r-43)/49))
    p=fk(q,h)
    feet={}
    for j in [9,32]:
        offset=slip_correct(p,q,j)
        # The same running support straddles the two crop boundaries.
        for point in (72,132):
            env=smoothstep((12-np.abs(np.arange(len(h))-point))/6)
            offset-=env[:,None]*offset[point]
        feet[j]=p[:,j]+offset
    # Shoulder and hip ride over the loaded leg before the next step.
    swing=np.sin(x*np.pi/30)
    h[:,0]+=w*(.018*np.cos(x*np.pi/30)-.008*swing)
    h[:,1]+=w*(-.004*np.cos(x*np.pi/15)-.017)-.021*peak(r,18,32,50)
    h[:,2]+=.017*peak(r,14,24,38)
    h[:,2]+=.007*w*np.sin(x*np.pi/15)
    h[:,2]+=.017*peak(x,-16,-4,0)
    reach(q,h,feet)
    if s=='axe_1h':
        k,b=it.keys()
        frame=matrix(it[k][:,3:7])
        shield=q[:,14]@matrix(it[b][:,3:7])
        # Protract the clavicle before the arm approaches full extension.
        q[:,34]=spin(0,19*w+9*peak(r,11,24,39),0)@q[:,34]
        p=fk(q,h)
        origin=p[:,14]+mul(q[:,14],seat(1,b))
        # Kit542's cutting arc projects toward local +Z. Run the shaft
        # up the outside lip with a slight forward cant at the head.
        axis=shield@spin(8+.8*swing,0.,1.8)
        hand=axis@transpose(frame)
        goal=origin+mul(shield,[-.336,-.026,-.005])-mul(hand,seat(-1,k))
        a=p[:,35];v=goal-a
        # Ease into elbow extension, preserving a bend plane under load.
        length=.453-.018*np.logaddexp(0,(.453-norm(v))/.018)
        goal=a+unit(v)*length[:,None]
        arm(q,p,35,goal,h+[-.41,.13,.22],w)
        old=q[:,37].copy()
        rotate(q,37,N,blend(old,hand,w)@transpose(old))
    return h,q
def drive(s,slot):
    h,q=phases(s);k=PHASES.index(slot)
    a,b=[(0,73),(72,133),(132,len(h))][k]
    y=h[a:b].copy();y-=y[0]*[1,0,1]
    return y,q[a:b].copy()
