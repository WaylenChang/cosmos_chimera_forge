// Coupled line constraints on the rendered grid. Solve J M^-1 J^T
// along each yarn, pinning the crown and sharing the two sewn edges.
function weave158(rest,faces,clear){
 const W=57,H=41,V=THREE.Vector3;
 function yarn(f,start,stride,n,warp){
  const entries=[];
  for(let j=1;j<n;j++){
   const b=start+j*stride,a=b-stride;
   const len=rest[f][a].distanceTo(rest[f][b]);
   entries.push({a,b,len,dir:new V(),inv:0,k:0,x:0,wa:warp&&j===1?0:1,wb:1});
  }
  return entries;
 }
 const warp=[],weft=[];
 for(let f=0;f<2;f++){
  for(let c=0;c<W;c++)warp.push({f,line:yarn(f,c,W,H,true)});
  for(let r=1;r<H;r++)weft.push({f,line:yarn(f,r*W,1,W,false)});
 }
 const step=new V();
 function project(lines,gain,compliance){
  for(const {f,line} of lines){
   const face=faces[f];
   let prev;
   for(const e of line){
    const len=e.dir.subVectors(face[e.b],face[e.a]).length();
    e.dir.divideScalar(Math.max(len,1e-9));
    e.k=prev?-e.wa*e.dir.dot(prev.dir):0;
    e.inv=1/(e.wa+e.wb+compliance-(prev?e.k*e.k*prev.inv:0));
    e.x=(gain*(e.len-len)-(prev?e.k*prev.x:0))*e.inv;
    prev=e;
   }
   let next=0;
   for(let j=line.length-1;j>=0;j--){
    const e=line[j];
    e.x-=e.inv*next;
    next=e.k*e.x;
    step.copy(e.dir).multiplyScalar(e.x);
    if(e.wa)face[e.a].sub(step);
    face[e.b].add(step);
   }
  }
 }
 function contact(){
  for(const [f,face] of faces.entries())for(let i=0;i<face.length;i++){
   clear(face[i],f,i,.007);
  }
  for(let i=W*(H-1);i<W*H;i++){
   faces[0][i].lerp(faces[1][i],.5);
   clear(faces[0][i],0,i,.007);
   faces[1][i].copy(faces[0][i]);
  }
 }
 return ()=>{
  for(let k=0;k<7;k++){
   project(weft,.62,.025);
   project(warp,.75,.015);
   contact();
  }
 };
}
