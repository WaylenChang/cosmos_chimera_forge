"""Dual-surface test on the identical recorded incoming states, with independent contacts."""
from cloth236 import room,digest
from cloth231 import room as control
from replay161 import build_replay
from probe214 import change
from pathlib import Path
import json,subprocess
here=Path(__file__).parent


def check(folder=room, source=control, tag="bowShots", expected=13, output="spread.json", diagnostic=False):
    code=build_replay(folder,'surface166.cjs')
    code=change(code,'return {rest,draw154};}',"""return {rest,draw154,dirs172,thickness172};}""")
    code=change(code,'const frame=state.grid??=(update({...state,sample}).draw154);',"""const grid=state.grid??=update({...state,sample});
  const frame=grid.draw154;
  const old=points.slice(0,2337);
  function dimensions(p){
   const sum=(start,step,count)=>{
    let total=0;
    for(let i=1;i<count;i++)total+=p[start+i*step].distanceTo(p[start+(i-1)*step]);
    return total*1000;
   };
   return [Array.from({length:41},(_,j)=>sum(j*57,1,57)),Array.from({length:57},(_,c)=>sum(c,57,41))];
  }
  const [ref,grain]=dimensions(grid.rest[f]),[a,b]=dimensions(old),[x,y]=dimensions(frame[f]);
  const diff=(a,b)=>Math.max(...a.map((v,j)=>Math.abs(v-b[j])));
  const row={old:diff(a,ref),now:diff(x,ref),warp:diff(b,y),residual:diff(y,grain),gauge:0};
  timings205.push(row);""")
    code=change(code,'points[j].add(delta);points[j+2337].add(delta);',"""const thickness=points[j].distanceTo(points[j+2337]);
   points[j].copy(frame[f][j]);
   points[j+2337].copy(points[j]).addScaledVector(grid.dirs172[f][j],grid.thickness172[f][j]);
   row.gauge=Math.max(row.gauge,1000*Math.abs(points[j].distanceTo(points[j+2337])-thickness));""")
    code=change(code,'const totals=[];','const totals=[],timings205=[];')
    code=change(code,'const totals=[],timings205=[];',(here/'measure173.js').read_text()+'\nconst totals=[],timings205=[];')
    code=change(code,'  timings205.push(row);',"""  q.source={attributes:{position:new THREE.BufferAttribute(Float64Array.from(sample.source[i]),3)}};
  measureWalls(q,points);row.before=wallStats.get(q);
  timings205.push(row);""")
    code=change(code,'  hits.push(test(root,q).length);',"""  measureWalls(q,points);row.after=wallStats.get(q);
  hits.push(test(root,q).length);""")
    if diagnostic:
        code=change(code,'  timings205.push(row);',"""  const edge=points=>{
   const p=points.filter((v,i)=>i%57===56),u=p.slice(1).map((v,j)=>v.clone().sub(p[j]));
   const a=u.slice(1).map((v,j)=>v.angleTo(u[j])*180/Math.PI);
   return {drop:1000*(p[0].y-p[40].y),rise:1000*u.reduce((s,v)=>s+Math.max(0,v.y),0),turn:Math.max(...a),total:a.reduce((s,v)=>s+v,0),tip:p[40].toArray()};
  };
  row.initial=edge(old);row.edge=edge(frame[f]);
  let compression=0,stretch=0,square=0;
  for(let i=1;i<2337;i++)if(i%57){
    const d=1000*(frame[f][i].distanceTo(frame[f][i-1])-grid.rest[f][i].distanceTo(grid.rest[f][i-1]));
    compression=Math.min(compression,d);stretch=Math.max(stretch,d);square+=d*d;
  }
  row.local={compression,stretch,rms:Math.sqrt(square/(41*56))};
  if(state.prior215){
   const prior=state.prior215[f];
   const steps=frame[f].map((v,j)=>1000*v.distanceTo(new V().fromArray(prior,3*j)));
   row.history={peak:Math.max(...steps),rms:Math.sqrt(steps.reduce((s,x)=>s+x*x,0)/steps.length)};
  }
  timings205.push(row);""")
    runner=(here/'browserReplay200.cjs').read_text()
    runner=change(runner,"assert(peak<1e-5,'Position mismatch '+motion+' '+peak);","assert(Number.isFinite(peak));")
    if diagnostic:
        runner=change(runner,"assert(before.every((n,i)=>n===after[i]),'Contact mismatch '+motion);","assert(after.length===4);")
    path=source/tag/'result.json'
    assert json.loads((path.parent/'served.json').read_bytes())['studio.js']==digest(source/'studio.js')
    result=subprocess.run(['node','-e',runner,'check',path],input=code.encode(),check=True,stdout=subprocess.PIPE,timeout=420)
    report=json.loads(result.stdout)
    report['player']=digest(folder/'studio.js')
    assert len(report['samples'])==expected
    for s in report['samples']:
        rows=s['timings205']
        print(s['motion'],round(s['peakMM'],3),[(round(r['old'],3),round(r['now'],3)) for r in rows if abs(r['old']-r['now'])>.001])
        if diagnostic:continue
        assert all(r['warp']<.001 and r['gauge']<.001 and r['now']<=r['old']+.001 for r in rows)
    (folder/output).write_text(json.dumps(report,indent=2,allow_nan=False))


if __name__=='__main__':
    check()
