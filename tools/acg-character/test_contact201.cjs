const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const block=src.slice(src.indexOf(' // Compare sticking and sliding'),src.indexOf(' function route185(){'));
assert(block.includes("function contact201()")&&src.includes(block)&&/return contact196\(shell196(?:,probe)?\);/.test(src));
assert(!/chr_|\.clip|\.motion/.test(block));
const W=57,N=41*W;
const sheet=()=>[0,1].map(f=>Array.from({length:N},(_,i)=>new V(.005*(i%W),.005*Math.floor(i/W),f)));
const copy=(a,b)=>a.forEach((face,f)=>face.forEach((p,i)=>p.copy(b[f][i])));
const build=Function('V','W','N','rest','draw154','dirs172','copy185','solve','hit','evaluate185',
 'const route185=()=>solve(slip201),resolve196=()=>hit(slip201);'+block+'return contact201;');
function run(extension,trial,hits,residual,expected,calls){
 const rest=sheet(),draw=sheet(),dirs=sheet();
 let count=0,index=0;
 const solve=slide=>{
  index=slide;count++;
  assert.deepEqual(draw,rest);
  for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   const scale=slide?trial:extension;
   draw[f][i].x*=1+(Array.isArray(scale)?scale[f]:scale);
   dirs[f][i].set(0,slide,1);
  }
 };
 const check=build(V,W,N,rest,draw,dirs,copy,solve,i=>hits[i],()=>({residual:index?residual:0}));
 for(let k=1;k<=2;k++){
  copy(draw,rest);
  check();
  assert.equal(count,calls*k);
  assert.equal(dirs[1][N-1].y,expected);
  const scale=expected?trial:extension;
  assert.equal(draw[0][55].x,rest[0][55].x*(1+(Array.isArray(scale)?scale[0]:scale)));
 }
}
run(.01,0,[0,0],0,0,1);
run(-.2,0,[0,0],0,0,1);
run(.2,.05,[0,0],0,1,2);
run(.2,.05,[0,1],0,0,2);
run(.2,.05,[0,0],.001,0,2);
run(.01,.02,[8,0],0,1,2);
run(.2,.21,[0,0],0,0,2);

run([.01,.25],[.08,.08],[0,0],0,block.includes("slide.peak.every")||block.includes("bounded215(slide")?0:1,2);

// An initially compressed panel must not acquire tension hidden by its former slack.
run([-.2,.25],[.08,.08],[0,0],0,block.includes("slide.tension")||block.includes("bounded215(slide")?0:1,2);
run([-.2,.25],[-.08,.08],[0,0],0,1,2);
