// Restore the sampled material arcs after cubic interpolation. Corrections
// fade into the neighbouring rows and vanish at the attachment and corner.
function tension56(grid,dst,offset,next,u,span){
 const gradient=new Float64Array(57*3),flow=new Float64Array(57*3);
 const smooth=(v)=>{v=Math.min(1,Math.max(0,v));return v*v*(3-2*v)};
 function length(a,base,step,n,write){
  let arc=0;
  if(write)gradient.fill(0);
  for(let i=0;i<n;i++){
   const k=base+i*step;
   const x=a[k+step]-a[k],y=a[k+step+1]-a[k+1],z=a[k+step+2]-a[k+2];
   const d=Math.sqrt(x*x+y*y+z*z);
   arc+=d;
   if(!write||d<1e-9)continue;
   const j=3*i;
   gradient[j]-=x/d;gradient[j+1]-=y/d;gradient[j+2]-=z/d;
   gradient[j+3]+=x/d;gradient[j+4]+=y/d;gradient[j+5]+=z/d;
  }
  return arc;
 }
 function project(row,col,n,vertical){
  const base=3*(row*57+col),step=vertical?171:3;
  const goal=(1-u)*length(grid,offset+base,step,n,false)+u*length(grid,next+base,step,n,false);
  const first=vertical?1:6;
  for(let iter=0;iter<180;iter++){
   const gap=goal-length(dst,base,step,n,true);
   if(Math.abs(gap)<.00001)break;
   let den=0;
   for(let i=first;i<n;i++){
    const w=smooth((i-first+1)/6)*smooth((n-i)/6)*(vertical?smooth(Math.abs(i-20)/6):1);
    for(let k=i*3;k<i*3+3;k++){
     flow[k]=w*(.5*gradient[k]+.25*(gradient[k-3]+gradient[k+3]));
     den+=gradient[k]*flow[k];
    }
   }
   const scale=Math.max(-.10,Math.min(.10,gap/Math.max(.001,den)));
   for(let h=0;h<10;h++){
    const w=scale*smooth(1-h/10);
    for(let i=first;i<n;i++){
     const k=base+i*step-h*(vertical?3:171);
     for(let j=0;j<3;j++){
      const shift=w*flow[i*3+j];
      dst[k+j]+=shift;dst[k+j+span]+=shift;
      if(row===30&&h>0){
       const m=k+j+342*h;
       dst[m]+=shift;dst[m+span]+=shift;
      }
     }
    }
   }
  }
 }
 project(40,0,56,false);
 for(let pass=0;pass<2;pass++){
  project(30,0,56,false);
  project(10,56,30,true);
 }
}
