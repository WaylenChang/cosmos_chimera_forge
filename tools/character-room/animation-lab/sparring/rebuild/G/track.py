"""Reconstruct independent RGB tracks in the review folder only."""
import sys,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
import direct_pose as rgb
import cv2,numpy as np
out=rgb.CACHE.parent/'rebuild40/poles/G'
def run():
    cv2.setNumThreads(1)
    net,media=rgb.networks()
    for k in ['takeGuard','takeSweep','takeJump','nio40','nio17']:
        src=rgb.CACHE/(k+'.mp4')
        cap=cv2.VideoCapture(str(src))
        times=[];pairs=[];inv=[];fr=[]
        while cap.grab():
            ms=cap.get(cv2.CAP_PROP_POS_MSEC)
            if times and ms-times[-1]<31:continue
            img=cap.retrieve()[1]
            h,w=img.shape[:2];size=np.array([w,h])
            data,M=rgb.crop(img,(.5,.53,.87,0))
            times.append(ms);inv.append(M)
            pairs.append([rgb.rtm(net,data),rgb.rtm(net,cv2.flip(data,1))])
            fr.append(cv2.resize(img,(384,216)))
            if len(fr)%15==1:print(k,len(fr),flush=True)
        cap.release()
        raw=dict(times=np.array(times),size=size,pairs=np.array(pairs),inv=np.array(inv))
        track,projection=rgb.pack(raw,'rtm')
        xyz=np.full((len(fr),17,3),np.nan);mask=np.zeros(len(fr),int)
        images=[]
        for i,rec in enumerate(track):
            if rec:xyz[i]=np.array(rec[2]).reshape(17,3);mask[i]=rec[1]
            im=cv2.convertScaleAbs(fr[i],alpha=1.46,beta=4)
            u=projection[i];xy=np.rint(u[:,:2]*[384,216]).astype(int)
            for a,b in rgb.EDGES+[(1,2),(7,8)]:
                cv2.line(im,xy[a],xy[b],((244,186,30) if a%2 else (60,225,170)) if min(u[a,2],u[b,2]) else (60,65,225),2)
            im=im[:,87:297].copy()
            cv2.putText(im,str(i),(6,17),0,.53,(250,250,250),1,cv2.LINE_AA)
            images.append(im)
        while len(images)%9:images.append(images[0]*0)
        cv2.imwrite(str(out/(k+'-track.jpg')),np.vstack([np.hstack(images[i:i+9]) for i in range(0,len(images),9)]))
        np.savez_compressed(out/(k+'-study.npz'),times=raw['times']/1000,uv=projection,xyz=xyz,mask=mask,sha=hashlib.sha256(src.read_bytes()).hexdigest())
        print('Packed',k,len(track),sum(mask>0),flush=True)
    media.close()
if __name__=='__main__':run()

