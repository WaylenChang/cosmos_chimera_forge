"""One model per isolated CUDA environment. Inputs are reviewed, silent local study clips."""
import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import cv2
import numpy as np
import torch


REVISIONS = {'gvhmr':'07baa88d928103957f43689edb19abf5a8fba2f5',
             'sam3d':'b5c765a0d89d789985e186d396315e7590887b94'}
PARENT = [0,0,1,2,0,4,5,0,7,8,9,8,11,12,8,14,15]


def encode(poses, hands=None, world=False):
    """Use H36M order, right/down/away and one body-height scale per clip."""
    valid = [p for p in poses if p is not None]
    if not valid:
        return [None]*len(poses)
    stack = np.stack(valid)
    lengths = np.linalg.norm(stack-stack[:,PARENT],axis=-1)
    height = np.median(lengths[:,[2,3,7,8,9,10]].sum(1))
    if not np.isfinite(height) or height<=1e-5:
        raise ValueError('Invalid body scale')
    out=[]
    for i,p in enumerate(poses):
        if p is None:
            out.append(None)
            continue
        body=(p-(stack[0,0] if world else p[0]))/height
        row=[1,131071,body.round(6).flatten().tolist()]
        if hands and hands[i]:
            row.append([[j,(h/height).round(6).flatten().tolist()] for j,h in hands[i]])
        out.append(row)
    return out


def actor(ms,meta,w,h):
    path=np.asarray(meta['boxes'])
    cx,cy,size,angle=[np.interp(ms/1000,path[:,0],values) for values in path.T[1:]]
    return np.array([cx*w,cy*h]),size*h,angle


def read_frames(movie,meta):
    video=cv2.VideoCapture(str(movie))
    try:
        i=0
        for ms in meta['times']:
            while True:
                ok,bgr=video.read()
                if not ok:
                    raise ValueError('Missing source frame')
                at=video.get(cv2.CAP_PROP_POS_MSEC)
                if at>=ms-2:
                    if abs(ms-at)>3:
                        raise ValueError((ms,at))
                    yield i,ms,bgr
                    i+=1
                    break
    finally:
        video.release()


def sam_sample(output,rotation):
    pts=np.asarray(output['pred_keypoints_3d'],dtype=float)[:70].copy()
    uv=np.asarray(output['pred_keypoints_2d'],dtype=float)[:70]
    if pts.shape!=(70,3) or not np.isfinite(pts).all():
        return None,[]
    body_indices=[0,5,6,7,8,62,41,9,10,11,12,13,14]
    inside=((uv>=0)&(uv<512)).all(-1)
    if inside[body_indices].sum()<8 or not inside[[5,6]].any() or not inside[[9,10]].any():
        return None,[]
    pts[:,:2]=pts[:,:2]@rotation
    body=pts[[9,10,12,14,9,11,13,5,5,0,0,5,7,62,6,8,41]].copy()
    body[0]=(pts[9]+pts[10])/2
    body[8]=(pts[5]+pts[6])/2
    body[7]=(body[0]+body[8])/2
    body[10]+=.36*(body[9]-body[8])
    hands=[]
    for start,wrist,j in [(42,62,13),(21,41,16)]:
        ids=[wrist]+np.arange(start,start+20).reshape(5,4)[:,::-1].flatten().tolist()
        hand=pts[ids]-pts[wrist]
        if (inside[ids].all() and .025<np.linalg.norm(hand[9])<.16
                and np.linalg.norm(hand,axis=1).max()<.27 and np.ptp(uv[ids],axis=0).max()>=12):
            hands.append((j,hand))
    return body,hands


def sam3d(movie,meta,weights):
    from sam_3d_body import SAM3DBodyEstimator,load_sam_3d_body
    model,cfg=load_sam_3d_body(checkpoint_path=str(weights/'model.ckpt'),
                              mhr_path=str(weights/'assets/mhr_model.pt'),device='cuda')
    engine=SAM3DBodyEstimator(sam_3d_body_model=model,model_cfg=cfg)
    poses=[]; hands=[]
    for i,ms,bgr in read_frames(movie,meta):
        centre,size,angle=actor(ms,meta,*bgr.shape[1::-1])
        mat=cv2.getRotationMatrix2D(tuple(centre),angle,384/size)
        mat[:,2]+=256-centre
        rgb=cv2.cvtColor(cv2.warpAffine(bgr,mat,(512,512)),cv2.COLOR_BGR2RGB)
        out=engine.process_one_image(rgb,bboxes=np.float32([[96,64,416,448]]),inference_type='full')
        body,fingers=sam_sample(out[0],mat[:,:2]*size/384) if len(out) else (None,[])
        poses.append(body);hands.append(fingers)
        if i%8==0:
            print('FRAME',movie.stem,i+1,len(meta['times']),flush=True)
    return {'sam3d':encode(poses,hands)}


def gv_video(movie,meta,dest):
    # Run GVHMR at the native 30 Hz cadence, decimating the 59.94 Hz clip by two.
    src=cv2.VideoCapture(str(movie))
    fps=src.get(cv2.CAP_PROP_FPS)
    step=round(fps/30)
    if step not in (1,2) or abs(fps/step-30)>.1:
        raise ValueError(fps)
    w,h=[int(src.get(k)) for k in [3,4]]
    out=cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),fps/step,(w,h))
    if not out.isOpened():
        raise RuntimeError('Cannot open writer')
    at=[]; boxes=[]; n=0
    try:
        while src.grab():
            if n%step==0:
                ok,img=src.retrieve()
                if not ok:
                    raise ValueError('decode')
                ms=src.get(cv2.CAP_PROP_POS_MSEC)
                at.append(ms)
                c,s,_=actor(ms,meta,w,h)
                boxes.append([*(c-s/2),*(c+s/2)])
                out.write(img)
            n+=1
    finally:
        src.release();out.release()
    delta=np.abs(np.asarray(at)[:,None]-np.asarray(meta['times']))
    if delta.min(0).max()>3:
        raise ValueError('Misaligned GVHMR frames')
    return torch.tensor(np.stack(boxes),dtype=torch.float32),delta.argmin(0)


def gvhmr(movie,meta,weights):
    import hydra
    import smplx
    from tools.demo import demo
    from hmr4d.configs import register_store_gvhmr
    from hmr4d.utils.geo.hmr_cam import get_bbx_xys_from_xyxy
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        with hydra.initialize_config_module(version_base='1.3',config_module='hmr4d.configs'):
            register_store_gvhmr()
            cfg=hydra.compose(config_name='demo',overrides=[
                'video_name='+movie.stem,'output_root='+folder,'static_cam=False','use_dpvo=False'])
        Path(cfg.preprocess_dir).mkdir(parents=True,exist_ok=True)
        boxes,indices=gv_video(movie,meta,cfg.video_path)
        torch.save({'bbx_xyxy':boxes,'bbx_xys':get_bbx_xys_from_xyxy(boxes,base_enlarge=1.2).float()},cfg.paths.bbx)
        print('GVHMR',movie.stem,'ViTPose, HMR2 and SimpleVO',flush=True)
        demo.run_preprocess(cfg)
        data=demo.load_data_dict(cfg)
        model=hydra.utils.instantiate(cfg.model,_recursive_=False)
        model.load_pretrained_model(cfg.ckpt_path)
        pred=model.eval().cuda().predict(data,static_cam=False)
        result={}
        mesh=smplx.SMPLX(model_path=str(weights/'body_models/smplx/SMPLX_NEUTRAL.npz'),
                         batch_size=len(indices),use_pca=False,flat_hand_mean=True).cuda()
        for code,space in [('gvhmr','incam'),('gvworld','global')]:
            params={k:v[indices.tolist()].cuda().float() for k,v in pred['smpl_params_'+space].items()
                    if k in ('body_pose','betas','global_orient','transl')}
            if len(params)!=4:
                raise ValueError(list(params))
            joints=mesh(**params).joints.detach().cpu().numpy().astype(float)
            # Pelvis, legs, spine, neck, head, upper limbs. Extrapolate head apex.
            body=joints[:,[0,2,5,8,1,4,7,6,12,15,15,16,18,20,17,19,21]].copy()
            body[:,10]+=.45*(body[:,9]-body[:,8])
            if code=='gvworld':
                body[:,:,1:]*=-1
            result[code]=encode(body,world=code=='gvworld')
        return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('method',choices=REVISIONS)
    parser.add_argument('key',choices=['nio42','nio5','m59_6'])
    parser.add_argument('root',type=Path)
    parser.add_argument('weights',type=Path)
    args=parser.parse_args()
    sys.path.insert(0,os.getcwd())
    if not torch.cuda.is_available():
        raise RuntimeError('A Colab GPU runtime is required')
    meta=json.loads((args.root/'wheel.json').read_bytes())[args.key]
    movie=args.root/(args.key+'.mp4')
    if hashlib.sha256(movie.read_bytes()).hexdigest()!=meta['sha256']:
        raise ValueError('Source mismatch')
    with torch.no_grad():
        layers=globals()[args.method](movie,meta,args.weights)
    if not all(len(s)==len(meta['times']) for s in layers.values()):
        raise ValueError('Incomplete output')
    record=dict(schema=1,key=args.key,method=args.method,revision=REVISIONS[args.method],
                sha256=meta['sha256'],times=meta['times'],layers=layers,gpu=torch.cuda.get_device_name())
    dest=args.root/f'{args.key}.{args.method}.json'
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(record,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(dest)
    print('DONE',dest.name,len(meta['times']),flush=True)


if __name__=='__main__':
    main()
