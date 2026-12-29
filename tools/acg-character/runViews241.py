"""Store only matched run views and grain measurements after comparing mounted meshes."""
from cloth238 import room as control,digest
from cloth241 import room
import json,os,subprocess,base64
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np


def capture(folder):
    tag='run239'
    with TemporaryDirectory(dir=folder) as temp:
        p=Path(temp)
        (p/'run.js').write_text((folder/'surface.js').read_text().replace('["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]','["chr_run"]').replace('[0,1,2,5,21,22,23]','[1,2,20,21,22,23]'))
        (p/'capture.cjs').write_text((folder/'surface.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);').replace("'surface.js'","'run.js'"))
        subprocess.run(['node',p/'capture.cjs','detail'],env={**os.environ,'FAST':'1','OUT':tag},check=True,timeout=480)
        a,b=control/tag,p/tag
        assert (a/'mount.json').read_bytes()==(b/'mount.json').read_bytes()
        out=folder/'runViews'
        out.mkdir(exist_ok=True)
        data=[]
        for d,study in [(a,control),(b,folder)]:
            assert json.loads((d/'served.json').read_bytes())['studio.js']==digest(study/'studio.js')
            data.append(json.loads((d/'result.json').read_bytes())['results'])
        assert len(data[0])==len(data[1])==6
        summary=[]
        for x,y in zip(*data,strict=True):
            assert x['motion']==y['motion'] and x['source']==y['source']
            j=int(x['motion'].split('_')[-1])
            grids=[]
            for z,study in [(x,control),(y,folder)]:
                for i,image in enumerate(z['pictures']):
                    pic=base64.b64decode(image.split(',')[1],validate=True)
                    dest=out/f'{study.name[-3:]}_{j}_{i}.jpg'
                    dest.write_bytes(pic)
                    assert dest.read_bytes()==pic
                grids.append(np.array([piece['points'] for piece in z['panels']]))
            disp=1000*np.linalg.norm(grids[1]-grids[0],axis=-1)
            metrics={'step':j,'peakMM':disp.max(axis=1).tolist(),'rmsMM':np.sqrt((disp**2).mean(axis=1)).tolist()}
            summary.append(metrics)
            print(j,np.round(metrics['peakMM'],3),flush=True)
        (out/'measures.json').write_text(json.dumps(summary,indent=2,allow_nan=False))


if __name__=='__main__':
    capture(room)
