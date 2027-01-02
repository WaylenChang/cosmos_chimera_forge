"""Inspect public game footage for silhouette and timing. Never bundle it."""
from pathlib import Path
import requests, subprocess as sp, concurrent.futures as cf
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/SingleAA/study'
clips=['e9a14544287af3f2f0ce314df34350fa','96a4160834153a2ee9f7be34d21a555a','7b4d6249e632977334a8bea3ab89b0a7','a1153f77a7fe8912b854b954b15730f3']
def read(i):
    src='https://img.gamewith.jp/common_movies/'+clips[i]+'.mp4'
    p=D/(str(i)+'.mp4')
    if not p.exists() or p.stat().st_size<1024:
        r=requests.get(src,timeout=15);r.raise_for_status()
        import tempfile
        with tempfile.TemporaryDirectory(dir=D) as work:
            raw=Path(work)/'study.mp4'
            raw.write_bytes(r.content)
            sp.run(['ffmpeg','-y','-loglevel','error','-i',str(raw),'-an','-c:v','copy',str(p)],check=True)
    dur=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
    print(i,dur)
    sp.run(['ffmpeg','-y','-loglevel','error','-i',str(p),'-vf',f'fps={16/dur},scale=240:-2,tile=4x4','-frames:v','1',str(p.with_suffix('.jpg'))],check=True)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(read,range(4)))
