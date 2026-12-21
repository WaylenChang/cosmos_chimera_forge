// Check the same local material paths before and after player interpolation.
const fs=require('node:fs'),path=require('node:path');
const tension=require('node:vm').runInNewContext(fs.readFileSync(path.join(__dirname,'tension56.js'),'utf8')+'\ntension56');
const span=41*57*3;
const rails=[[40,0,56,3],[10,56,30,171],[30,0,56,3]];
function arc(grid,start,[row,col,n,step]){
 let k=start+3*(row*57+col),sum=0;
 for(let i=0;i<n;i++,k+=step)
  sum+=Math.hypot(grid[k]-grid[k+step],grid[k+1]-grid[k+step+1],grid[k+2]-grid[k+step+2]);
 return sum;
}
for(const clip of ['idle','walk','run'])for(const style of ['original','alternate']){
 const bytes=fs.readFileSync(path.join(process.argv[2],'chr_'+clip+'-'+style+'.bin'));
 const grid=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4);
 const dst=new Float32Array(span*2);
 const peak=[0,0,0],before=[0,0,0];
 for(let k=0;k<grid.length;k+=span){
  const b=(k-4*span+grid.length)%grid.length,n=(k+4*span)%grid.length,m=(n+4*span)%grid.length;
  for(const u of [.25,.5,.75]){
   for(let j=0;j<span;j++){
    const a=grid[b+j],x=grid[k+j],y=grid[n+j],d=grid[m+j];
    dst[j]=x+.5*u*(y-a+u*(2*a-5*x+4*y-d+u*(3*(x-y)+d-a)));
   }
   const goal=rails.map(r=>(1-u)*arc(grid,k,r)+u*arc(grid,n,r));
   function check(out){
    rails.forEach((r,i)=>{out[i]=Math.max(out[i],1000*Math.abs(arc(dst,0,r)-goal[i]))});
   }
   check(before);
   tension(grid,dst,k,n,u,span);
   check(peak);
  }
 }
 console.log(clip,style,'mm',before.map(x=>x.toFixed(3)),peak.map(x=>x.toFixed(3)));
 if(peak.some(x=>!Number.isFinite(x)||x>.1))process.exitCode=1;
}
