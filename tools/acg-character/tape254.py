"""Measure actual rendered trim after skinning from the original isolated sleeve camera."""
from pathlib import Path
from tempfile import TemporaryDirectory
from cloth252 import room,digest
from hold213 import control
import os,sys,json,subprocess
from collections import Counter
here=Path(__file__).parent


def capture(folder):
    code=(room/'mineHold.js').read_text()
    code=code[:code.index('  const grid=')]+"""
  if(j===60){shot('Right');shot('Left');}
 }
 return {summary:n,results};
})()
"""
    code=code.replace('  function shot(', (here/'tape254.js').read_text()+'\n  function shot(')
    code=code.replace('   for(const {mesh:m} of v.meshes)if(m.visible&&!pair.some',"""   results.push(inspectTape(pair,cam.position));return;
   for(const {mesh:m} of v.meshes)if(m.visible&&!pair.some""")
    source=room if folder==control else folder
    runner=(source/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')

    with TemporaryDirectory(dir=source) as path:
        d=Path(path)
        (d/'mineHold.js').write_text(code)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node','--check',d/'mineHold.js'],check=True)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'hold','BASE155':'1' if folder==control else '0'},check=True,timeout=600)
        served=json.loads((d/'hold/served.json').read_bytes())
        assert served['studio.js']==digest(folder/'studio.js')
        data=json.loads((d/'hold/result.json').read_bytes())['results']
        assert len(data)==2 and all(len(pair)==2 and all(len(p)==101 for p in pair) for pair in data)
        (room/('openings'+folder.name[-3:]+'.json')).write_text(json.dumps(dict(served=served,right=data[0],left=data[1]),allow_nan=False))
        for pair in data:
            print(folder.name,[sum(all(k[0]!='visible' for k in r['eyes']) for r in p) for p in pair],flush=True)


if __name__=='__main__':
    for folder in (room,control):capture(folder)
