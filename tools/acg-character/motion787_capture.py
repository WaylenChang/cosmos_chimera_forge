"""Sample public visual references in memory. Persist only sparse diagnostic landmarks."""
import json, subprocess, hashlib
from pathlib import Path
import mediapipe as mp
import numpy as np
import cv2
from motion429_pose import MODEL, MODEL_HASH, ALL_NAMES
ROOT=Path(__file__).resolve().parents[2]/'Art/_incoming/motion787'
ROOT.mkdir(exist_ok=True)
refs={
 'sword':('414328','6d6a248453aa7b65b737b7149e9c565b',440,452,(110,206,330,448),[2,8,13,18,24,30,35,40,45,50,54]),
 'slam':('461260','21b225f4cccd045e411fca0b3de74246',640,360,(179,113,413,359),[38,42,46,50,54,57,60,62,64,67,71,75]),
 'dual':('461259','d615e473f57226034fa4f931a785033a',1132,636,(380,300,742,630),[1,4,6,9,12,15,17,20,23,26,30,34,38,42,46,50,56,61,65]),
 'sweep':('414417','0f40ee31179c7ce0ed216f15cf31a41f',460,444,(98,196,340,442),[1,22,26,30,33,35,38,40,43,46,49,53,58]),
 'guard':('461256','c4491167260395039bea37f9dba08b9a',640,360,(165,85,451,355),[5,13,18,21,26,30,34,38,44,50])}
assert hashlib.sha256(MODEL.read_bytes()).hexdigest()==MODEL_HASH
options=mp.tasks.vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),min_pose_detection_confidence=.14,min_pose_presence_confidence=.2)
with mp.tasks.vision.PoseLandmarker.create_from_options(options) as model:
 for k,(page,key,w,h,(x,y,r,b),samples) in refs.items():
    url='https://img.gamewith.jp/common_movies/'+key+'.mp4'
    a=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-discard:a','all','-i',url,'-map','0:v:0','-an','-vf',f'fps=30,scale={w}:{h}','-frames:v',str(max(samples)+1),'-pix_fmt','rgb24','-f','rawvideo','pipe:1'],timeout=45)
    frames=np.frombuffer(a,np.uint8).reshape(-1,h,w,3)
    data=dict(url=url,page='https://gamewith.jp/'+('mhwilds/' if page.startswith('46') else 'monsterhunternow/article/show/')+page,clock=30,size=[w,h],model=MODEL_HASH,observations={})
    for i in samples:
        if i>=len(frames):continue
        cut=cv2.resize(frames[i,y:b,x:r],(2*(r-x),2*(b-y)))
        result=model.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cut))
        joints={}
        if result.pose_landmarks:
            for name,p in zip(ALL_NAMES,result.pose_landmarks[0]):
                if name=='nose' or any(s in name for s in ('shoulder','elbow','wrist','hip','knee','ankle','foot_index')):
                    joints[name]=[round(x+p.x*(r-x),2),round(y+p.y*(b-y),2),round(p.visibility,3)]
        data['observations'][i]=dict(rgb=hashlib.sha256(frames[i]).hexdigest(),raw=joints)
    (ROOT/(k+'.json')).write_text(json.dumps(data,indent=1))
    print(k,[i for i,o in data['observations'].items() if o['raw']],flush=True)
