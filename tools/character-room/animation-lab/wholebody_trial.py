"""Noncommercial screen-space pose trial. Preserve the released body tracks."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile

import cv2
import numpy as np
import onnxruntime as ort
import requests
from rtmlib import RTMPose, Wholebody
ort.set_default_logger_severity(3)
from focus import CROPS
from flip_trial import agree
from capture import CACHE

SHA='bd033156e5104c4f5d2edfe0453e02661e30a2f3da453ec93c8764d561b83054'
# Actor centres and crop heights in the four-action trial, including extra aerial examples.
BOXES={
    'nio42':[(0,.5,.60,.82,0),*CROPS['nio42'],(3.4,.50,.6,.81,0)],
    'nio38':[(0,.49,.56,.85,0),(1.7,.49,.62,.80,0),(3.4,.46,.57,.83,0),(5.7,.46,.58,.84,0)],
    'e28':[(0,.51,.64,.49,0),(5.4,.51,.64,.49,0)],
    'nio17':[(0,.49,.57,.86,0),(3,.47,.59,.84,0),(6,.50,.59,.83,0)],
    'nio5':[(0,.49,.59,.80,0),*CROPS['nio5']],
    'nio11':[(0,.49,.59,.77,0),*CROPS['nio11'],(4.2,.45,.58,.82,-360)],
    'nio2':[(0,.49,.61,.77,0),*CROPS['nio2'],(3.4,.49,.6,.8,0)],
    'm59_6':CROPS['m59_6'],'m59_11':CROPS['m59_11']
}


def load():
    path=CACHE/'rtmw384.onnx'
    if not path.exists():
        r=requests.get(Wholebody.MODE['performance']['pose'],timeout=90)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as f:
            raw=f.read('end2end.onnx')
        if hashlib.sha256(raw).hexdigest()!=SHA:
            raise ValueError('unexpected model')
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError('wrong model')
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=4
    net=RTMPose(str(path),(288,384))
    net.session=ort.InferenceSession(str(path),opts,providers=['CPUExecutionProvider'])
    return net


def infer(net,im,box,mirror):
    x,y,height,angle=box
    h,w=im.shape[:2]
    matrix=cv2.getRotationMatrix2D((x*w,y*h),angle,384/(height*h*1.25))
    matrix[:,2]+=[144-x*w,192-y*h]
    patch=cv2.warpAffine(im,matrix,(288,384))
    patch=cv2.convertScaleAbs(patch,alpha=1.3)
    xy,vals=net(cv2.flip(patch,1) if mirror else patch,[[28.8,38.4,259.2,345.6]])
    assert xy.shape==(1,133,2)
    if mirror:
        xy[:,:,0]=287-xy[:,:,0]
        # Face landmarks are not used by the player.
        order=[0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,20,21,22,17,18,19,*range(23,91),*range(112,133),*range(91,112)]
        vals=vals[:,order]
        xy=xy[:,order]
    xy=cv2.transform(xy,cv2.invertAffineTransform(matrix))[0]
    points=xy/[w,h]
    scores=(vals[0]>=(1.6 if mirror else .30)).astype(float)
    scores[((points<0)|(points>1)).any(axis=1)]=0
    raw=np.round(np.column_stack((points,scores)),5)
    body=raw[[0,*range(5,17),17,20]]
    fingers={}
    for wrist,start in [(5,91),(6,112)]:
        hand=raw[start:start+21]
        if body[wrist][2]<.55 or min(hand[:,2])<.45:
            continue
        if mirror and np.median(vals[0,start:start+21])<2.6:
            continue
        px=hand[:,:2]*[w,h]
        palm=np.linalg.norm(px[0]-px[9])
        delta=np.linalg.norm((hand[0,:2]-body[wrist][:2])*[w,h])
        if palm>=8 and delta<.9*palm and np.ptp(px,axis=0).max()<height*h*.24:
            fingers[wrist]=hand[:,:2].copy()
    return body,fingers


def evaluate(net,key):
    path=CACHE/(key+'.json')
    data=json.loads(path.read_bytes())
    movie=CACHE/(key+'.mp4')
    assert hashlib.sha256(movie.read_bytes()).hexdigest()==data['sha256']
    cap=cv2.VideoCapture(str(movie))
    box=np.array(BOXES[key])
    frames=[]
    details={}
    for i,(ms,_) in enumerate(data['frames']):
        while cap.grab() and cap.get(cv2.CAP_PROP_POS_MSEC)<ms-2:
            pass
        ok,im=cap.retrieve()
        if not ok or abs(cap.get(cv2.CAP_PROP_POS_MSEC)-ms)>3:
            raise ValueError((key,i))
        region=[np.interp(ms/1000,box[:,0],c) for c in box.T[1:]]
        body,hands=agree(infer,net,im,region)
        frames.append([ms,body])
        if hands:
            details[str(i)]={'fingers':hands}
    cap.release()
    valid=sum(sum(p[2]>=.45 for p in body)>=8 for _,body in frames)
    run=dict(sha256=data['sha256'],model='RTMW-l* 384',frames=frames,details=details,valid=valid)
    dest=CACHE/(key+'.checked.json')
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(run,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(dest)
    print(key,len(frames),data['valid'],valid,'hand samples',len(details),flush=True)


if __name__=='__main__':
    net=load()
    for key in sys.argv[1:] or BOXES:
        evaluate(net,key)
