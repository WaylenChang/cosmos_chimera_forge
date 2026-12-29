"""Collect final-grid solver inputs through a mounted mining impact and hold."""
from cloth242 import room,digest
from tempfile import TemporaryDirectory
from pathlib import Path
import json,os,subprocess
import numpy as np


def capture(room=room):
    code=(room/'surface.js').read_text()
    code=code[:code.index(' for(const [id,c] of clips.filter')]+"""
 const [id,c]=clips.find(([,c])=>c.name==='chr_mine_pick');
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 const n=Math.round(c.duration*30);
 for(let j=0;j<=60;j++){
  const t=Math.min(j,18)*c.duration/n;
  action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
  window.freeze=j>0;
  window.material165=[18,24,60].includes(j)?[]:null;
  v.clone.updateMatrixWorld(true);window.fitFrame(v,j*c.duration/n);v.clone.updateMatrixWorld(true);
  window.freeze=true;
  if(window.material165)results.push({motion:c.name+'_'+j,material:window.material165,...captureGeometry()});
 }
"""+code[code.index(' window.material165=null;'):]
    runner=(room/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    with TemporaryDirectory(dir=room) as path:
        d=Path(path)
        (d/'mineHold.js').write_text(code)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node','--check',d/'mineHold.js'],check=True)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'hold'},check=True,timeout=600)
        assert json.loads((d/'hold/served.json').read_bytes())['studio.js']==digest(room/'studio.js')
        data=json.loads((d/'hold/result.json').read_bytes())
        hold=room/('hold'+room.name[-3:])
        if (hold/'result.json').exists():
            ref=json.loads((hold/'result.json').read_bytes())['results']
        else:
            ref=json.loads((hold/'hold.json').read_bytes())['result']['steps']
        assert len(data['results'])==3
        for s in data['results']:
            j=int(s['motion'].split('_')[-1])
            x=np.array([p['points'][:2337] for p in s['panels']])
            if 'grid' in ref[j]:
                assert np.max(abs(x-np.array(ref[j]['grid'])))<1e-7
            else:
                edge=x[:,56::57,:]
                delta=np.diff(edge[:,7:,:],axis=1)
                unit=delta/np.linalg.norm(delta,axis=2,keepdims=True)
                turns=np.degrees(np.arccos(np.sum(unit[:,1:]*unit[:,:-1],axis=2).clip(-1,1)))
                assert np.max(abs(turns.max(axis=1)-ref[j]['turn']))<.001
                assert np.max(abs(edge[::2,-1]*1000-ref[j]['tip']))<.001
            del s['pictures']
        out=room/'impact246'
        out.mkdir(exist_ok=True)
        (out/'result.json').write_text(json.dumps(data,separators=(',',':')))
        (out/'served.json').write_bytes((d/'hold/served.json').read_bytes())
        subprocess.run(['compact.exe','/C','/Q',out/'result.json'],check=True)


if __name__=='__main__':
    capture()
