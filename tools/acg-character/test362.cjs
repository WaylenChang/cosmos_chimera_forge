const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,M=THREE.Matrix4;
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
function load(room){
 const src=fs.readFileSync(root+room+'/studio.js','utf8');
 function part(a,b){
  const i=src.indexOf(a),j=src.indexOf(b,i);
  assert(i>=0&&j>i,a);return src.slice(i,j);
 }
 const trial=room!=='release-326';
 const setup=part(trial?'const api362=':'function solveFabric(','// Drive the detailed pleats')+
  part('function slip322(','function skirtMaterial(');
 const legs=part(' const previous322=new M();',' return {update,fit,support,advance318');
 const step=part('  let phase=0,step318=-1;', '  ready=true;');
 const env={};
 const make=Function('THREE','V','M','window',`
 const W=80,H=52,limit=.56,arm=false,wrap=2*Math.PI;
 const smooth26=(lo,hi,x)=>{const t=Math.max(0,Math.min(1,(x-lo)/(hi-lo)));return t*t*(3-2*t)};
 const at=(u,v)=>v*W+(u+W)%W;
 const field=new Float32Array(W*H),prior=field.slice();
 const hip=new M(),toWorld=new M(),oldHip=new M(),inv=new M();
 const local318=new V(),other318=new V(),normal318=new V();
 ${setup}
 ${legs}
 const legs={frame318,slide318${trial?',export362':''}};
 function solve(columns,closed,transport,material,nodes,links){
  const rows=9,index=(r,c)=>r*columns+(c+columns)%columns,delta=new V();
  const fixed=nodes.slice(0,columns),free=nodes.slice(columns);
  const slip=transport?slip322(nodes,free,index,rows,material.give>0):null;
  const pose=true;
  ${trial?'const projectWaist=projector362(nodes,links,columns);':''}
  return (reset,steps,h,support)=>{
   ${step}
  };
 }
 return {solve,field,prior,oldHip,inv};`)(THREE,V,M,env);
 return {...make,env};
}
const paths=['release-326',process.argv.includes('--363')?'perf363':'perf362'].map(load);
function grid(api,columns,closed,transport,red){
 const nodes=[],links=[];
 for(let i=0;i<10*columns;i++){
  const c=i%columns,r=Math.floor(i/columns),a=c*2*Math.PI/columns;
  const rest=new V(.231*Math.sin(a),1.05-.023*r,.231*Math.cos(a));
  const q={r,c,rest,x:rest.clone(),pin:r===0,start:rest.clone(),end:rest.clone(),
    target:new V(),last:new V(),v:new V()};
  nodes.push(q);
  if(r)for(const j of [i-columns,r*columns+(c+columns-1)%columns].slice(0,c?2:1)){
   const p=nodes[j];links.push({a:p,b:q,len:rest.distanceTo(p.rest),gain:p.pin?1:.46});
  }
 }
 const run=api.solve(columns,closed,transport,{give:red?.08:0},nodes,links);
 return {nodes,run};
}
const cuts=[[32,true,true,true],[32,true,true,false],[32,true,false,true],[32,true,false,false],[8,false,false,false],[3,false,false,false]];
const suites=paths.map(api=>cuts.map(c=>grid(api,...c)));
for(let t=0;t<16;t++){
 const results=[];
 for(const [k,api] of paths.entries()){
  api.prior.set(api.field);api.oldHip.copy(api.inv);
  api.inv.makeRotationY(t*.013).setPosition(.011*Math.sin(t),-.015,.004);
  for(let i=0;i<4160;i++)api.field[i]=.242+.018*Math.sin(i*.21+t*.8);
  const supports=[[],[]];
  for(const [c,{nodes,run}] of suites[k].entries()){
   for(const q of nodes){
    q.start.copy(q.end);
    q.end.copy(q.rest).add(new V(.003*t,.008*Math.cos(t+q.r),-.013*Math.sin(t+q.c)));
   }
   run(t===0||t===8,t===0?36:4,1/120,supports[c<2?0:1]);
  }
  results.push(supports);
 }
 assert.deepStrictEqual(results[0],results[1]);
 for(let j=0;j<cuts.length;j++)assert.deepStrictEqual(suites[0][j].nodes,suites[1][j].nodes);
}
const stats=paths[1].env.waistStats351;
assert(stats.slips>0&&stats.loads>stats.slips&&stats.passes===6*stats.substeps);
console.log(stats);
