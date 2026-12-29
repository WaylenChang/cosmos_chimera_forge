# Colab GPU session. Model checkpoints and authentication stay out of the output folder.
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

from google.colab import files, userdata
import torch
if not torch.cuda.is_available():
    raise RuntimeError("Select Runtime > Change runtime type > GPU.")
print("GPU",torch.cuda.get_device_name())
import zipfile
local=Path('/content/wheel_lab')
local.mkdir(exist_ok=True)
project=local
result=local/'results'
result.mkdir(exist_ok=True)
archive=local/'WheelClips.zip'
if not archive.exists():
    print("Upload the local WheelClips.zip for this temporary GPU runtime.")
    files.upload(target_dir=str(local))
with zipfile.ZipFile(archive) as z:
    if set(z.namelist())!={'wheel.json','nio42.mp4','nio5.mp4','m59_6.mp4'}:
        raise ValueError("Unexpected archive")
    for info in z.infolist():
        if info.file_size>8000000: raise ValueError(info.filename)
        (local/info.filename).write_bytes(z.read(info))
source=local/'wheel.json'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='MANIFEST_HASH'
clips=json.loads(source.read_bytes())
for key,meta in clips.items():
    assert hashlib.sha256((local/(key+'.mp4')).read_bytes()).hexdigest()==meta['sha256']
print('Checked clips',list(clips))
subprocess.run([sys.executable,'-m','pip','install','-q','uv','gdown'],check=True)
def call(*args,cwd=None,timeout=720):
    subprocess.run([str(arg) for arg in args],check=True,cwd=cwd,timeout=timeout)

def update(model,state):
    msg=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')+' '+state
    print(model,msg,flush=True)
    (result/(model+'-status.txt')).write_text(msg)

def setup(model):
    gv=model=='gvhmr'
    repo='zju3dv/GVHMR' if gv else 'facebookresearch/sam-3d-body'
    rev='07baa88d928103957f43689edb19abf5a8fba2f5' if gv else 'b5c765a0d89d789985e186d396315e7590887b94'
    src=local/(model+'-'+rev[:8])
    if not src.exists():
        call('git','clone','--filter=blob:none','--no-checkout','https://github.com/'+repo+'.git',src)
    call('git','checkout','--detach',rev,cwd=src)
    env=local/('venv-'+model)
    py=env/'bin/python'
    if not py.exists():
        call('uv','venv','--seed','--python','3.10' if gv else '3.11',env)
    pip=[py,'-m','pip','install','--disable-pip-version-check','-q']
    if gv:
        call(*pip,'setuptools<81','wheel','numpy==1.23.5','cython<3','pip<25')
        call(*pip,'torch==2.3.0+cu121','torchvision==0.18.0+cu121','--extra-index-url','https://download.pytorch.org/whl/cu121')
        call(*pip,'--no-build-isolation','chumpy==0.70')
        # Honor the upstream 3.10 / cu121 / torch 2.3 combination.
        constraints=local/'gv-constraints.txt'
        constraints.write_text('numpy==1.23.5\nopencv-python==4.10.0.84\nscipy==1.13.1\ntorchmetrics==1.4.3\npytorch-lightning==2.3.0\nsetuptools<81\n')
        req=local/'gv-pip.txt'
        req.write_text('\n'.join(x for x in (src/'requirements.txt').read_text().splitlines()
                                 if x.strip() not in ['jupyter','black','ipdb','pycolmap','chumpy','cython_bbox','lapx']))
        call(*pip,'-c',constraints,'-r',req)
        call(*pip,'-c',constraints,'--no-build-isolation','cython_bbox','lapx','pycolmap==3.11.1')
        call(*pip,'--no-deps','-e',src)
    else:
        call(*pip,'torch==2.7.1','torchvision==0.22.1','--index-url','https://download.pytorch.org/whl/cu126')
        deps='pytorch-lightning pyrender opencv-python==4.10.0.84 numpy<2 yacs scikit-image einops timm dill pandas rich hydra-core hydra-submitit-launcher hydra-colorlog pyrootutils webdataset chump networkx==3.2.1 roma joblib seaborn wandb appdirs appnope ffmpeg cython jsonlines pytest xtcocotools loguru optree fvcore black pycocotools tensorboard huggingface_hub setuptools<81'.split()
        call(*pip,*deps)
    return src,py


def prepare(model):
    if model=='gvhmr':
        smpl=project/'SMPLX_NEUTRAL.npz'
        if not smpl.exists():
            print("Upload your licensed SMPLX_NEUTRAL.npz into the temporary runtime.")
            files.upload(target_dir=str(local))
        if not smpl.exists():
            update(model,'WAITING for licensed SMPLX_NEUTRAL.npz')
            return
        import gdown
        update(model,'Installing the GVHMR environment')
        src,py=setup(model)
        dest=src/'inputs/checkpoints'
        smpl_dir=dest/'body_models/smplx'
        smpl_dir.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(smpl,smpl_dir/smpl.name)
        files={'gvhmr/gvhmr_siga24_release.ckpt':'1c9iCeKFN4Kr6cMPJ9Ss6Jdc3SZFnO5NP',
               'hmr2/epoch=10-step=25000.ckpt':'1X5hvVqvqI9tvjUCb2oAlZxtgIKD9kvsc',
               'vitpose/vitpose-h-multi-coco.pth':'1sR8xZD9wrZczdDVo6zKscNLwvarIRhP5'}
        for name,file_id in files.items():
            f=dest/name
            f.parent.mkdir(parents=True,exist_ok=True)
            if f.exists():continue
            update(model,'Fetching official '+name)
            if (project/'checkpoints'/name).exists():
                shutil.copyfile(project/'checkpoints'/name,f)
            else:
                temp=f.with_suffix('.part')
                if not gdown.download(id=file_id,output=str(temp),quiet=False) or temp.stat().st_size<100000000:
                    raise IOError(name)
                temp.replace(f)
    else:
        from huggingface_hub import snapshot_download
        try:
            token=userdata.get('HF_TOKEN')
        except Exception:
            update(model,'WAITING for the Colab HF_TOKEN secret')
            return
        update(model,'Checking DINOv3 access and staging weights')
        try:
            dest=Path(snapshot_download('facebook/sam-3d-body-dinov3',token=token,revision='11aaa346c7204874a1cbafe3d39a979080b2c55a',
                            allow_patterns=['model.ckpt','assets/mhr_model.pt','model_config.yaml']))
        finally:
            del token
        assert all((dest/f).is_file() for f in ['model.ckpt','assets/mhr_model.pt','model_config.yaml'])
        update(model,'Installing the SAM 3D Body environment')
        src,py=setup(model)
    return src,py,dest

def run(model):
    try:
        ready=prepare(model)
        if not ready:return
        src,py,dest=ready
        for key in clips:
            update(model,'RUNNING '+key)
            call(py,local/'gpu_worker.py',model,key,local,dest,cwd=src,timeout=600)
            out=local/(key+'.'+model+'.json')
            out.replace(result/out.name)
            update(model,'SAVED '+out.name)
        update(model,'COMPLETE')
    except BaseException as exc:
        update(model,'FAILED '+type(exc).__name__+' (see the cell output)')
        if isinstance(exc,KeyboardInterrupt):raise
        traceback.print_exc()

def export_results():
    records=[json.loads(p.read_bytes()) for p in sorted(result.glob('*.json'))]
    if not records:
        raise RuntimeError("No completed results. Review the model cells first.")
    path=local/'WheelResults.json'
    path.write_text(json.dumps(dict(schema=1,results=records),allow_nan=False))
    files.download(str(path))
