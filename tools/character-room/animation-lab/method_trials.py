"""Compare ViTPose++ and DWPose on the curated camera-space test set."""
from pathlib import Path
import hashlib
import json
import sys
import time
import zipfile
import numpy as np
import cv2
import onnxruntime as ort
import requests
from rtmlib import ViTPose, RTMPose
from wholebody_trial import BOXES, CACHE, agree

MODELS={
    'C':('ViTPose++-L',ViTPose,192,256,.32,.47,
         'https://huggingface.co/JunkyByte/easy_ViTPose/resolve/main/onnx/wholebody/vitpose-l-wholebody.onnx',
         '89bdf6692d9224dbd5004dcef23a9ba2d54c5776212b359d5a5b5068ac14fd08'),
    'D':('DWPose-L',RTMPose,288,384,.30,.45,
         'https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-l_simcc-ucoco_dw-ucoco_270e-384x288-2438fd99_20230728.zip',
         '8cfecfc2226d8e14b510c2fd28442226c518b4d60690535753187877411d4005')
}
# COCO WholeBody indices. The display schema has 15 joints and optional hands.
BODY=[0,*range(5,17),17,20]
SWAP=[0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,20,21,22,17,18,19,*range(23,91),*range(112,133),*range(91,112)]


def verified_path(code):
    *_,url,sha=MODELS[code]
    final=CACHE/f'method{code}.onnx'
    path=final
    if not final.exists():
        path=final.with_suffix('.partial')
        with requests.get(url,stream=True,timeout=150) as r, path.open('wb') as f:
            r.raise_for_status()
            for block in r.iter_content(1024**2):
                f.write(block)
        if url.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                raw=z.read(next(n for n in z.namelist() if n.endswith('.onnx')))
            path.write_bytes(raw)
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError(f'Unexpected {code} model')
    if final!=path:
        path.replace(final)
    return final


class Network:
    def __init__(self,code):
        self.name,cls,self.w,self.h,self.floor,self.hand_floor,*_=MODELS[code]
        self.code=code
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=5
        opts.add_session_config_entry('session.intra_op.allow_spinning','0')
        self.session=ort.InferenceSession(str(verified_path(code)),opts,providers=['CPUExecutionProvider'])
        self.input=self.session.get_inputs()[0].name
        self.model_input_size=(self.w,self.h)
        self.decoder=cls.postprocess
        self.mean=np.array([123.675,116.28,103.53],np.float32)
        self.std=np.array([58.395,57.12,57.375],np.float32)

    def estimate(self,bgr):
        size=np.array(self.model_input_size)
        rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
        inp=np.ascontiguousarray(((rgb-self.mean)/self.std).transpose(2,0,1)[None])
        out=self.session.run(None,{self.input:inp})
        xy,s=self.decoder(self,out,size/2,size)
        assert xy.shape==(1,133,2) and s.shape==(1,133)
        return xy[0],s[0]


def estimate(net,im,box,mirror):
    x,y,size,angle=box
    h,w=im.shape[:2]
    mat=cv2.getRotationMatrix2D((x*w,y*h),angle,net.h/(size*h*1.25))
    mat[:,2]+=[net.w/2-x*w,net.h/2-y*h]
    crop=cv2.convertScaleAbs(cv2.warpAffine(im,mat,(net.w,net.h)),alpha=1.3)
    xy,s=net.estimate(cv2.flip(crop,1) if mirror else crop)
    if mirror:
        xy[:,0]=net.w-1-xy[:,0]
        xy,s=xy[SWAP],s[SWAP]
    pos=cv2.transform(xy[None],cv2.invertAffineTransform(mat))[0]/[w,h]
    inside=np.logical_and(pos>=0,pos<=1).all(axis=1)
    raw=np.column_stack((pos,inside&(s>=net.floor)))
    body=raw[BODY]
    fingers={}
    for wrist,start in [(5,91),(6,112)]:
        hand=pos[start:start+21]
        if not body[wrist,2] or not inside[start:start+21].all():
            continue
        conf=s[start:start+21]
        if np.median(conf)<net.hand_floor or min(conf)<net.floor:
            continue
        px=hand*[w,h]
        palm=np.linalg.norm(px[0]-px[9])
        delta=np.linalg.norm(px[0]-body[wrist,:2]*[w,h])
        if palm>=8 and delta<.9*palm and np.ptp(px,axis=0).max()<size*h*.24:
            fingers[wrist]=hand.round(5)
    return body,fingers


def run(net,key):
    base=json.loads((CACHE/f'{key}.json').read_bytes())
    movie=CACHE/f'{key}.mp4'
    assert base['sha256']==hashlib.sha256(movie.read_bytes()).hexdigest()
    cap=cv2.VideoCapture(str(movie))
    box=np.array(BOXES[key])
    frames=[]
    details={}
    started=time.monotonic()
    try:
        for i,(ms,_) in enumerate(base['frames']):
            while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:
                pass
            ok,im=cap.retrieve()
            if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
                raise ValueError((key,i))
            region=[np.interp(ms/1000,box[:,0],c) for c in box.T[1:]]
            body,hands=agree(estimate,net,im,region)
            frames.append([ms,body])
            if hands:
                details[str(i)]={'fingers':hands}
            if i%25==0:
                print(net.code,key,i+1,len(base['frames']),round(time.monotonic()-started,1),flush=True)
    finally:
        cap.release()
    valid=sum(sum(p[2]>=.45 for p in body)>=8 for _,body in frames)
    result=dict(sha256=base['sha256'],model=net.name,frames=frames,details=details,valid=valid)
    dest=CACHE/f'{key}.{net.code}.json'
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(dest)
    print('DONE',net.code,key,len(frames),valid,len(details),round(time.monotonic()-started,1),flush=True)


if __name__=='__main__':
    for code in sys.argv[1:] or ['D','C']:
        net=Network(code)
        for key in BOXES:
            run(net,key)
        del net
