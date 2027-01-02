from base_y import *
def shaft(q,j):
    l=transpose(q[:,j-1])@q[:,j]
    return np.r_[0.,np.cumsum(R.from_matrix(l[1:]@transpose(l[:-1])).as_rotvec()[:,0])]

def distribute(q,j,slot,report=False):
    local=unpack_q(q)
    u,e,w=[shaft(q,k) for k in (j-2,j-1,j)]
    theta=local[:,j-1,0,0]
    frames=np.arange(len(q))
    originals=q[:,j-2:j].copy()
    # Search equivalent terminal rolls. Optimize the axial excursion of both
    # elbow and wrist, with a cost for extra angular rate at the shoulder.
    best=1.e6;choice=None;stats=None
    for turns in [0,-1,1]: 
        lower=gauss(w,5,mode='nearest')
        lower-=lower[0]
        lower+=(np.pi*2*turns-lower[-1])*smoothstep(frames/frames[-1])
        residual=e+np.r_[0,np.cumsum(np.diff(lower)*theta[:-1])]
        for up in [0,-1,1]:
            for share in [.78,.48,.18]:
                upper=gauss(share*residual-(1-share)*u,6,mode='nearest')
                upper-=upper[0]
                upper+=(np.pi*2*up-upper[-1])*smoothstep(frames/frames[-1])
                q[:,j-2]=originals[:,0]@spin(np.degrees(upper),0,0)
                q[:,j-1]=originals[:,1]@spin(np.degrees(lower),0,0)
                steps=[angle(transpose(q[:,k-1])@q[:,k]).max() for k in (j-2,j-1,j)]
                swings=[np.degrees(np.ptp(shaft(q,k))) for k in (j-2,j-1,j)]
                score=swings[0]*.21+sum(swings[1:])+max(swings[1:])*.5+np.sum(np.square(steps))*.4+8*max(max(steps)-11,0)**2
                # A whole equivalent turn can avoid a wrist winding in the
                # landing. Charge both large excursions and peak angular rates.
                score+=4*max(0,swings[-1]-160)
                if score<best:
                    best=score;choice=q[:,j-2:j].copy();stats=turns,up,share,np.round(steps,1),np.round(swings)
    q[:,j-2:j]=choice
    if report:print(slot,j,*stats)
if __name__=='__main__':
    for slot in ('atk_flurry','atk_flurry_start','atk_flurry_loop','atk_flurry_finish'):
        t,p,q,it,c=get('B','dual_sqY',slot)
        for j in (14,37):distribute(q,j,slot,True)
