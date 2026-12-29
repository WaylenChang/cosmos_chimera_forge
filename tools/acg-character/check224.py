"""Compare two kernels in the same browser on every actual coupled solve."""
from metric224 import compile_player,room,change,Path,TemporaryDirectory,subprocess
from cloth223 import base,digest
from replay161 import build_replay
import base64,json,statistics

here=Path(__file__).parent


def compare(tmp,source):
    program=build_replay(room,'surface166.cjs')
    assert program==build_replay(source,'surface166.cjs')
    encoded=base64.b64encode((tmp/'weave.wasm').read_bytes()).decode()
    program=change(program,'function update(frame){','''const timings205=[];
function update(frame){''')
    program=change(program,'function weave158(rest,faces,clear,planes162,segments,panels){','''function weave158(rest,faces,clear,planes162,segments,panels){
 const other=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob("'''+encoded+'''"),c=>c.charCodeAt(0)))).exports;
 const shadow=[];
 function compare224(mode){
  for(let f=0;f<2;f++)shadow[f].set(solve169[f].buf);
  const row=[0,0];
  const order=timings205.length%2?[0,1]:[1,0];
  for(const idx of order){
   const solver=idx?other:api;
   const start=performance.now();
   solver.coupled182(mode);
   row[idx]=performance.now()-start;
  }
  for(let f=0;f<2;f++)for(let i=0;i<3*2337;i++){
   if(!Object.is(solve169[f].buf[i],shadow[f][i]))throw Error('Coupled result mismatch '+f+' '+i);
  }
  timings205.push(row);
 }''')
    program=change(program,'  api.pattern177(f);','''  shadow[f]=new Float64Array(other.memory.buffer,other.buffer(f),buf.length);
  shadow[f].set(buf);other.pattern177(f);
  api.pattern177(f);''')
    program=change(program,'()=>api.coupled182(recover?0:1)','()=>compare224(recover?0:1)')
    result=subprocess.run(['node',here/'browserReplay200.cjs',source/'bowShots/result.json'],input=program.encode(),stdout=subprocess.PIPE,check=True,timeout=420)
    data=json.loads(result.stdout)
    assert data['peakMM']==0 and len(data['samples'])==13
    rows=[pair for s in data['samples'] for pair in s['timings205']]
    assert len(rows)>=26
    data['kernels']=[digest(f/'weave.wasm') for f in (room,tmp)]
    data['source']=source.name
    print(len(rows),[statistics.median(x) for x in zip(*rows)],list(map(sum,zip(*rows))))
    return data


if __name__=='__main__':
    with TemporaryDirectory(dir=room) as path:
        tmp=Path(path)
        compile_player(tmp)
        report=compare(tmp,base)
        (room/'metric224.json').write_text(json.dumps(report,indent=2))
