"""Inspect a single shield response in the existing 19383 test session."""
import json
import numpy as np
from motion433_stage import STAGE, OUT, META, NAME, MODEL, guard, require
from motion429_preview import capture
from human_deformation import read


def detail(js):
    def edit(k,v):
        nonlocal js
        require(js.count(k)==1,k)
        js=js.replace(k,v)

    edit("0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1","0,2,4,6,7,10,16,n-1")
    edit("sheet.height=h*4","sheet.height=h*6")
    edit("[null,null,'Left','Right']", "[null,null,'Left','Right','Left','Right']")
    edit("const focus=at('Hips').lerp(at('Head'),.12);", """const focus=at('Hips').lerp(at('Head'),.08);
      focus.x-=.22;focus.z+=.19;""")
    edit("const center=side?at(side+'MiddleProximal'):focus;", """const center=side?new THREE.Vector3().setFromMatrixPosition(v.gear433[side].matrixWorld):focus;""")
    edit("side?.156:1.22","side?.131:1.205")
    edit("eye.position.set(...[[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]][row]).add(center);",
         """if(!side)eye.position.set(...[[0,0,3],[-3,.16,.22]][row]).add(center);
        else{
         const sign=side==='Left'?1:-1;
         const q=v.gear433[side].getWorldQuaternion(new THREE.Quaternion());
         const dir=row<4?[-sign*2,.53,-.46]:[sign*2,1.2,-1.52];
         eye.position.set(...dir).applyQuaternion(q).add(center);
         eye.up.set(0,1,0).applyQuaternion(q);
        }""")
    edit("(side||['Front','Side'][row])","(side?side+(row<4?' inner':' rear'):['Front','Side'][row])")
    edit("frames.push({clock,", """const {Left,Right}=v.gear433;
      if(!Left.visible||!Right.visible||Left.name!=='Shield'||Right.name!=='Sword')throw Error('Wrong props');
      const inverse=v.clone.matrixWorld.clone().invert();
      const model=o=>inverse.clone().multiply(o.matrixWorld).toArray();
      frames.push({Left:model(Left),Right:model(Right),l:model(v.bones.get('LeftHand')),r:model(v.bones.get('RightHand')),clock,""")
    return js


def check():
    _,doc,arr=read(STAGE/MODEL)
    kit=guard.payload(doc,arr)
    d=json.loads((OUT/'views'/(NAME+'.json')).read_bytes())
    frames=d["frames"]
    require(len(frames)==d['n']==21 and d["cols"]==[0,2,4,6,7,10,16,20],"Playback span")
    def mat(k):
        return np.array([r[k] for r in frames]).reshape(-1,4,4).transpose(0,2,1)
    kinematics=json.loads((OUT/'kinematics.json').read_bytes())
    metrics={'keys':22,'rendered':len(frames),'cols':d['cols'],'duration':d['duration'],'folder':d['folder']}
    for side,hand in [('Left','l'),('Right','r')]:
        mount=np.reshape(kit[side]['mount'],(4,4)).T
        tool=mat(side)
        error=np.linalg.inv(mat(hand)@mount)@tool
        distance=float(np.linalg.norm(error[:,:3,3],axis=1).max()*1000)
        angle=float(np.rad2deg(np.arccos(((error[:,:3,:3].trace(axis1=1,axis2=2)-1)*.5).clip(-1,1))).max())
        expected=np.asarray(kinematics['props'][side])[:len(frames)]
        metrics[side]=dict(mount_mm=distance,mount_deg=angle,pose_matrix_max=float(abs(expected-tool).max()))
    print(metrics)
    (OUT/'mounted.json').write_text(json.dumps(metrics,indent=2,allow_nan=False),encoding='utf8')
    for side in kit:
        require(metrics[side]['mount_mm']<.1 and metrics[side]['mount_deg']<.1,'Grip drift')


if __name__=="__main__":
    capture(NAME,root=OUT,stage=STAGE,manifest=META,transform=detail)
    check()
