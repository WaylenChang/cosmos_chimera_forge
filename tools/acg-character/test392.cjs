const fs=require('node:fs'),assert=require('node:assert/strict'),T=require('../../vendor/three.min.js');
const source=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/perf392/studio.js','utf8');
function part(a,b){const i=source.indexOf(a),j=source.indexOf(b,i);assert(i>=0&&j>i);return source.slice(i,j)}
const go=Function('V','M','smooth26','window',[
 'const W=57,N=41*W,C=14,R=11,startRow=7,rearRow=19,stats335={surfaces392:0};',
 'const d=new V(),a=d.clone(),b=d.clone(),normal=d.clone(),across=d.clone(),fore=d.clone(),bias=d.clone(),joints=[null,{at:d.clone()}];',
 'const index=(r,c)=>(startRow+3*r)*W+4*c;',
 'const rest=[0,1].map(f=>Array.from({length:N},(_,i)=>new V((i%W)*.005,.9-Math.floor(i/W)*.01,.03*Math.sin(i+f))));',
 'const panels=rest.map(face=>({base:face.map(v=>v.clone()),refs:face.map(()=>({m:new M()}))}));',
 'const sheets=rest.map(face=>Array.from({length:R+1},(_,r)=>Array.from({length:C+1},(_,c)=>({x:face[index(r,c)].clone()}))));',
 part(' function sample(sheet,r,c,out){',' // Two tapered supports'),
 part(' const draw154=rest.map(face=>face.map(()=>new V()));\n const raw154=', ' const strips153='),
 'return {stats335,draw154,run:surface154,pose(t){',
 'fore.set(Math.sin(t),Math.cos(t),.3).normalize();across.set(.4,Math.sin(t),.2).normalize();joints[1].at.set(t*.001,.8,.05);',
 'for(const sheet of sheets)for(const row of sheet)for(const e of row)e.x.addScaledVector(fore,.002);',
 'for(const p of panels)for(let i=0;i<N;i++){p.base[i].addScaledVector(across,.0005);p.refs[i].m.makeRotationX(i*.03+t)} }}'
].join('\n'));
const [a,b]=[true,false].map(baseline329=>go(T.Vector3,T.Matrix4,T.MathUtils.smoothstep,{baseline329}));
for(let t=0;t<60;t++){
 a.pose(t);b.pose(t);a.run();b.run();assert.deepEqual(a.draw154,b.draw154);
}
assert.equal(b.stats335.surfaces392,60);
for(const q of [a,b,b,a,b,a,a,b]){
 const t=performance.now();for(let i=0;i<1000;i++)q.run();
 console.log(q===a?'326':'392',performance.now()-t);
}
