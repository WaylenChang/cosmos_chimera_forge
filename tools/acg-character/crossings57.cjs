// Proper segment/triangle crossings of the two sewn faces, excluding shared vertices.
function crossings(p,indices){
 const tris=[],s=2337;
 function add(i,j,k){
  const t=[i,j,k];
  for(let d=0;d<3;d++){
   const a=p[3*i+d],b=p[3*j+d],c=p[3*k+d];
   t.push(Math.min(a,b,c),Math.max(a,b,c));
  }
  tris.push(t);
 }
 if(indices){for(let i=0;i<indices.length;i+=3)add(indices[i],indices[i+1],indices[i+2])}
 else for(let f=0;f<2;f++)for(let r=0;r<40;r++)for(let c=0;c<56;c++){
  const i=s*f+r*57+c;
  add(i,i+57,i+1);add(i+58,i+1,i+57);
 }
 const weld=i=>i%s<57||i%s>=2280?i%s:i;
 function edge(i,j,a,b,c){
  i*=3;j*=3;a*=3;b*=3;c*=3;
  const x=p[j]-p[i],y=p[j+1]-p[i+1],z=p[j+2]-p[i+2];
  const u=p[b]-p[a],v=p[b+1]-p[a+1],w=p[b+2]-p[a+2];
  const l=p[c]-p[a],m=p[c+1]-p[a+1],n=p[c+2]-p[a+2];
  const h=y*n-z*m,k=z*l-x*n,g=x*m-y*l,det=u*h+v*k+w*g;
  if(Math.abs(det)<1e-16)return false;
  const X=p[i]-p[a],Y=p[i+1]-p[a+1],Z=p[i+2]-p[a+2];
  const A=(X*h+Y*k+Z*g)/det;
  if(A<0||A>1)return false;
  const U=Y*w-Z*v,V=Z*u-X*w,W=X*v-Y*u,B=(x*U+y*V+z*W)/det;
  if(B<0||A+B>1)return false;
  const t=(l*U+m*V+n*W)/det;
  return t>1e-6&&t<1-1e-6;
 }
 tris.sort((a,b)=>a[3]-b[3]);
 const hits=[];
 for(let i=0;i<tris.length;i++){
  const a=tris[i];
  next:for(let j=i+1;j<tris.length;j++){
   const b=tris[j];
   if(b[3]>a[4])break;
   if(a[5]>b[6]||a[6]<b[5]||a[7]>b[8]||a[8]<b[7])continue;
   for(let k=0;k<3;k++)for(let l=0;l<3;l++)if(weld(a[k])===weld(b[l]))continue next;
   for(let k=0;k<3;k++){
    const l=(k+1)%3;
    if(edge(a[k],a[l],b[0],b[1],b[2])||edge(b[k],b[l],a[0],a[1],a[2])){
     hits.push([a[0],b[0]]);break;
    }
   }
  }
 }
 return hits;
}
module.exports=crossings;
if(require.main===module){
 const fs=require('fs');
 for(const file of process.argv.slice(2)){
  const data=fs.readFileSync(file),x=new Float32Array(data.buffer,data.byteOffset,data.length/4),counts=[],bins={};
  for(let i=0;i<x.length;i+=14022){
   const hits=crossings(x.subarray(i,i+14022));
   counts.push(hits.length);
   for(const pair of hits)for(const j of pair){
    const k=[Math.floor(j%2337/285)*5,Math.floor(j%57/8)*8].join('/');
    bins[k]=(bins[k]||0)+1;
   }
  }
  console.log(file.split('/').pop(),counts.reduce((a,b)=>a+b),counts.filter(Boolean).length,Math.max(...counts),Object.entries(bins).sort((a,b)=>b[1]-a[1]).slice(0,6).join(' '));
 }
}
