const THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
// INSERT
function metrics(face){
 const du=new V(),dv=new V(),n=new V(),last=new V();
 const rows=[],cols=[];
 let folds=0,area=0,max=0;
 for(let r=0;r<=40;r++){
  let x=0;
  for(let c=0;c<56;c++){
   const i=r*57+c;
   du.subVectors(face[i+1],face[i]);
   x+=du.length();
   max=Math.max(max,du.length());
   if(r<40){
    dv.subVectors(face[i+57],face[i]);
    n.crossVectors(du,dv);
    if(c&&n.dot(last)<0)folds++;
    last.copy(n);
    area+=n.length()*.5;
    du.subVectors(face[i+58],face[i+57]);
    dv.subVectors(face[i+58],face[i+1]);
    area+=n.crossVectors(du,dv).length()*.5;
   }
  }
  rows.push(x);
 }
 for(let c=0;c<57;c++){
  let x=0;
  for(let i=c;i<40*57;i+=57)x+=face[i].distanceTo(face[i+57]);
  cols.push(x);
 }
 return {cols,rows,folds,area,max};
}
const records=JSON.parse(require('fs').readFileSync(process.argv[2]));
const errors=(a,b)=>Math.max(...a.map((x,i)=>Math.abs(x-b[i])*1000));
let peak=0;
for(const r of records.results){
 let high=[0,0,0,0,0];
 if(r.material.length!==2)throw Error(r.motion);
 for(const input of r.material){
  const {rest,draw154}=update(input);
  for(const [f,face] of draw154.entries()){
   const a=metrics(face),b=metrics(rest[f]);
   high=[errors(a.cols,b.cols),errors(a.rows,b.rows),Math.abs(100*(a.area/b.area-1)),a.folds,a.max*1000].map((x,i)=>Math.max(x,high[i]));
   peak=Math.max(peak,errors(face.flatMap(pt=>pt.toArray()),input.post[f]));
  }
 }
 console.log(r.motion,...high.map(x=>x.toFixed(2)));
}
console.log('Peak coordinate difference (mm)',peak);
if(!Number.isFinite(peak)||process.argv[3]==='check'&&peak>1e-5)throw Error('Invalid replay');
