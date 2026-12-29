const fs=require('node:fs'),THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const part=(a,b)=>code.slice(code.indexOf(a),code.indexOf(b,code.indexOf(a)));
const run=Function('THREE','V','draw154','rest','dirs172','thickness172','inward171',`
 const N=2337,W=57, saved206=rest.map(f=>f.map(()=>new V())),lining206=rest.map(f=>f.map(()=>new V()));
 function copy185(dst,src){for(let f=0;f<2;f++)for(let i=0;i<N;i++)dst[f][i].copy(src[f][i])}
 const evaluate185=()=>({residual:0}),resolve196=()=>0;
 ${part(' const widths201=', ' function contact201(')}
 ${part(' function crown208(', ' function rim208(')}
 ${part(' function protected238(', ' function shell210(').replace('if(next.energy<before.energy&&bounded215(next,before)&&next.hem<before.hem&&',`
 console.log(depth, Math.round(before.hem*1e4)/10,Math.round(next.hem*1e4)/10,Math.round(1e6*(next.energy-before.energy)),next.tension.map((v,i)=>Math.round(1e5*(v-before.tension[i]))),protected238(depth,40-depth));
 if(next.energy<before.energy&&bounded215(next,before)&&next.hem<before.hem&&`)}
 spread239();
`);
const s=JSON.parse(fs.readFileSync(process.argv[3])).results[3];
const rows=s.panels.slice(0,2).map(a=>a.points.map(p=>new V(...p)));
const grid=rows.map(row=>row.slice(0,2337));
const rest=s.source.slice(0,2).map(a=>Array.from({length:2337},(_,i)=>new V().fromArray(a,3*i)));
const u=rows.map(row=>row.slice(2337).map((p,i)=>p.clone().sub(row[i])));
const g=u.map(row=>row.map(v=>v.length()));
run(THREE,V,grid,rest,u.map(row=>row.map(v=>v.normalize())),g,[-1,1]);
