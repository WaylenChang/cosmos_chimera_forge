"""Local monocular RGB comparison. Keep independent 3D results separate from A-F lifting."""
import hashlib
import json
import math
import sys
import time

import cv2
import mediapipe as mp
import numpy as np
import onnxruntime as ort
import requests
from wholebody_trial import BOXES, CACHE
from compare_methods import landmarks, MARKS, CATALOG, EXCLUDE

MODEL_URL='https://huggingface.co/Soykaf/RTMW3D-x/resolve/a4f0d54c52ee44ee4e1dda1936d714490c6234d2/onnx/rtmw3d-x_8xb64_cocktail14-384x288-b0a0eab7_20240626.onnx'
SHA='4a289c0e99d47eb595e99679d9d4a2d1def1b4241f9adcbafba44b9ff585ebcd'


def get_weights():
    model=CACHE/'rtmw3d-x.onnx'
    path=model if model.exists() else model.with_suffix('.partial')
    if path!=model:
        with requests.get(MODEL_URL,stream=True,timeout=90) as r,path.open('wb') as dest:
            r.raise_for_status()
            for block in r.iter_content(1024**2):
                dest.write(block)
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('Unexpected RTMW3D checkpoint')
    if path!=model:
        path.replace(model)
    return model

BODY=[0,*range(5,17)]
MP_BODY=[0,11,12,13,14,15,16,23,24,25,26,27,28]
H36=[7,8,10,12,7,9,11,1,1,0,0,1,3,5,2,4,6]
EDGES=[(1,3),(3,5),(2,4),(4,6),(7,9),(9,11),(8,10),(10,12)]
PARENTS=[0,0,1,2,0,4,5,0,7,8,9,8,11,12,8,14,15]


def networks():
    options=ort.SessionOptions()
    options.intra_op_num_threads=5
    options.add_session_config_entry('session.intra_op.allow_spinning','0')
    net=ort.InferenceSession(str(get_weights()),options,providers=['CPUExecutionProvider'])
    vision=mp.tasks.vision
    opts=vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(CACHE/'pose.task')),
        min_pose_detection_confidence=.28,min_pose_presence_confidence=.35,
        running_mode=vision.RunningMode.IMAGE)
    return net,vision.PoseLandmarker.create_from_options(opts)


def crop(im,box):
    x,y,size,angle=box
    h,w=im.shape[:2]
    mat=cv2.getRotationMatrix2D((x*w,y*h),angle,384/(1.25*size*h))
    mat[:,2]+=[144-x*w,192-y*h]
    rgb=cv2.cvtColor(cv2.warpAffine(im,mat,(288,384)),cv2.COLOR_BGR2RGB)
    return rgb,cv2.invertAffineTransform(mat)


def rtm(net,rgb):
    norm=(rgb.astype(np.float32)-np.float32([123.675,116.28,103.53]))/np.float32([58.395,57.12,57.375])
    x,y,z=net.run(None,{'input':np.ascontiguousarray(norm.transpose(2,0,1)[None])})
    loc=np.stack([v[0].argmax(-1) for v in (x,y,z)],1).astype(float)/2
    # The depth axis has 288 bins before the SimCC split. Use the official z range.
    loc[:,2]=(loc[:,2]/144-1)*2.1744869
    score=np.stack([v[0].max(-1) for v in (x,y,z)],1)
    return loc,score


def frames(key,data):
    cap=cv2.VideoCapture(str(CACHE/f'{key}.mp4'))
    track=np.array(BOXES[key])
    try:
        for i,(ms,_) in enumerate(data['frames']):
            while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:
                pass
            ok,im=cap.retrieve()
            if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
                raise ValueError((key,i))
            box=[np.interp(ms/1000,track[:,0],v) for v in track.T[1:]]
            rgb,inv=crop(im,box)
            yield i,ms,rgb,inv,np.array(im.shape[1::-1])
    finally:
        cap.release()

def infer(key,net,m):
    data=json.loads((CACHE/f'{key}.json').read_bytes())
    if data['sha256']!=hashlib.sha256((CACHE/f'{key}.mp4').read_bytes()).hexdigest():
        raise ValueError(key)
    pairs=[]
    media=[]
    transforms=[]
    times=[]
    for i,ms,rgb,inv,sz in frames(key,data):
        times.append(ms)
        transforms.append(inv)
        pairs.append([rtm(net,rgb),rtm(net,cv2.flip(rgb,1))])
        row=np.zeros((13,6))
        sample=m.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb))
        if sample.pose_world_landmarks:
            for j,index in enumerate(MP_BODY):
                xyz=sample.pose_world_landmarks[0][index]
                uv=sample.pose_landmarks[0][index]
                row[j]=[xyz.x,xyz.y,xyz.z,uv.x*288,uv.y*384,min(uv.visibility,uv.presence)]
        media.append(row)
        if i%25==0:
            print(key,i+1,len(data['frames']),flush=True)
    dest=CACHE/f'{key}.rgb3d.npz'
    tmp=dest.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,sha=data['sha256'],times=times,pairs=pairs,media=media,inv=transforms,size=sz)
    tmp.replace(dest)


def capture(keys):
    cv2.setNumThreads(1)
    net,m=networks()
    start=time.monotonic()
    try:
        for key in keys:
            infer(key,net,m)
            print('DONE',key,round(time.monotonic()-start,1),flush=True)
    finally:
        m.close()

def restore(uv,xyz,ok,inv,size):
    norm=uv@inv[:,:2].T+inv[:,2]
    xy=norm/size
    valid=ok&(xy>=0).all(-1)&(xy<=1).all(-1)
    world=xyz.copy()
    world[:,:2]=xyz[:,:2]@inv[:,:2].T/math.hypot(*inv[0,:2])
    return world,np.column_stack([xy,valid])


def candidates(raw,code):
    for i,mat in enumerate(raw['inv']):
        if code=='mp':
            data=raw['media'][i]
            xyz,uv=restore(data[:,3:5],data[:,:3],data[:,5]>=.45,mat,raw['size'])
            yield xyz,uv,{}
            continue
        (one,score),(two,other)=raw['pairs'][i]
        swap=[0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,*range(17,91),*range(112,133),*range(91,112)]
        two=two[swap]
        two[:,0]=287-two[:,0]
        conf=np.minimum(score,other[swap])
        delta=np.linalg.norm(one[:,:2]-two[:,:2],axis=1)
        depth=np.abs(one[:,2]-two[:,2])
        valid=(conf[:,:2].min(-1)>=.24)&(conf[:,2]>=.045)&(delta<27)&(depth<.36)
        mid=(one+two)/2
        # Assume weak perspective. Estimate horizontal/vertical scale using
        # the apparent crop-space torso, without claiming calibrated metres.
        torso=np.linalg.norm(mid[[5,6],:2].mean(0)-mid[[11,12],:2].mean(0))
        scale=.48/np.clip(torso,74,150)
        approx=mid.copy()
        approx[:,:2]*=scale
        xyz,uv=restore(mid[:,:2],approx,valid,mat,raw['size'])
        hands={}
        for wrist,first,hj in [(9,91,13),(10,112,16)]:
            sl=slice(first,first+21)
            hand=xyz[sl]-xyz[first]
            # Reject uncertain depth or an anatomically detached hand.
            if (valid[wrist] and uv[sl,2].all() and delta[sl].max()<12 and depth[sl].max()<.15
                and np.median(conf[sl,:2])>.33 and np.linalg.norm(xyz[first]-xyz[wrist])<.10
                and .04<np.linalg.norm(hand[9])<.145 and np.linalg.norm(hand,axis=1).max()<.25
                and np.linalg.norm(np.diff(hand[1:].reshape(5,4,3),axis=1),axis=2).max()<.085):
                hands[hj]=hand
        yield xyz[BODY],uv[BODY],hands


def pack(raw,code):
    xyz=[]; flags=[]; hands=[]; xy=[]
    for p,uv,fingers in candidates(raw,code):
        body=p[H36].copy()
        body[0]=(p[7]+p[8])/2
        body[8]=(p[1]+p[2])/2
        body[7]=(body[0]+body[8])/2
        body[10]+=.36*(body[9]-body[8])
        xyz.append(body-body[0])
        flags.append(uv[:,2].astype(bool))
        xy.append(uv)
        hands.append(fingers)
    xyz=np.asarray(xyz)
    flags=np.asarray(flags)
    vectors=xyz-xyz[:,PARENTS]
    length=np.linalg.norm(vectors,axis=-1)
    ok=(flags.sum(1)>=8)&flags[:,[1,2]].any(1)&flags[:,[7,8]].any(1)&(length[:,1:].min(1)>.002)
    out=[None]*len(xyz)
    if ok.any():
        typical=np.median(length[ok],axis=0)
        for a,b in [(1,4),(2,5),(3,6),(11,14),(12,15),(13,16)]:
            typical[a]=typical[b]=(typical[a]+typical[b])/2
        scale=typical[[2,3,7,8,9,10]].sum()
        for i in np.flatnonzero(ok):
            pose=np.zeros((17,3))
            for j,p in enumerate(PARENTS[1:],1):
                pose[j]=pose[p]+vectors[i,j]*typical[j]/length[i,j]/scale
            supported=flags[i,H36].copy()
            supported[0]=flags[i,[7,8]].all()
            supported[8]=flags[i,[1,2]].all()
            supported[7]=supported[0] and supported[8]
            mask=sum(1<<j for j,v in enumerate(supported) if v)
            out[i]=[1,mask,pose.round(5).flatten().tolist()]
            if hands[i]:
                out[i].append([[j,(h/scale).round(5).flatten().tolist()] for j,h in hands[i].items()])
    return out,xy


# Undo the pelvis lock with a weak-perspective scale and translation, using
# unmarked shoulders, hips, elbows and knees from each pipeline's own 2D input.
TO13=[9,11,14,12,15,13,16,4,1,5,2,6,3]


def measure(key,layer,xy,times,window,size):
    ratio=size[0]/size[1]
    repro=[]
    z=np.full((len(layer),13),np.nan)
    count=bridges=handframes=0
    for i,p in enumerate(layer):
        frame=np.zeros((13,3))
        repro.append((times[i],frame))
        if not p:
            continue
        count+=1
        bridges+=1-p[0]
        handframes+=int(len(p)>3)
        body=np.asarray(p[2]).reshape(17,3)[TO13]
        z[i]=body[:,2]
        uv=np.asarray(xy[i])[:13]
        if len(uv)!=13:
            continue
        trusted=[j for j in [1,2,3,4,7,8,9,10] if uv[j,2]>=.45]
        if len(trusted)<4:
            continue
        source=body[trusted,:2]
        target=uv[trusted,:2]*[ratio,1]
        a,b=source-source.mean(0),target-target.mean(0)
        scale=np.sum(a*b)/max(np.sum(a*a),1e-6)
        if scale>0:
            frame[:,:2]=((body[:,:2]-source.mean(0))*scale+target.mean(0))/[ratio,1]
            frame[:,2]=1
    a,b,c=z[:-2],z[1:-1],z[2:]
    jumps=(abs(a-c)<.08)&(abs(a-b)>.15)&(abs(b-c)>.15)
    visible=np.isfinite(a+b+c)
    interval=[p for ms,p in zip(times,layer) if window[0]*1000<=ms<window[1]*1000]
    return dict(coverage=[count,len(layer)],bridge=bridges,handframes=handframes,
                phase=[sum(map(bool,interval)),len(interval)],marks=landmarks(repro,MARKS.get(key,{})),
                jumps=[int(jumps.sum()),int(visible.sum())])


def evaluate(key):
    path=CACHE/f'{key}.json'
    data=json.loads(path.read_bytes())
    with np.load(CACHE/f'{key}.rgb3d.npz',allow_pickle=False) as file:
        raw=dict(file)
    times=raw['times'].tolist()
    if raw['sha'].item()!=data['sha256'] or times!=[t for t,_ in data['frames']]:
        raise ValueError(key)
    window=data['comparison']['window']
    layers={}
    stats={'mb':measure(key,data['pose3d']['layers']['B'],[p for _,p in data['trial']['frames']],times,window,raw['size'])}
    for code in ['rtm','mp']:
        layers[code],xy=pack(raw,code)
        stats[code]=measure(key,layers[code],xy,times,window,raw['size'])
    return dict(layers=layers,stats=stats,times=times,sha256=data['sha256'])

def publish():
    catalog=json.loads(CATALOG.read_bytes())
    results={}
    pending=[]
    for key in BOXES:
        path=CACHE/f'{key}.json'
        before=path.read_bytes()
        data=json.loads(before)
        direct=evaluate(key)
        data['directPose']=direct
        results[key]=direct['stats']
        tmp=path.with_suffix('.rgb3d.tmp')
        tmp.write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')
        pending.append((tmp,path,before))
        print(key,[(k,s['phase'],s['handframes']) for k,s in results[key].items()])
    if len(results)!=9 or not all(catalog[k][6]['trial'] for k in results):
        raise ValueError('Invalid trial set')
    summary={}
    for code in ['mb','rtm','mp']:
        rows=[v[code] for k,v in results.items() if k not in EXCLUDE]
        totals={k:np.sum([s[k] for s in rows],axis=0).tolist()
                for k in ('coverage','bridge','marks','jumps','handframes')}
        summary[code]=totals
        print(code,totals)
    if any(path.read_bytes()!=b for _,path,b in pending):
        raise ValueError('Concurrent edit')
    for tmp,path,_ in pending:
        tmp.replace(path)
    report=dict(clips=results,summary=summary,excluded=sorted(EXCLUDE))
    (CACHE/'direct3d-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__=='__main__':
    if '--publish-only' not in sys.argv:
        capture(BOXES)
    publish()
