 // A sleeve is a connected sheet. If length projection separates adjacent
 // yarns, solve the entire affected strip from adjacent feasible sections.
 function strip183(){
  const bad=new Uint8Array(W);
  const total=c=>cut160[0][N-W+c]+cut160[1][N-W+c];
  const lengths=rest.map(face=>Array.from({length:W},(_,c)=>{
   let len=0;for(let i=W+c;i<N;i+=W)len+=face[i].distanceTo(face[i-W]);return len;
  }));
  function score(c,mark){
   let error=0,largest=0,cost=0;
   for(let f=0;f<2;f++){
    const p=draw154[f],q=rest[f];
    let length=0;
    for(let i=c;i<N;i+=W){
     if(i>=W){
      const l=p[i].distanceTo(p[i-W]),d=l-q[i].distanceTo(q[i-W]);
      largest=Math.max(largest,d);
      length+=l;cost+=d*d;
     }
     if(c){
      const d=p[i].distanceTo(p[i-1])-q[i].distanceTo(q[i-1]);
      cost+=d*d;
     }
    }
    error+=Math.max(0,Math.abs(length-lengths[f][c])-.000121);
   }
   if(mark&&(error>0||largest>.060))bad[c]=1;
   return cost+100*error;
  }
  for(let i=0;i<W;i++)score(i,true);
  if(!bad.some(Boolean))return;
  const saved=draw154.map(face=>face.map(p=>p.clone()));
  const mask=new Uint8Array(W);
  for(let i=1;i<W-1;i++)for(let j=Math.max(i-2,0);j<=Math.min(W-1,i+2);j++)mask[i]|=bad[j];
  for(let c=1;c<W-1;c++){
   if(!mask[c])continue;
   const lo=c-1;
   let hi=c+1;
   while(mask[hi])hi++;
   const selection=new Uint8Array(W);
   selection.fill(1,c,hi);
   function energy(){
    let sum=0;for(let j=c;j<=hi;j++)sum+=score(j,false);return sum;
   }
   let best=energy();
   const bestGrid=draw154.map(face=>face.map(p=>p.clone()));
   for(const offset of [0,.02,-.02,.05,-.05])for(const weight of [0,.5,.8]){
    for(let j=c;j<hi;j++){
     const t=(j-lo)/(hi-lo),ratio=(total(j)-total(lo))/(total(hi)-total(lo)||1);
     const mix=t+(Math.min(1,Math.max(0,ratio))-t)*weight;
     for(let f=0;f<2;f++)for(let i=0;i<N;i+=W)
      draw154[f][i+j].lerpVectors(saved[f][i+lo],saved[f][i+hi],mix).addScaledVector(across,offset*4*t*(1-t));
    }
    paths(true,selection);
    const loss=energy();
    if(loss<best){
     best=loss;
     for(let f=0;f<2;f++)for(let j=c;j<hi;j++)for(let i=j;i<N;i+=W)bestGrid[f][i].copy(draw154[f][i]);
    }
   }
   for(let f=0;f<2;f++)for(let j=c;j<hi;j++)for(let i=j;i<N;i+=W)draw154[f][i].copy(bestGrid[f][i]);
   c=hi;
  }
 }
