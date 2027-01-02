"""Measure grip stations, free intervals and elbow motion on the F exports."""
from poles_f import setup,template,read_stage,points,HANDS,np,unit,project,mul,aim,dot

def gestures(stem):
    w,_=setup(stem)
    template(w)
    result={}
    for k in w.templates:
        z,e=read_stage(w,'F',w.slot(k))
        p=points(z)
        row={}
        for j,s in HANDS:
            arm=unit(p[:,j]-p[:,j-2])
            bend=project(p[:,j-1]-p[:,j-2],arm)
            prior=mul(aim(arm[:-1],arm[1:]),bend[:-1])
            turn=np.arctan2(dot(arm[1:],np.cross(prior,bend[1:])),dot(prior,bend[1:]))
            # Measure net swivel relative to the moving arm. This excludes
            # the world rotation of a jump, roll or spinning attack.
            phi=np.r_[0.,np.cumsum(turn)]
            delta=np.rad2deg(phi[20:]-phi[:-20])
            key='left' if s==1 else 'right'
            row[key+'Elbow20KeysDeg']=round(float(np.max(abs(delta))),2)
            row[key+'ElbowAt']=int(np.argmax(abs(delta))+10)
        op=np.array(e.get('guideOpen',[]))
        free=np.flatnonzero(op>.05)
        if len(free):
            assert free[0]>0 and free[-1]<len(op)-1
            assert e['method'] in ('seal','release')
        if w.family in ('spear','banner') and k in ('atk_front','atk_dash'):
            from poles_f import grips
            tail=grips(z,w)[:,0,1]-w.ends[0]
            expected=.072 if w.family=='spear' else .080
            assert abs(tail-expected).max()<.00001
            assert len(free)>0
        row['openingKeys']=[int(free[0]),int(free[-1])] if len(free) else None
        result[k]=row
    return result

