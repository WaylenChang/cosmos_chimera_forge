"""Bind both fitted hand representations to the same articulated digits."""
import numpy as np

DIGITS = ('Index','Middle','Ring','Little','Thumb')
PARTS = ('Proximal','Intermediate','Distal')
# Millimetres from the wrist station. Centers estimated from both skin layers.
def stations(role):
    z0={'roen':0,'yeh_chengxi':24,'amemori_sumiha':0}[role]
    for i,length in enumerate((74,81,74,57)):
        z=27-18*i
        yield DIGITS[i], [(68,-6,z+z0),(68+.43*length,-7,z*1.07+z0),
                           (68+.73*length,-9,z*1.12+z0)]
    yield 'Thumb',[(27,-12,29+z0),(51,-17,43+z0),(72,-21,55+z0)]

def targets(role,side,sign,wrist,arm):
    for digit,points in stations(role):
        for part,(x,y,z) in zip(PARTS,points):
            yield side+digit+part,[sign*(wrist+x*.001),arm+y*.001,z*.001]

def bind(w,lookup,p,name,role,wrist,arm):
    surface=name=='Surface'
    thumb=name in ('Thumb','Thumb wrap','Thumb gusset','Thenar')
    if not (surface or thumb or name in ('Finger','Exposed fingertip','Nail','Knuckle','Half glove')):
        return
    x,y,z=p.T
    u=(abs(x)-wrist)*1000
    z0=24 if role=='yeh_chengxi' else 0
    local=z*1000-z0
    def ramp(v,lo,hi):
        t=np.clip((v-lo)/(hi-lo),0,1)
        return t*t*(3-2*t)
    if surface:
        # Only separate beyond the webbing. The thumb sweeps toward positive Z.
        digit=np.clip(np.rint((27-local/(1+.16*np.clip((u-81)/53,0,1)))/18),0,3).astype(int)
        thumb_axis=local+.50*(arm-y)*1000
        digit[thumb_axis>45]=4
    else:
        digit=np.full(len(p),4 if thumb else int(np.clip(round((27-local.mean())/18),0,3)))
    for side,sign in [('Left',1),('Right',-1)]:
        for i,(label,points) in enumerate(stations(role)):
            ix=np.flatnonzero((x*sign>0)&(digit==i)&(u>20)&(abs(y-arm)<.08))
            if not len(ix):continue
            d=u[ix]
            a,b,c=[q[0] for q in points]
            base=ramp(d,22,50) if i==4 else ramp(d,63,82)
            if i==4 and surface:
                base*=ramp(thumb_axis[ix],45,64)
            if name in ('Thenar','Thumb wrap','Thumb gusset'):
                base*=ramp(local[ix],18,43)
            mid=ramp(d,b-8,b+8)
            tip=ramp(d,c-8,c+8)
            if name=='Nail':base=mid=tip=np.ones_like(d)
            w[ix]*=(1-base[:,None])
            for part,value in zip(PARTS,(1-mid,mid-tip,tip)):
                w[ix,lookup[side+label+part]]=base*value
    if surface:
        # Adjacent digits share the web. Evaluate each chain at its own
        # phalanx stations so the weights are continuous across the web.
        for side,sign in [('Left',1),('Right',-1)]:
            ix=np.flatnonzero((x*sign>0)&(u>63)&(u<122)&(digit<4))
            d=u[ix]
            centers=local[ix]/(1+.16*np.clip((d-81)/53,0,1))
            t=np.clip((27-centers)/18,0,3)
            base=ramp(d,63,82)
            w[ix]=0
            w[ix,lookup[side+'Hand']]=1-base
            for i,(label,points) in enumerate(list(stations(role))[:4]):
                a,b,c=[q[0] for q in points]
                cross=1-ramp(d,101,122)
                share=cross*ramp(1-abs(t-i),0,1)+(1-cross)*(digit[ix]==i)
                mid=ramp(d,b-8,b+8)
                tip=ramp(d,c-8,c+8)
                for part,value in zip(PARTS,(1-mid,mid-tip,tip)):
                    w[ix,lookup[side+label+part]]=base*share*value
