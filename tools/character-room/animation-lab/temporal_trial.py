"""Use two-sided, native-rate optical flow to check short gaps in joint consensus."""
from copy import deepcopy
import cv2
import numpy as np

SIZE=np.array([800,450],dtype=np.float32)
FLOW=dict(winSize=(21,21),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,24,.01))


def read_gray(movie,frames):
    video=cv2.VideoCapture(str(movie))
    images=[]
    indices=[]
    try:
        for t,_ in frames:
            while True:
                ok,bgr=video.read()
                if not ok:
                    raise ValueError((movie,t))
                img=cv2.resize(bgr,tuple(SIZE.astype(int)),interpolation=cv2.INTER_AREA)
                images.append(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY))
                at=video.get(cv2.CAP_PROP_POS_MSEC)
                if at>=t-2:
                    if abs(at-t)>3:
                        raise ValueError((movie,t,at))
                    indices.append(len(images)-1)
                    break
    finally:
        video.release()
    return images,indices


def trace(images,indices,frames,direction):
    # Carry only observed seeds forward. Never re-seed a tracker from its own prediction.
    sequence=range(len(frames)) if direction==1 else reversed(range(len(frames)))
    tracks=[{} for _ in frames]
    active={}
    previous=None
    for i in sequence:
        if active:
            entries=list(active)
            pts=np.stack(list(active.values())).astype(np.float32)
            keep=np.ones(len(entries),dtype=bool)
            for k in range(indices[previous],indices[i],direction):
                a,b=images[k],images[k+direction]
                nxt,ok,err=cv2.calcOpticalFlowPyrLK(a,b,pts,None,**FLOW)
                rev,valid,_=cv2.calcOpticalFlowPyrLK(b,a,nxt,None,**FLOW)
                keep &= (ok[:,0]>0)&(valid[:,0]>0)&(err[:,0]<22)
                keep &= (np.linalg.norm(pts-rev,axis=1)<1.8)
                keep &= ((nxt>=0)&(nxt<SIZE)).all(axis=1)
                pts=nxt
            active={j:p for j,p,good in zip(entries,pts,keep) if good}
        tracks[i]={j:p.copy() for j,p in active.items()}
        for j,(x,y,score) in enumerate(frames[i][1]):
            if score>=.45:
                active[j]=np.array([x,y])*SIZE
        previous=i
    return tracks


def temporal(movie,consensus,layers,valid):
    cv2.setNumThreads(1)
    frames=consensus['frames']
    images,indices=read_gray(movie,frames)
    fw,bw=[trace(images,indices,frames,d) for d in [1,-1]]
    out=deepcopy(consensus)
    out['repairs']={}
    for i,(ms,body) in enumerate(frames):
        for j in fw[i].keys()&bw[i].keys():
            if body[j][2]>=.45:
                continue
            # Bracket each gap with actual landmarks no more than 0.20 s away.
            if not all(any(frames[k][1][j][2]>=.45 and abs(ms-frames[k][0])<=201
                           for k in range(i+d,i+4*d,d) if 0<=k<len(frames)) for d in [-1,1]):
                continue
            a,b=fw[i][j],bw[i][j]
            if np.linalg.norm(a-b)>12:
                continue
            centre=(a+b)/2
            evidence=[]
            for layer in layers:
                candidates=layer['frames'][i][1]
                if len(candidates)>j and candidates[j][2]>=.45:
                    evidence.append(np.linalg.norm(centre-SIZE*candidates[j][:2]))
            # Both directions must agree with an independent per-frame detection.
            if not evidence or min(evidence)>16:
                continue
            out['frames'][i][1][j]=[*np.round(centre/SIZE,5).tolist(),1]
            out['repairs'].setdefault(str(i),[]).append(j)
    out['valid']=sum(valid(p) for _,p in out['frames'])
    return out
