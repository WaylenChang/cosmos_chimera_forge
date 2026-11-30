from pathlib import Path
import numpy as np,json
qa=Path(__file__).resolve().parent/'qa'
def source_mesh():
    coords=[];groups={};g=''
    for line in (qa/'hm-base.obj').read_text().splitlines():
        if line.startswith('v '):coords.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('g '):g=line.split()[1]
        elif line.startswith('f '):groups.setdefault(g,[]).append(tuple(int(t.split('/')[0])-1 for t in line.split()[1:]))
    coords=np.array(coords)
    for target,w in [('african-male-young',1/3),('asian-male-young',1/3),('caucasian-male-young',1/3),('universal-male-young-maxmuscle-averageweight',.65)]:
        delta=np.loadtxt(qa/(target+'.target'));coords[delta[:,0].astype(int)]+=delta[:,1:]*w
    p=coords[:,[0,2,1]].copy()*.1;p[:,1]*=-1
    feet=min(p[i,2] for face in groups['body'] for i in face);p[:,2]-=feet
    joints={k[6:]:p[np.unique(fs)].mean(0) for k,fs in groups.items() if k.startswith('joint-')}
    return p,groups['body'],joints
if __name__=='__main__':
    p,fs,j=source_mesh()
    for n in ['pelvis','spine-4','neck','head','jaw','l-shoulder','l-elbow','l-hand','l-upper-leg','l-knee','l-ankle','l-finger-1-1','l-finger-2-1','l-finger-5-1']:print(n,np.round(j[n],3))
