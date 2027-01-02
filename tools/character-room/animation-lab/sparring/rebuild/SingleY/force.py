"""Author a short axial draw and off-hand counterweight while keeping the strike."""
from base_y import *
from motion import peak
from scipy.ndimage import gaussian_filter1d
def shoot(q,h,it,c):
    # Each blade works on its own beat. Keep the hit itself locked.
    p=fk(q,h)
    marked=c['event']['accents']
    for k,a in marked.items():
        j=14 if side(k)==1 else 37
        v=it[k];axis=matrix(v[:,3:7])[:,:,1];tip=v[:,:3]+length(k)*axis
        x=np.arange(len(h))-a
        old=norm(np.diff(tip,axis=0))
        arm=p[:,j]-p[:,j-2]
        clearance=norm(arm)
        initial=norm(np.ptp(tip,axis=0))
        best=(0,None)
        # Do not buy a longer draw with a shorter follow-through or a moving
        # hit marker. Reject infeasible extensions instead of clamping the arm.
        for draw in [.046,.033,.021,.012,0]:
            for pull,stop,fade in [(p,t,d) for p in [.052,.037,.022,.012,.005,0] for t,d in [(27,18),(17,16),(17,10),(22,13),(32,20),(37,21),(16,8),(16,6),(35,10)]]:
                if draw+pull<=best[0]:continue
                drive=draw*peak(x,-34,-14,-1)
                back=pull*smoothstep((x-5)/11)*(1-smoothstep((x-stop)/fade))
                protected=np.r_[tip.argmin(0),tip.argmax(0),old.argmax(),old.argmax()+1]
                hold=smoothstep(np.abs(x[:,None]-x[protected]).min(1)/7)

                if np.any((norm(arm-drive[:,None]*axis[a])>.457)&(drive>0)):
                    room=.457-norm(arm)
                    drive*=gauss(smoothstep(room/max(draw,.001)),3)
                if np.any((norm(arm-drive[:,None]*axis[a])>.457)&(drive>0)):
                    drive*=smoothstep((x+17)/6)
                off=-(drive+back)[:,None]*axis[a]
                if np.any((norm(arm+off)>.457)&(norm(off)>0)):continue
                new=norm(np.diff(tip+off,axis=0))
                if new.max()<old.max()-1.e-7 or new.sum()<old.sum()-1.e-7:continue
                if norm(np.ptp(tip+off,axis=0))<initial-1.e-6:
                    drive*=hold
                    off=-(drive+back)[:,None]*axis[a]
                    new=norm(np.diff(tip+off,axis=0))
                    if norm(np.ptp(tip+off,axis=0))<initial-1.e-6 or new.max()<old.max()-1.e-7 or new.sum()<old.sum()-1.e-7:continue
                velocity=np.diff(tip,axis=0)@axis[a]
                test=np.diff(tip+off,axis=0)@axis[a]
                if min(test[a-12:a+4])<=0 or min(test[a+6:a+17])>min(velocity[a+6:a+17])+1.e-7:continue
                if new[a-12:a+4].max()<old[a-12:a+4].max()-1.e-7:continue
                score=drive[a-14]+back[a+16]
                if score<=best[0]:continue
                tmp=q[:,j-2:j+1].copy()
                swivel(q,p,j-2,p[:,j]+off)
                q[norm(off)==0,j-2:j]=tmp[norm(off)==0,:2]
                v0=p[:,j-1]
                v1=p[:,j-2]+mul(q[:,j-2],LOCAL[j-1,:3,3])
                q[:,j-2:j+1]=tmp
                if norm(np.diff(v1,n=3,axis=0)).max()>max(.011,norm(np.diff(v0,n=3,axis=0)).max()+.0008):continue
                best=score,(off,drive[a-14],back[a+16])
        if not best[1]:continue
        off,draw,pull=best[1]
        original=q[:,j-2:j].copy()
        swivel(q,p,j-2,p[:,j]+off)
        q[norm(off)==0,j-2:j]=original[norm(off)==0]
        v[:,:3]+=off
        c.setdefault('power',{})[k]=[draw,pull]
def support_shift(q,h,move):
    # Keep both ankles and shoe orientations fixed. Scale only the added
    # pelvis offset when a supporting knee is already fully extended.
    p=fk(q,h);weight=np.ones(len(q))
    for j in (7,30):
        a=p[:,j+2]-p[:,j]
        radius=norm(LOCAL[j+1,:3,3])+norm(LOCAL[j+2,:3,3])
        avail=(radius-.00015)**2-dot(a,a)
        b=dot(a,move);d=dot(move,move)
        root=(b+np.sqrt(np.maximum(0,b*b+d*np.maximum(0,avail))))/np.maximum(1.e-14,d)
        weight=np.minimum(weight,np.where(avail<0,0,root))
    from scipy.ndimage import minimum_filter1d
    weight=np.minimum(weight,gauss(minimum_filter1d(weight,5),2))
    move=move*weight[:,None]
    h+=move
    updated=fk(q,h)
    for j in (7,30):
        orig=q[:,j:j+2].copy()
        swivel(q,updated,j,p[:,j+2])
        q[norm(move)<1.e-9,j:j+2]=orig[norm(move)<1.e-9]
    return move
def load_body(q,h,it,c):
    # Work backward from the upper chest. The hips load before a strike,
    # then settle under the returning tool. Moving support is solved once.
    p=fk(q,h)
    x=np.arange(len(q));e=c['event']
    beats=e['accents'] or {e['key']:e['tick']}
    twist=np.zeros(len(q));pitch=twist.copy();tilt=twist.copy()
    for k,a in beats.items():
        u=x-a
        gain=1.25 if 'axe' in k else 1. if dagger(k) else 1.13
        sign=side(k)
        force=peak(u,-44,-22,-7)-.86*peak(u,-15,-3,14)+.46*peak(u,8,22,41)
        twist+=gain*sign*6*force
        pitch+=gain*4.6*force
        tilt+=sign*gain*2.5*force
    gate=smoothstep(np.minimum(x,x[-1]-x)/13)
    for j,fac in [(2,1.),(3,.51)]:
        q[:,j]=spin(gate*fac*pitch,gate*fac*twist,gate*fac*tilt)@q[:,j]
    move=p[:,4]-fk(q,h)[:,4]
    applied=support_shift(q,h,move)
    # If a fully extended leg vetoed a shift, dial back the extra torso
    # curve with the same support fraction. Restore upper-body placement.
    residual=applied-move
    return residual

def reform(s,slot):
    t,p,q,it,c=get('B',name(s,'X'),slot)
    h=p[:,1].copy();e=c['event']
    if s=='dual' and (slot.startswith('atk_flurry') or slot in ('atk_spin','atk_cross')):
        from wheel import fix
        fix(q,h,it,c,slot,True)
    elif e:
        if c['grip'] and s in STEMS[:2]:shoot(q,h,it,c)
        original=q.copy();old=h.copy()
        delta=load_body(q,h,it,c)
        # A continuous smaller load is preferable to breaking contact.
        if norm(delta).max()>1.e-6:
            ratio=1-norm(delta)/np.maximum(1.e-9,norm(h-old-delta))
            ratio=gauss(ratio,3)
            rot=q[:,1:4].copy()
            q[:]=original;h[:]=old
            for _ in range(5):
                q[:,1:4]=blend(original[:,1:4],rot,ratio)
                move=p[:,4]-fk(q,old)[:,4]
                h[:]=old
                applied=support_shift(q,h,move)
                if norm(move-applied).max()<1.e-6:break
                ratio*=np.minimum(1,norm(applied)/np.maximum(1.e-10,norm(move)))
                q[:]=original
            else:q[:]=original;h[:]=old
    if e:
        k=e['key'];v=it[k];tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
        e.update(base=v[:,:3].tolist(),trajectory=tip.tolist(),reach=float(tip[e['tick'],2]))
    c['hips']=h.tolist()
    c['note']=c['id']+' · X → Y'
    return t,h,q,it,c

