"""Estimate motion windows and wrist-associated finger joints in the local review cache."""
import json
import sys
from pathlib import Path

from equipment import apply
import cv2
import mediapipe as mp
import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2] / '.local/pose-lab'
SOURCES = json.loads((HERE/'sources.json').read_bytes())
cv2.setNumThreads(1)


def windows(times, energy, duration):
    # A short smoothing kernel avoids single-frame flashes. Split at local minima.
    t = np.array(times)
    x = np.convolve(energy, [1,2,3,4,3,2,1], 'same') / 16
    peaks = []
    for i in np.argsort(-x):
        if x[i] < max(np.quantile(x,.52), x.max()*.33) or len(peaks) == 4:
            break
        if any(abs(t[i]-t[j]) < .82 or x[min(i,j):max(i,j)+1].min() > .76*x[i] for j in peaks):
            continue
        peaks.append(i)
    peaks.sort()
    cuts = [0] + [i + np.argmin(x[i:j+1]) for i,j in zip(peaks,peaks[1:])] + [len(t)-1]
    result = []
    for i,a,b in zip(peaks,cuts,cuts[1:]):
        lo = hi = int(i)
        while lo>a and (x[lo]>.33*x[i] or t[i]-t[lo]<.32):
            lo-=1
        while hi<b and (x[hi]>.33*x[i] or t[hi]-t[i]<.35):
            hi+=1
        start,end = max(0,t[lo]-.18),min(duration,t[hi]+.24)
        result.append([round(start,3),round(end,3),round(float(t[i]),3),round(float(x[i]),2)])
    return result


def fingers(model, image, points):
    h,w = image.shape[:2]
    found = []
    for j in (5,6):
        if len(points)<=j or min(points[j][2],points[j-2][2])<.58:
            continue
        wrist,elbow = [np.array(points[k][:2])*[w,h] for k in (j,j-2)]
        length = np.linalg.norm(wrist-elbow)
        if length<35 or length>h*.32:
            continue
        center = wrist+.22*(wrist-elbow)
        size = int(length*1.8)
        x,y = np.maximum(0,np.round(center-size/2).astype(int))
        crop = image[y:y+size,x:x+size]
        if min(crop.shape[:2]) < size*.85:
            continue
        result = model.process(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB))
        if not result.multi_hand_landmarks:
            continue
        hand = result.multi_hand_landmarks[0]
        pts = np.array([[v.x*crop.shape[1]+x,v.y*crop.shape[0]+y] for v in hand.landmark])
        if np.linalg.norm(pts[0]-wrist)>length*.40 or not .12*length < np.linalg.norm(pts[9]-pts[0]) < .85*length:
            continue
        if not np.all((pts>=0)&(pts<[w,h])):
            continue
        found.append([j,np.round(pts/[w,h],5).tolist()])
    return found


def run(key, model):
    path = CACHE/(key+'.json')
    data = json.loads(path.read_bytes())
    cap = cv2.VideoCapture(str(CACHE/(key+'.mp4')))
    times, energy, hands = [], [], {}
    prev = previous = None
    for i,(ms,points) in enumerate(data['frames']):
        while cap.grab():
            if cap.get(cv2.CAP_PROP_POS_MSEC) >= ms-2:
                break
        ok,im = cap.retrieve()
        if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
            raise ValueError((key,i,ms,cap.get(cv2.CAP_PROP_POS_MSEC)))
        thumb = cv2.cvtColor(cv2.resize(im,(112,64)),cv2.COLOR_BGR2GRAY)
        movement = 0
        if prev is not None:
            delta = cv2.absdiff(thumb,prev)
            center = delta[10:60,28:85].mean()
            movement = max(0,center-.6*delta.mean())
            dist = [np.hypot(x-a,y-b) for (x,y,s),(a,b,v) in zip(points,previous) if min(s,v)>=.45]
            if len(dist)>=5:
                movement += 220*min(.08,np.quantile(dist,.7))
        energy.append(movement)
        times.append(ms/1000)
        prev,previous = thumb,points
        f = fingers(model,im,points)
        if f:
            hands[str(i)] = f
    cap.release()
    data['motionWindows'] = windows(times,energy,data['duration'])
    data['hands'] = hands
    apply(key,data)
    tmp = path.with_suffix('.analysis.tmp')
    tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    tmp.replace(path)
    print(key,len(data['motionWindows']),len(hands),flush=True)


if __name__=='__main__':
    with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=1,
                                  min_detection_confidence=.55) as model:
        for key in sys.argv[1:] or SOURCES:
            run(key,model)
