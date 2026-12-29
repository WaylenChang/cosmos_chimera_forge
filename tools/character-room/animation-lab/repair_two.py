"""Actor-focused RTMW inference, with manual bow-axis observations on a 320x180 reference."""
import json,hashlib,sys
from pathlib import Path
import numpy as np,cv2
from wholebody_trial import load,infer,CACHE
from fill_details import write
OUT=CACHE/'focused-two'
OUT.mkdir(exist_ok=True)
BOW={10:(117,123,128,74),14:(119,94,76,46),18:(132,116,134,56),23:(118,106,145,57),
29:(108,145,51,127),36:(125,133,148,83),41:(124,126,156,79),45:(132,115,135,79),
50:(121,127,171,101),54:(128,131,180,116),57:(127,130,180,119),61:(125,130,176,110),
65:(128,124,165,85),69:(124,123,88,109),74:(126,112,172,92),79:(135,99,164,73),
83:(134,116,130,67),88:(130,120,125,79),93:(129,120,123,78),99:(114,114,84,68),
104:(127,109,124,60),108:(124,111,142,64),111:(126,112,155,81)}
def hands(net,im,pts):
    if not pts:return []
    h,w=im.shape[:2]
    results=[]
    for height in (80,116):
        mat=cv2.getRotationMatrix2D((w*.5,h*119/180),0,384/(height*h/180*1.25))
        mat[:,2]+=[144-w*.5,192-h*119/180]
        patch=cv2.warpAffine(im,mat,(288,384))
        xy,s=net(patch,[[28.8,38.4,259.2,345.6]])
        coords=cv2.transform(xy,cv2.invertAffineTransform(mat))[0]/[w,h]
        found={}
        for j in (91,112):
            a=coords[j:j+21]
            hand=a*[320,180]
            if min(s[0,j:j+21])<1.4 or not 1.1<np.linalg.norm(hand[9]-hand[0])<5:continue
            if np.ptp(hand,axis=0).max()>10:continue
            wrist=min((5,6),key=lambda k:np.linalg.norm((a[0]-pts[k][:2])*[320,180]))
            if np.linalg.norm((a[0]-pts[wrist][:2])*[320,180])<8:found[wrist]=a
        results.append(found)
    return [[k,((a+results[1][k])/2).round(6).tolist()] for k,a in results[0].items()
            if k in results[1] and np.median(np.linalg.norm((a-results[1][k])*[320,180],axis=1))<1.7]
def run(net,k):
    path=CACHE/(k+'.json')
    d=json.loads(path.read_bytes())
    if not (OUT/path.name).exists():(OUT/path.name).write_bytes(path.read_bytes())
    movie=CACHE/(k+'.mp4')
    assert hashlib.sha256(movie.read_bytes()).hexdigest()==d['sha256']
    cap=cv2.VideoCapture(str(movie))
    frames=[];details={}
    for i,(ms,pts) in enumerate(d['frames']):
        while cap.grab() and cap.get(0)<ms-2:pass
        ok,im=cap.retrieve()
        assert ok and abs(cap.get(0)-ms)<5
        if k=='e34':
            if 5<=i<=29 or 115<=i<=131:
                f=hands(net,im,pts)
                if f:details[str(i)]={'fingers':f}
        else:
            x,y,height=[np.interp(i,[0,5,10,14,23,29,41,54,69,79,93,103,112],v) for v in
              [[133,134,126,119,118,106,121,121,122,127,126,118,119],
               [138,124,133,128,133,146,136,137,130,117,131,124,127],
               [80,77,89,95,89,78,90,90,90,106,93,92,98]]]
            b,_=infer(net,im,[x/320,y/180,height/180,0],False)
            frames.append([ms,b.tolist()])
        if i%20==0:print(k,i,flush=True)
    cap.release()
    if k=='m68_8':
        for i,axis in BOW.items():
            details[str(i)]={'blades':[(np.array(axis).reshape(2,2)/[320,180]).round(6).tolist()]}
        write(OUT/'body.json',dict(frames=frames))
    write(OUT/(k+'-details.json'),details)
    print(k,len(details),flush=True)
if __name__=='__main__':
    net=load()
    for k in ('e34','m68_8'):run(net,k)
