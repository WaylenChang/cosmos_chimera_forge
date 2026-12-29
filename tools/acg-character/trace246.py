"""Locate sharp bends along the hanging binding under the actual mounted hold."""
from pathlib import Path
from tempfile import TemporaryDirectory
from cloth242 import room,digest
from probe214 import change
import subprocess,json,os
import numpy as np


def metrics(x):
    d=np.diff(np.asarray(x),axis=0)
    lengths=np.linalg.norm(d,axis=1)
    u=d/np.maximum(lengths[:,None],1e-10)
    angle=np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(axis=1),-1,1)))
    return dict(arc=1000*lengths.sum(),drop=-1000*d[:,1].sum(),rise=1000*np.maximum(d[:,1],0).sum(),
                turn=angle.max(),row=int(angle.argmax()+1),totalTurn=angle.sum(),tip=x[-1])


def trace(folder=room):
    code=(folder/'mineHold.js').read_text()
    code=change(code,'  window.freeze=j>0;','  window.trace163={};window.freeze=j>0;')
    code=code[:code.index('  const grid=')]+"""
  results.push({j,points,stages:window.trace163});
 }
 delete window.trace163;
 return {summary:n,results};
})()
"""
    runner=(folder/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    with TemporaryDirectory(dir=folder) as path:
        d=Path(path)
        (d/'mineHold.js').write_text(code)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node','--check',d/'mineHold.js'],check=True)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'hold'},check=True,timeout=600)
        assert json.loads((d/'hold/served.json').read_bytes())['studio.js']==digest(folder/'studio.js')
        data=json.loads((d/'hold/result.json').read_bytes())['results']
        assert len(data)==61
        rows=[]
        for r in data:
            row={}
            for side,off in [('Right',0),('Left',2)]:
                group={k:[metrics(p[0]) for p in faces] for k,faces in r['stages'][side].items()}
                group['mounted']=[metrics(p) for p in r['points'][off:off+2]]
                row[side]=group
            rows.append(row)
        (folder/'stages246.json').write_text(json.dumps(rows,allow_nan=False))
        for k,pair in rows[-1]['Left'].items():print(k,[[round(p[key],2) for key in ['arc','drop','rise','turn','row','totalTurn']] for p in pair])


if __name__=='__main__':
    trace()
