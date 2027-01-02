"""Prefer a finger line that extends the forearm without steering the blade."""
from base_x import *
def align(q,j,weights):
    hand=q[:,j].copy()
    rel=transpose(hand)@q[:,j-1]
    swing=np.rad2deg(np.arccos(np.clip(rel[:,0,0],-1,1)))
    original=swing.max()
    if original<=106:return False
    # Resolve the branch once for each contiguous backswing. Rotate about
    # the thumb axis. This preserves a locked blade's long axis.
    active=swing>74
    angles=np.zeros(len(q))
    for start,end in np.flatnonzero(np.diff(np.r_[False,active,False])).reshape(-1,2):
        if swing[start:end].max()<103:continue
        xy=rel[start:end,:2,0]
        az=np.unwrap(np.arctan2(xy[:,1],xy[:,0]))
        az-=2*np.pi*np.round(np.median(az)/(2*np.pi))
        factor=ease((swing[start:end]-74)/67)
        angles[start:end]=np.clip(az*factor,-1.98,1.98)
    sigma=5.5
    angles=gauss(angles,sigma,mode='nearest')*weights
    best=original
    keep=None
    for scale in [1.,.72,.42,1.23]:
        r=spin(0,0,np.rad2deg(angles*scale))
        test=hand@r
        diff=transpose(q[:,j-1])@test
        peak=np.rad2deg(np.arccos(diff[:,0,0].clip(-1,1))).max()
        rate=norm(R.from_matrix(diff[1:]@transpose(diff[:-1])).as_rotvec()).max()
        if peak<best and rate<.222:best=peak;keep=test
    if keep is None:return False
    q[:,j]=keep
    q[:,j+1:j+16]=(keep@transpose(hand))[:,None]@q[:,j+1:j+16]
    return True
