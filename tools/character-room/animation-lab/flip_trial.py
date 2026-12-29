"""Compare the predictions of the original and horizontally flipped views."""
import numpy as np


def agree(infer,net,im,region):
    # The heatmap response is not a probability. Require two views to agree.
    first,hands=infer(net,im,region,False)
    body,extra=infer(net,im,region,True)
    h,w=im.shape[:2]
    mismatch=np.linalg.norm((first[:,:2]-body[:,:2])*[w,h],axis=1)
    body[(mismatch>.08*region[2]*h)|(first[:,2]<.45),2]=0
    body[:,:2]=(first[:,:2]+body[:,:2])/2
    fingers=[]
    for wrist,hand in extra.items():
        if wrist not in hands or body[wrist,2]<.45:
            continue
        diff=np.linalg.norm((hand-hands[wrist])*[w,h],axis=1)
        if diff.max()<=region[2]*h*.028:
            fingers.append([wrist,hand.tolist()])
    return body.round(5).tolist(),fingers
