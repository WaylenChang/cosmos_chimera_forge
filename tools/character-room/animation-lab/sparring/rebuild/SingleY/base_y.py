"""Frozen X input and communication with the existing rig and player."""
import sys
from pathlib import Path
YDIR=Path(__file__).resolve().parent
sys.path.insert(0,str(YDIR.parent/'SingleX'))
from base_x import *
from stroke import smoothstep
Y=OUT/'SingleY'
def bend(q,j):
    return np.degrees(np.arccos(dot(q[:,j,:,0],q[:,j-1,:,0]).clip(-1,1)))
def angle(q):
    return np.degrees(norm(R.from_matrix(q[1:]@transpose(q[:-1])).as_rotvec()))
if __name__=='__main__':
    s='dual';capture(s)
    for slot in ('atk_flurry','atk_flurry_start','atk_flurry_loop','atk_flurry_finish','atk_spin','atk_jump_backward'):
        t,p,q,it,c=get('B',name(s,'X'),slot)
        print(slot,len(t),c['event']['tick'])
        for j in (14,37):
            u=unit(p[:,j]-p[:,j-2])
            x=q[:,j,:,0]*(1 if j==14 else -1)
            f=unit(p[:,j]-p[:,j-1])
            best=np.degrees(abs(np.arccos(dot(u,x).clip(-1,1))-np.arccos(dot(u,f).clip(-1,1))))
            w=bend(q,j);ix=w.argmax()
            print(j,'bend',np.round([w[0],w[ix],w[-1]],1),'tick',ix,'arm',round(norm(p[ix,j]-p[ix,j-2]),3),'best',round(best.max(),1),'wrist step',round(angle(transpose(q[:,j-1])@q[:,j]).max(),2))

