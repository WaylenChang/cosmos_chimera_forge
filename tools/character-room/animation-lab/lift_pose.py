"""Monocular 3D reconstruction for the local pose lab, with the published MotionBERT-Lite parameters."""
import hashlib
import subprocess
import json
from pathlib import Path

import numpy as np
import requests
import torch
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2] / '.local/pose-lab'
URL = 'https://huggingface.co/walterzhu/MotionBERT/resolve/370a9196aa3c89198b134c82476143b01c0fb32c/checkpoint/pose3d/FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin'
SHA = '9811155371db4ca5d20f31a36a232d41012e12e1333882888a564d741861148f'


def parameters():
    path = CACHE / 'motionbert-lite.bin'
    if not path.exists():
        r = requests.get(URL, timeout=60)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest() != SHA:
            raise ValueError('Unexpected model')
        path.write_bytes(r.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Invalid model')
    state = torch.load(path, map_location='cpu', weights_only=True)
    return {k.removeprefix('module.'):v for k,v in state['model_pos'].items()}

# H36M. Each edge starts at the parent, in topological order.
PARENT = [0,0,1,2,0,4,5,0,7,8,9,8,11,12,8,14,15]
SWAP = [0,4,5,6,1,2,3,7,8,9,10,14,15,16,11,12,13]


@torch.inference_mode()
def forward(w, xy):
    """Functional CPU inference for the 5-block, 8-head DSTformer Lite checkpoint."""
    def lin(x, name):
        return F.linear(x, w[name+'.weight'], w[name+'.bias'])

    def norm(x, name):
        return F.layer_norm(x, (256,), w[name+'.weight'], w[name+'.bias'])

    def branch(x, prefix, order):
        for axis in order:
            if axis == 't':
                x = x.transpose(1, 2)
            shape = x.shape
            qkv = lin(norm(x, prefix+'norm1_'+axis), prefix+'attn_'+axis+'.qkv')
            # Attend over either 17 joints or the time dimension of each joint.
            q, k, v = qkv.reshape(-1,shape[2],3,8,32).permute(2,0,3,1,4)
            mix = F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(shape)
            x = x + lin(mix, prefix+'attn_'+axis+'.proj')
            hidden = lin(norm(x,prefix+'norm2_'+axis),prefix+'mlp_'+axis+'.fc1')
            x = x + lin(F.gelu(hidden),prefix+'mlp_'+axis+'.fc2')
            if axis == 't':
                x = x.transpose(1,2)
        return x

    x = lin(xy, 'joints_embed') + w['pos_embed'] + w['temp_embed'][:, :xy.shape[1]]
    for i in range(5):
        a,b = [branch(x,f'blocks_{order}.{i}.',order) for order in ('st','ts')]
        mix = lin(torch.cat([a,b],dim=-1), f'ts_attn.{i}').softmax(-1)
        x = a * mix[..., :1] + b * mix[..., 1:]
    return lin(torch.tanh(lin(norm(x,'norm'),'pre_logits.fc')),'head')


def predict(weights, seq):
    # Evaluate a reflected copy in the same batch to reduce lateral bias.
    original = torch.tensor(seq, dtype=torch.float32)
    reflected = original[:,SWAP].clone()
    reflected[...,0].neg_()
    batch = torch.stack([original,reflected])
    windows = []
    for start in range(0,len(seq),195):
        stop = min(start+243,len(seq))
        out = forward(weights,batch[:,start:stop]).numpy()
        unflip = out[1][:,SWAP].copy()
        unflip[...,0] *= -1
        xyz = (out[0]+unflip)/2
        xyz -= xyz[:,0:1].copy()
        if start:
            weight = np.linspace(0,1,48)[:,None,None]
            windows[-1][-48:] = (1-weight)*windows[-1][-48:] + weight*xyz[:48]
            xyz = xyz[48:]
        windows.append(xyz)
        if stop == len(seq):
            break
    return np.concatenate(windows)


def prepare(frames, aspect):
    # Missing coordinates are filled only for model input, with confidence zero.
    n = len(frames)
    raw = np.zeros((n,13,3))
    for i,(_,joints) in enumerate(frames):
        if joints:
            raw[i] = joints[:13]
    good = (raw[...,2]>=.45) & (raw[...,:2]>=0).all(-1) & (raw[...,:2]<=1).all(-1)
    if good.sum() < 8:
        return None,good
    raw[...,0] *= aspect
    pts = raw[good,:2]
    low,high = pts.min(0),pts.max(0)
    raw[...,:2] = (raw[...,:2]-(low+high)/2)*(2/max(.05,max(high-low)))
    raw[...,2] = np.where(good, np.minimum(raw[...,2],1),0)
    for j in range(13):
        ids = np.where(good[:,j])[0]
        for k in (0,1):
            raw[:,j,k] = np.interp(np.arange(n),ids,raw[ids,j,k]) if len(ids) else 0
    x = raw[:,[7,8,10,12,7,9,11,1,1,0,0,1,3,5,2,4,6]].copy()
    x[:,0] = (raw[:,7]+raw[:,8])/2
    x[:,8] = (raw[:,1]+raw[:,2])/2
    x[:,7] = (x[:,0]+x[:,8])/2
    x[:,10,:2] += .36*(x[:,9,:2]-x[:,8,:2])
    return x,good


def lift(w, frames, aspect):
    seq,good = prepare(frames,aspect)
    visible = good.sum(1)
    supported = (visible>=8) & good[:,[1,2]].any(1) & good[:,[7,8]].any(1)
    if seq is None or not supported.any():
        return [None]*len(frames)
    xyz = predict(w,seq)
    if not np.isfinite(xyz).all():
        raise ValueError('Non-finite pose')
    # Normalize each chain to clip-median segment lengths in pelvis-relative units.
    vectors = xyz-xyz[:,PARENT]
    lengths = np.linalg.norm(vectors,axis=-1)
    typical = np.median(lengths[supported],axis=0)
    for a,b in [(1,4),(2,5),(3,6),(11,14),(12,15),(13,16)]:
        typical[a] = typical[b] = (typical[a]+typical[b])/2
    scale = typical[[2,3,7,8,9,10]].sum()
    if scale < 1e-5:
        return [None]*len(frames)
    fixed = np.zeros_like(xyz)
    for j,p in enumerate(PARENT[1:],1):
        fixed[:,j] = fixed[:,p]+vectors[:,j]*(typical[j]/scale)/np.maximum(lengths[:,j,None],1e-6)
    result = []
    for i,body in enumerate(fixed):
        ok = supported[i]
        # Do not show an invented performer in long occlusions.
        bridge = (visible[i]>=4 and supported[max(0,i-2):i].any() and supported[i+1:i+3].any()
                  and frames[min(i+2,len(frames)-1)][0]-frames[max(i-2,0)][0]<=300)
        if not ok and not bridge:
            result.append(None)
            continue
        mask = sum(1<<j for j,v in enumerate(seq[i,:,2]) if v>=.45)
        result.append([int(ok),mask,np.round(body.astype(float),5).reshape(-1).tolist()])
    return result

def run(keys):
    import time
    start = time.monotonic()
    torch.set_num_threads(5)
    weights = parameters()
    for i,key in enumerate(keys):
        path = CACHE/f'{key}.json'
        content = path.read_bytes()
        data = json.loads(content)
        if hashlib.sha256((CACHE/f'{key}.mp4').read_bytes()).hexdigest()!=data['sha256']:
            raise ValueError(key)
        stream = subprocess.check_output([
            'ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height',
            '-of','json',str(CACHE/f'{key}.mp4')],timeout=15)
        size = json.loads(stream)['streams'][0]
        width,height = size['width'],size['height']
        source = {'A':data}
        if data.get('trial'):
            source['B'] = data['trial']
            source.update(data['comparison']['layers'])
        if data.get('sceneFrames'):
            source['scene'] = dict(frames=data['sceneFrames'])
        layers = {}
        for code,layer in source.items():
            frames = layer['frames']
            if [f[0] for f in frames] != [f[0] for f in data['frames']]:
                raise ValueError((key,code,'time'))
            layers[code] = lift(weights,frames,width/height)
        data['pose3d'] = dict(model='MotionBERT-Lite',sha256=SHA,layers=layers)
        if path.read_bytes() != content:
            raise ValueError(f'Concurrent edit: {key}')
        tmp = path.with_suffix('.lift.tmp')
        tmp.write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')
        tmp.replace(path)
        print('DONE',i+1,len(keys),key,len(data['frames']),{k:sum(p is not None for p in v) for k,v in layers.items()},round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    import sys
    keys = json.loads((HERE/'sources.json').read_bytes())
    run(sys.argv[1:] or sorted(keys,key=lambda k:(len(keys[k])<7 or not keys[k][6].get('trial'),k)))
