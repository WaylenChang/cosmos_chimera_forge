"""Compare signed-area lining solves in the existing browser, including every rejected contact state."""
from cloth223 import room,base,digest
from cloth199 import embed_kernel
from probe214 import change
from replay161 import build_replay
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,json,statistics,sys

here=Path(__file__).parent


def compile_player(tmp,check=False):
    code=(room/'studio.js').read_text(encoding='utf8')
    kernel=(room/'weave.c').read_text()+'\n'+(here/'wall225.c').read_text()
    code=embed_kernel(room,tmp,code,kernel,strip_debug=True)
    start=code.index(' const changed173=')
    end=code.index(' function normals172()',start)
    original=code[start:end].replace('function wall173(', 'function baseline225(')
    block=""" function wall173(f,face,field,gauge,inward){
  const {api}=weave('line207');
  const buf=new Float64Array(api.memory.buffer,api.wallBuffer225(),10*N);
  for(let i=0;i<N;i++){
   face[i].toArray(buf,3*i);
   field[i].toArray(buf,3*N+3*i);
   lining171(f,Math.floor(i/W),i%W,i);
   u.normalize().toArray(buf,6*N+3*i);
  }
  buf.set(gauge,9*N);
  api.wallSolve225(inward);
  for(let i=0;i<N;i++)field[i].fromArray(buf,3*N+3*i);
 }
"""
    if check:
        block=original+block.replace('function wall173(', 'function fast225(')+"""
 function wall173(f,face,field,gauge,inward){
  const other=field.map(p=>p.clone());
  const t=[0,0];
  for(const j of timings205.length%2?[0,1]:[1,0]){
   const start=performance.now();
   if(j)fast225(f,face,other,gauge,inward);
   else baseline225(f,face,field,gauge,inward);
   t[j]=performance.now()-start;
  }
  for(let i=0;i<N;i++)if(!field[i].equals(other[i]))throw Error('Mismatch '+f+' '+i+' '+field[i].distanceTo(other[i]));
  timings205.push(t);
 }
"""
    code=code[:start]+block+code[end:]
    (tmp/'studio.js').write_bytes(code.encode())
    return code


def compare(tmp,source):
    compile_player(tmp,True)
    program=change(build_replay(tmp,'surface166.cjs'),'function update(frame){','const timings205=[];function update(frame){')
    result=subprocess.run(['node',here/'browserReplay200.cjs',source/'bowShots/result.json'],input=program.encode(),stdout=subprocess.PIPE,check=True,timeout=420)
    data=json.loads(result.stdout)
    assert data['peakMM']==0 and len(data['samples'])==13
    rows=[pair for s in data['samples'] for pair in s['timings205']]
    assert len(rows)>=52
    data['kernels']=[digest(f/'weave.wasm') for f in (room,tmp)]
    data['source']=source.name
    print(len(rows),[statistics.median(x) for x in zip(*rows)],list(map(sum,zip(*rows))))
    return data


if __name__=='__main__':
    source=room if sys.argv[1:]==['223'] else base
    with TemporaryDirectory(dir=room) as path:
        tmp=Path(path)
        report=compare(tmp,source)
        (room/('wall225-'+source.name[-3:]+'.json')).write_text(json.dumps(report,indent=2))
