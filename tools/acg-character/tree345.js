 // Build once per mount. A new pose refits every box. Changing traversal
 // order is safe only because the smallest original triangle ID wins.
 const nodes=[],ends=[],ids=[];
 function swap(i,j){const t=rows[i];rows[i]=rows[j];rows[j]=t}
 function split(lo,hi,mid,k){
  while(hi-lo>1){
   const value=rows[(lo+hi)>>1].box.min[k];
   let l=lo,h=hi,i=lo;
   while(i<h){
    const x=rows[i].box.min[k];
    if(x<value)swap(i++,l++);
    else if(x>value)swap(i,--h);
    else i++;
   }
   if(mid<l)hi=l;
   else if(mid>=h)lo=h;
   else break;
  }
 }
 function build(lo,hi){
  const index=nodes.length,box=new THREE.Box3();
  nodes.push(box);
  ids.push(hi-lo===1?lo:-1);
  for(let i=lo;i<hi;i++)box.union(rows[i].box);
  if(hi-lo>1){
   const x=box.max.x-box.min.x,y=box.max.y-box.min.y,z=box.max.z-box.min.z;
   const mid=(lo+hi)>>1;
   split(lo,hi,mid,x>=y&&x>=z?'x':y>=z?'y':'z');
   build(lo,mid);build(mid,hi);
  }
  ends[index]=nodes.length;
 }
 build(0,rows.length);
 const jump=Uint32Array.from(ends),leaf=Int32Array.from(ids);
 const bounds=new Float64Array(nodes.length*6),root={box:nodes[0]};
 function refit(){
  for(let i=leaf.length-1;i>=0;i--){
   const j=i*6,id=leaf[i];
   if(id<0){
    const a=j+6,b=jump[i+1]*6;
    for(let k=0;k<3;k++){
     bounds[j+k]=Math.min(bounds[a+k],bounds[b+k]);
     bounds[j+k+3]=Math.max(bounds[a+k+3],bounds[b+k+3]);
    }
   }else{
    const p=rows[id].p,a=p[0],b=p[1],c=p[2];
    bounds[j]=Math.min(a.x,b.x,c.x);bounds[j+3]=Math.max(a.x,b.x,c.x);
    bounds[j+1]=Math.min(a.y,b.y,c.y);bounds[j+4]=Math.max(a.y,b.y,c.y);
    bounds[j+2]=Math.min(a.z,b.z,c.z);bounds[j+5]=Math.max(a.z,b.z,c.z);
   }
  }
  root.box.min.fromArray(bounds);root.box.max.fromArray(bounds,3);
 }
 function visit(){
  const lo=box.min,hi=box.max;
  for(let i=0;i<leaf.length;){
   const j=i*6;
   if(bounds[j]>hi.x||bounds[j+3]<lo.x||bounds[j+1]>hi.y||bounds[j+4]<lo.y||
      bounds[j+2]>hi.z||bounds[j+5]<lo.z){i=jump[i];continue}
   const id=leaf[i++];
   if(id<0)continue;
   const r=rows[id];
   if(r.id>=best)continue;
   const x=r.p[0],y=r.p[1],z=r.p[2];
   if(pierce(a,b,x,y,z)||pierce(b,c,x,y,z)||pierce(c,a,x,y,z)||pierce(x,y,a,b,c)||pierce(y,z,a,b,c)||pierce(z,x,a,b,c)){
    normal.subVectors(y,x).cross(e.subVectors(z,x)).normalize();
    origin.copy(x);
    best=r.id;
   }
  }
 }
