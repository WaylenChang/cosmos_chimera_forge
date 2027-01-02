"""R5: seat the rear hand in sword space and wrap individual fingers around the grip."""
from sweep4 import *

SLOT5='sword_2h_r5'
DEST5=OUT/'B'/(SLOT5+'.glb')
R4='88845c29d4874d6bad76ebfafa655b402457070954827d3b939ed1f54f572446'
DEPTH=.033

def grip_offset(mat,s):
    return mul(mat,[s*.052,-DEPTH,0])

def wrapped_fingers(q,j,s,wrist,axis):
    # Follow tangents to the physical 12 mm grip with a 7.5 mm finger pad.
    q[:,j]=wrist
    for n in range(5):
        a=j+1+3*n
        v=mul(wrist,POS[a]-POS[j])-grip_offset(wrist,s)
        for k in range(a,a+3):
            flat=v-dot(v,axis)[:,None]*axis
            radial=unit(flat)
            tangent=np.cross(radial,axis)*(-s if n==0 else s)
            ratio=np.minimum(1.,.0195/norm(flat))
            d=tangent*ratio[:,None]-radial*np.sqrt(1-ratio**2)[:,None]
            slide=(.22 if n==0 else .04*(2-n))
            d=unit(d+slide*axis)
            q[:,k]=basis(d*s,np.cross(axis,d*s))
            if k<a+2:v+=mul(q[:,k],POS[k+1]-POS[k])

def bake5():
    assert sha(DEST4)==R4
    result=coordinated(left=212.,tilt=27.,rear_lock=True,offset=grip_offset,wrap=wrapped_fingers)
    bake_sweep(result,5,DEST5,'828C 轉身橫斬 · R5 左手旋轉與雙手握持',motionParent=R4,gripDepth=DEPTH)

if __name__=='__main__':bake5()
