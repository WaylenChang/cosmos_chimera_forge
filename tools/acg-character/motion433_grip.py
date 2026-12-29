"""Fresh static closed grips on the actual release-room sword and shield."""
import base64
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull
import motion429_hands as h
import motion430_fist as hand
from motion430_axe import tool_hits
from human_deformation import read

TOOLS = {
    "Left": ("Shield", "ded91c254c7e43d44e5c378e7fe9eda652ce4c0dee85d01882d0d94074ff5ff3"),
    "Right": ("Sword", "989349ef5c0f89847218e6008b89c310348b8b652d38d449af2f3cefa1408267"),
}
OUT=h.BASE/"motion433"
SOURCE=h.BASE/"astraArt18/fitting/motion430/amemori_sumiha.glb"
SOURCE_DIGEST="46240da1c522ff654fadd664e91d53148736f3331dd3d9acbbf21a441e049f29"


def geometry(side):
    name,digest=TOOLS[side]
    raw,doc,arr=read(h.BASE/f"release-room/routes/media/{name}.glb")
    h.check(sha256(raw).hexdigest()==digest,"Prop changed")
    primitive=doc["meshes"][0]["primitives"][0]
    pos,normal,color=[arr(primitive["attributes"][key])[:,:3].astype(float) for key in ("POSITION","NORMAL","COLOR_0")]
    idx=arr(primitive["indices"]).astype(int).reshape(-1,3)
    if side=="Right":
        # The tapered sword hilt spans y=-.19 to 0. Center the palm inside that span.
        pos[:,1]+=.101
        handle=pos[:96]
        h.check(np.max(abs(handle[:,0]))<.020,"Sword hilt order changed")
    else:
        # The existing shield mesh has no handle. Add a rear grip and two short struts.
        pos[:,2]+=.105
        def bar(origin,basis,length,radius,paint):
            nonlocal pos,normal,color,idx
            start=len(pos)
            sides=16
            a=np.arange(sides)*2*np.pi/sides
            radial=np.column_stack([np.cos(a),np.zeros(sides),np.sin(a)])@basis.T
            offset=np.array(origin)
            p=radial*radius+offset
            points=np.vstack([p,p+length*basis[:,1]])
            tri=[]
            for i in range(sides):
                j=(i+1)%sides
                tri.extend([[i,i+sides,j],[j,i+sides,j+sides]])
            pos=np.vstack([pos,points])
            normal=np.vstack([normal,radial,radial])
            color=np.vstack([color,np.tile(paint,(2*sides,1))])
            idx=np.vstack([idx,np.array(tri)+start])
            return points
        handle=bar([0,-.076,0],np.eye(3),.152,.0174,[.29,.15,.075])
        for y in [-.076,.076]:
            bar([0,y,0],R.from_euler('x',90,degrees=True).as_matrix(),.10,.014,[.32,.38,.43])
    return pos,normal,color,idx,handle


def grip(side,inv):
    s=1 if side=="Left" else -1
    # Palm is in front of the wrist, with the thumb toward the blade / shield top.
    frame=np.array([[0,s,0],[0,0,1],[s,0,0]],float)
    center=np.array([s*(.0384 if s==1 else .03885),0,-.066])
    angles={"Index":(34.4 if s==1 else 35.25,51.0,47.5),"Middle":(36.8,54.0,50.0),"Ring":(34.8 if s==1 else 36.2,51.0,47.0),"Little":(26.5 if s==1 else 27.8,51,46)}
    thumb=((-6,25,8),(18,22,-9),(14,2,-7))
    fingers=hand.hand_pose(side,inv,angles,thumb)
    bind=np.linalg.inv(inv[side+"Hand"])
    palm=np.eye(4)
    palm[:3,:3]=frame@bind[:3,:3]
    palm[:3,3]=center
    return frame,center,fingers,np.linalg.inv(palm)


def payload(doc,arr):
    _,inv,_=h.rig(doc,arr)
    out={}
    for side in TOOLS:
        pos,n,c,idx,_=geometry(side)
        mount=grip(side,inv)[-1]
        def enc(a,k="<f4"):
            return base64.b64encode(a.astype(k).tobytes()).decode("ascii")
        out[side]=dict(name=TOOLS[side][0],mount=mount.T.ravel().tolist(),position=enc(pos),
                       normal=enc(n),color=enc(c),index=enc(idx,"<u2"))
    return out


def screen(doc,arr,side):
    order,inv,_=h.rig(doc,arr)
    frame,center,fingers,_=grip(side,inv)
    faces,labels,groups,pts=hand.surface(doc,arr,side)
    world=h.pose(doc["nodes"],order,{(k,"rotation"):v[None,:] for k,v in fingers.items()},1)
    skin=hand.deform(groups,{k:m[0]@inv[k] for k,m in world.items()},len(pts))
    origin=np.linalg.inv(inv[side+"Hand"])[:3,3]
    v=(skin-origin*1000)@frame.T+center*1000
    pos,_,_,idx,handle=geometry(side)
    hits=tool_hits(v,faces,labels,pos,idx)
    planes=ConvexHull(handle*1000).equations
    tri=v[faces]
    samples=np.stack([*tri.transpose(1,0,2),tri.mean(1),*((tri+np.roll(tri,1,1))*.5).transpose(1,0,2)])
    dist=(samples@planes[:,:3].T+planes[:,3]).max(2).min(0)
    near={k:round(float(dist[np.array(labels)==k].min()),3) for k in ["Hand"]+[d+"Distal" for d in h.DIGITS]}
    return dict(crossings=dict(hits),min_plane_offset_mm=near)


if __name__=="__main__":
    raw,doc,arr=read(SOURCE)
    h.check(sha256(raw).hexdigest()==SOURCE_DIGEST,"Unexpected 430 model")
    for side in TOOLS:
        print(side,screen(doc,arr,side))
