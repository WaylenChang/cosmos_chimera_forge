"""Package the three local silent clips for a local upload bundle."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from wholebody_trial import BOXES,CACHE

KEYS=('nio42','nio5','m59_6')


def build(folder):
    if folder.resolve()!=(CACHE/'gpu-input').resolve():
        raise ValueError('Local cache only')
    folder.mkdir(parents=True,exist_ok=True)
    clips={}
    for key in KEYS:
        raw=json.loads((CACHE/f'{key}.json').read_bytes())
        video=CACHE/f'{key}.mp4'
        if hashlib.sha256(video.read_bytes()).hexdigest()!=raw['sha256']:
            raise ValueError(key)
        target=folder/video.name
        if not target.exists():
            shutil.copyfile(video,target)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=raw['sha256']:
            raise ValueError('Local copy '+key)
        clips[key]=dict(sha256=raw['sha256'],times=[t for t,_ in raw['frames']],boxes=BOXES[key],
                        window=raw['comparison']['window'])
    manifest=folder/'wheel.json'
    manifest.write_bytes(json.dumps(clips,allow_nan=False).encode())
    digest=hashlib.sha256(manifest.read_bytes()).hexdigest()
    with zipfile.ZipFile(CACHE/'WheelClips.zip','w') as archive:
        for file in [manifest,*[folder/(k+'.mp4') for k in KEYS]]:
            archive.write(file,file.name)
    worker=(HERE/'gpu_worker.py').read_text('utf-8-sig')
    setup=(HERE/'runtime.py').read_text('utf-8-sig').replace('MANIFEST_HASH',digest)
    setup+="\n(local/'gpu_worker.py').write_text("+repr(worker)+",encoding='utf8')\n"
    cells=[]
    def cell(text,kind='code'):
        obj=dict(cell_type=kind,metadata={},source=text.splitlines(keepends=True))
        if kind=='code':
            compile(text,'notebook','exec')
            obj.update(execution_count=None,outputs=[])
        cells.append(obj)
    cell("""# 舞空輪斬 · Colab GPU 骨架測試
依序測試《仁王 3》落葉劍、錐獨樂與《魔物獵人 荒野》空中迴旋亂舞。先執行環境檢查並選取本機 WheelClips.zip，再執行已取得權限的模型。兩者各自使用獨立環境。

- [SAM 3D Body 權限](https://huggingface.co/facebook/sam-3d-body-dinov3) 核准後，在 Colab 金鑰圖示設定唯讀的 `HF_TOKEN`，允許本筆記本使用。
- [SMPL-X](https://smpl-x.is.tue.mpg.de/register.php) 請確認符合非商業研究條款，將本人授權的 `SMPLX_NEUTRAL.npz` 上傳至本次暫存執行階段。骨架流程略過網格渲染。
- GVHMR 執行時會下載 [官方預訓練權重](https://github.com/zju3dv/GVHMR/blob/main/docs/INSTALL.md)。請先確認接受相關授權。若官方下載額度不足，可把對應三個子目錄放在 `/content/wheel_lab/checkpoints`。
- 先確認執行階段為 GPU。每完成一段會在 `results` 保存 JSON 與狀態檔。只有完整推估的 JSON 才能匯入本機實驗室。執行最後一格下載 WheelResults.json，匯入本機試播室。執行階段結束前請保存結果。
""",'markdown')
    cell(setup)
    cell("# SAM 3D Body · DINOv3 / MHR\nrun('sam3d')")
    cell("# GVHMR · camera and world views with SimpleVO\nrun('gvhmr')")
    cell("# Export completed clips, including partial batches\nexport_results()")
    notebook=dict(nbformat=4,nbformat_minor=0,cells=cells,metadata={
        'accelerator':'GPU','colab':{'name':'Wheel3D.ipynb','provenance':[],'gpuType':'T4'},
        'kernelspec':{'name':'python3','display_name':'Python 3'}})
    for root in (CACHE,folder):
        (root/'Wheel3D.ipynb').write_bytes(json.dumps(notebook,ensure_ascii=False,indent=1).encode())
    print('Notebook verified',digest,list(clips))


if __name__=='__main__':
    build(CACHE/'gpu-input')
