"""Measure the corner direction before and after material reconstruction."""
from cloth217 import room,digest
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess


def trace(folder):
    with TemporaryDirectory(dir=folder) as path:
        tmp=Path(path)
        code=(folder/'mineHold.js').read_text().split('  const points=panels.map(q=>probe(q));')[0]
        code=code.replace('  const t=Math.min(j,18)*c.duration/n;', '  window.trace163={};const t=Math.min(j,18)*c.duration/n;')
        code+="""
  const row={j};
  for(const [side,stages] of Object.entries(window.trace163)){
   row[side]={};
   for(const [stage,panels] of Object.entries(stages)){
    row[side][stage]=panels.map(([edge])=>{
     const d=new V(...edge[40]).sub(new V(...edge[27]));
     return Math.atan2(Math.hypot(d.x,d.z),-d.y)*180/Math.PI;
    });
   }
  }
  results.push(row);
 }
 return {summary:n,results};
})()"""
        runner=(folder/'surface.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
        (tmp/'trace.cjs').write_text(runner)
        (tmp/'mineHold.js').write_text(code)
        subprocess.run(['node',tmp/'trace.cjs','detail'],env={**os.environ,'OUT':'trace'},check=True)
        rows=json.loads((tmp/'trace/result.json').read_bytes())['results']
        assert len(rows)==61 and all('final' in row[side] for row in rows for side in ['Right','Left'])
        result={'player':digest(folder/'studio.js'),'rows':rows}
        (folder/'cornerTrace.json').write_text(json.dumps(result,allow_nan=False))
        print(rows[-1])


if __name__=='__main__':
    trace(room)
