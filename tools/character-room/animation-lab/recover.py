"""Recover weak frames with top-down pose estimates, retaining source coordinates."""
import hashlib
import io
import json
import sys
import zipfile
import cv2
import numpy as np
import onnxruntime as ort
from rtmlib import RTMPose, YOLOX
import requests
from capture import CACHE, SOURCES, capture

def model(name, archive, sha, cls, size, **params):
    file = CACHE/(name+'.onnx')
    if not file.exists():
        url = 'https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/'+archive+'.zip'
        data = requests.get(url,timeout=60)
        data.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(data.content)) as z:
            file.write_bytes(z.read(next(k for k in z.namelist() if k.endswith('.onnx'))))
    if hashlib.sha256(file.read_bytes()).hexdigest()!=sha:
        raise ValueError(name)
    net = cls(str(file),size,**params)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    net.session = ort.InferenceSession(str(file),opts,providers=['CPUExecutionProvider'])
    return net

det = model('det','yolox_tiny_8xb8-300e_humanart-6f3252f9',
    'ceb11c07298f95c50d7c5abeb906d03340c85f23aa79e3e66966e7fb6c307250',YOLOX,(416,416),score_thr=.2)
pose = model('small','rtmpose-s_simcc-body7_pt-body7_420e-256x192-acd4a1ef_20230504',
    '9aeb635b83f86aea45cf45d85798f7eba1a162de8e0d721c44e54fe5eebaf47d',RTMPose,(192,256))

def count(points):
    return sum(p[2]>=.45 for p in points)

def improve(key):
    out = CACHE/(key+'.json')
    if not out.exists():
        capture(key)
    data = json.loads(out.read_bytes())
    if 'recovered' in data:
        return
    frames = data['frames']
    cap = cv2.VideoCapture(str(CACHE/(key+'.mp4')))
    step = max(1,round(cap.get(cv2.CAP_PROP_FPS)/15))
    recovered = []
    box = None
    last = -10
    for i,(at,points) in enumerate(frames):
        for _ in range(step if i else 1):
            if not cap.grab():
                raise ValueError('frame missing')
        if count(points)>=8:
            continue
        ok,im = cap.retrieve()
        if not ok:
            raise ValueError(at)
        h,w = im.shape[:2]
        if i-last>=5 or at in data['jumps']:
            last=i
            boxes = [b for b in det(im) if b[3]-b[1]>.14*h and .18*w<(b[0]+b[2])/2<.82*w]
            box = min(boxes,key=lambda b:abs((b[0]+b[2])/2-w*.48)-.55*(b[3]-b[1]),default=None)
        if box is None:
            if not key.startswith('e'):
                continue
            box = [.36*w,.39*h,.64*w,.98*h]
        xy,s = pose(im,[box])
        # The second estimator uses SimCC response strength, not landmark visibility.
        # Exclude feet: COCO17 stops at ankles.
        new = [[round(float(x/w),4),round(float(y/h),4),round(min(1,float(v)*1.5),2)]
               for j,((x,y),v) in enumerate(zip(xy[0],s[0])) if j==0 or j>=5]
        if count(new)>=max(6,count(points)+1):
            frames[i][1]=new
            recovered.append(i)
    cap.release()
    data.update(valid=sum(count(p)>=8 for t,p in frames), recovered=recovered)
    tmp=out.with_suffix('.new.json')
    tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    tmp.replace(out)
    print(key, data['valid'],len(frames),len(recovered),flush=True)

if __name__=='__main__':
    for key in sys.argv[1:] or SOURCES:
        improve(key)
