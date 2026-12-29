"""Non-commercial CoTracker3 trial on short visible weapon spans, with reviewed seeds."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
CACHE=ROOT/'.local/pose-lab'
REV='82e02e8029753ad4ef13cf06be7f4fc5facdda4d'
SHA='2670d4562ed69326dda775a26e54883925cd11b6fc9b24cb7aa9f8078bce7834'
# Source samples [start,stop), seed, equipment kind and index. No generalisation past a turn.
SPANS={
    'e28':[(4,21,10,'blades',0),(9,24,15,'shield',0),(24,45,30,'shield',0),
           (51,68,57,'blades',0),(56,71,62,'shield',0)],
    'nio42':[(7,13,10,'blades',0),(19,27,22,'blades',0),(19,25,22,'blades',1)],
    'nio38':[(0,12,4,'blades',0),(49,56,52,'blades',0),(70,85,76,'blades',0)],
}
# Grip and farthest visible blade point, based on a 400 x 225 inspection view.
PROMPTS={4:[[240,116],[299,97]],52:[[151,85],[247,148]],76:[[219,115],[299,82]]}


def prepare(key,data):
    import cv2
    cap=cv2.VideoCapture(str(CACHE/(key+'.mp4')))
    samples=[]
    for ms,_ in data['frames']:
        while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:
            pass
        ok,im=cap.retrieve()
        if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
            raise ValueError((key,ms))
        h,w=im.shape[:2]
        patch=im[h//8:7*h//8,w//4:3*w//4]
        samples.append(cv2.resize(patch,(512,384))[:,:,::-1])
    cap.release()
    np.save(CACHE/(key+'.ct.npy'),np.stack(samples))


def predictor():
    import torch
    repo=CACHE/'ct3src'
    if subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()!=REV:
        raise ValueError('Unexpected CoTracker revision')
    sys.path.insert(0,str(repo))
    from cotracker.predictor import CoTrackerPredictor
    path=CACHE/'scaled_offline.pth'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError('Wrong CoTracker weights')
    torch.set_num_threads(4)
    net=CoTrackerPredictor(checkpoint=None,offline=True,window_len=60)
    net.model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
    return net.eval()


def axis(key,data,i,kind,index):
    if key=='nio38':
        return np.array(PROMPTS[i])/[400,225] if i in PROMPTS else None
    rows=data['details'].get(str(i),{}).get(kind)
    if not rows:
        return None
    return np.array(rows if kind=='shield' else rows[index])


def track(key,data,net):
    import torch
    video=np.load(CACHE/(key+'.ct.npy'),allow_pickle=False)
    assert len(video)==len(data['frames'])
    origin=np.array([.25,.125])
    scale=np.array([1024,512])
    details={}
    residuals=[]
    for start,end,seed,kind,index in SPANS[key]:
        src=axis(key,data,seed,kind,index)
        xy=(src-origin)*scale
        query=torch.tensor([[seed-start,x,y] for x,y in xy],dtype=torch.float32)[None]
        images=torch.from_numpy(video[start:end]).permute(0,3,1,2).float()[None]
        with torch.inference_mode():
            coords,vis=net(images,queries=query,backward_tracking=True)
        for offset,pts in enumerate(coords[0].numpy()/scale+origin):
            i=start+offset
            if not vis[0,offset].all() or not np.isfinite(pts).all() or (pts<0).any() or (pts>1).any():
                continue
            truth=axis(key,data,i,kind,index)
            if truth is not None and i!=seed:
                err=np.linalg.norm((pts-truth)*[400,225],axis=1)
                residuals.append([i,kind,index,*np.round(err,2).tolist()])
                if max(err)>9:
                    continue
            out=details.setdefault(str(i),{})
            line=pts.round(5).tolist()
            if kind=='shield':
                out[kind]=line
            else:
                out.setdefault(kind,[]).append(line)
        print(key,seed,kind,len(details),flush=True)
    result=dict(model='CoTracker3 offline',sha256=data['sha256'],details=details,residuals=residuals)
    (CACHE/(key+'.ct.json')).write_text(json.dumps(result,separators=(',',':')),encoding='utf8')


if __name__=='__main__':
    net=None if '--prepare' in sys.argv else predictor()
    for key in SPANS:
        data=json.loads((CACHE/(key+'.json')).read_bytes())
        if net is None:
            prepare(key,data)
        else:
            track(key,data,net)
