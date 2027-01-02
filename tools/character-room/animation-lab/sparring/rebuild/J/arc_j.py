"""Transported elbow and relative wrist arcs, preserving the two sockets."""
from common_j import *
from clearance_j import high

def relax(w,y,scale,mode):
    # Keep the palm centre on the same material point. Distribute axial
    # rotation through the radius, elbow plane and fingers independently.
    p=points(y);h,q,o,m=y
    for j,s in HANDS:
        fore=q[:,j-1];hand=q[:,j];shaft=m[:,:,1]
        ref=transpose(fore)@hand
        want=orientation(ref,scale)
        chord=unit(p[:,j]-p[:,j-2])
        axis=project(p[:,j-1]-p[:,j-2],chord)
        a=winding(chord,axis)
        angle=fit(a,scale)-a
        v=R.from_matrix((fore@want)@transpose(hand)).as_rotvec()
        roll=dot(v,shaft)
        if mode=='hand':
            roll=dot(R.from_matrix(orientation(hand,scale)@transpose(hand)).as_rotvec(),shaft)
        if mode!='elbow' and not w.sword:
            turn=R.from_rotvec(shaft*(.55*np.tanh(roll/.55))[:,None]).as_matrix()
            old=hand.copy()
            q[:,j:j+16]=turn[:,None]@q[:,j:j+16]
            target=p[:,j]+off(old,s,w.radius)-off(hand,s,w.radius)
            if norm(target-p[:,j-2]).max()>.46299:return False
            restore_bend(q,p,j,s,target,0,None,p)
        bend(y,j,angle)
        # The hand cannot rotate freely off the handle. Give the forearm
        # only the component of the correction parallel to its own axis.
        v=R.from_matrix(hand@transpose(want)@transpose(fore)).as_rotvec()
        axis=fore[:,:,0]
        fore[:]=R.from_rotvec(axis*(.55*np.tanh(dot(v,axis)/.55))[:,None]).as_matrix()@fore
    return True

def windows(locks):
    i=np.flatnonzero(locks)
    return [slice(a-1,b+2) for a,b in zip(i,i[1:]) if b-a>7]
def take(w,x,locked,sigma,mode):
    y=copy7(x)
    for region in windows(locked):
        piece=part(y,region)
        if mode=='coupled':smooth_arms(w,piece,sigma)
        elif not relax(w,piece,sigma,mode):return None
    for a,b in zip(y,x):a[locked]=b[locked]
    return y
def pins(w):
    locks={k:np.zeros(e['frames'],bool) for k,e in w.entries.items()}
    for k,e in w.entries.items():
        locks[k][:2]=locks[k][-2:]=True
        if e.get('combo'):
            a,b=e['depart'],e['resume']
            locks[e['attack']][a:a+2]=True;locks[e['target']][b-1:b+1]=True
        if e.get('entry'):
            parent,off,n=e['entry']
            locks[k][:n*4+1]=True
            if not w.sword:locks[w.byid[parent]][off*4:off*4+n*4+1]=True
    whole=w.roles[WH]
    for r,start,end in w.entries[whole]['phases']:
        locks[w.roles[r]]|=locks[whole][start:end+1]
    return locks
def metrics(w,x,e):
    r,_=measure(w,x,e)
    return np.array([r['step'],r['elbow'],high(x),r['armJerkMm'],r['halfGripMm'],r['tipStep'],r['crossings']])
if __name__=='__main__':
    for stem,keys in [('axe_2h',['link_dash__roll_backward','chr_atk_axe_2h_front']),('axe_hammer_2h',['link_whirlwind_finish__sweep_r','chr_atk_axe_hammer_2h_roll_backward'])]:
        w=config(stem);locked=pins(w)
        for k in keys:
            x,e=read(w,k,True)
            print(stem,k,metrics(w,x,e).round(2),flush=True)
            for mode in ['elbow','hand','joint','coupled']:
                for sigma in (3.,6.,9.):
                    z=take(w,x,locked[k],sigma,mode)
                    if z is None:continue
                    m=metrics(w,z,e)
                    print(mode,sigma,m.round(2),flush=True)
