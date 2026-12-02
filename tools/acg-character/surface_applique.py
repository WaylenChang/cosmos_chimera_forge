"""Create a closed, four-lobed appliqué from a sampled reference outline."""
import numpy as np

def applique(profile, center, front_depth, *, scale_m_per_unit, center_offset_xy=(0., 0.), thickness_scale=1.):
    """Sample a star-shaped outline in XY and project its backing onto Z=front_depth(x,y)."""
    profile = np.asarray(profile, dtype=float)
    if (profile.ndim != 1 or len(profile) < 3 or not np.isfinite(profile).all() or np.min(profile) <= 0
            or not np.isfinite([scale_m_per_unit, thickness_scale]).all() or min(scale_m_per_unit, thickness_scale) <= 0):
        raise ValueError("Expected positive finite radii, planar scale and thickness scale")
    angle=np.arange(len(profile))*2*np.pi/len(profile)
    outline=np.stack((np.cos(angle),np.sin(angle)),axis=1)*np.asarray(profile)[:,None]*scale_m_per_unit
    center=np.asarray(center)[:2]+np.asarray(center_offset_xy)
    points=[];faces=[]
    def add(xy,height):
        x,y=xy;points.append([x,y,front_depth(x,y)+height*thickness_scale])
        return len(points)-1
    front=add(center,.0029)
    rings=[]
    for scale,height in [(.22,.00290),(.48,.00279),(.72,.00255),(.91,.00198),(.98,.00137),(1,.00072),(.986,.00018),(.93,-.00015),(.6,-.00018),(.28,-.00018)]:
        rings.append([add(center+v*scale,height) for v in outline])
    back=add(center,-.00018)
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        faces.extend([(front,rings[0][i],rings[0][j]),(back,rings[-1][j],rings[-1][i])])
        for inner,outer in zip(rings,rings[1:]):
            faces.extend([(inner[i],outer[i],outer[j]),(inner[i],outer[j],inner[j])])
    vertices=np.asarray(points);tri=np.asarray(faces)
    _,counts=np.unique(np.sort(tri[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0,return_counts=True)
    assert np.all(counts==2) and len(vertices)-len(counts)+len(tri)==2
    return vertices,tri
