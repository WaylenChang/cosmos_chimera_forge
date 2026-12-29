// Tension travels along the cut. Long spans transmit load across many
// stitches, short spans resolve peaks. Slack spans exert no pressure.
function tension91(silk,panels){
 const W=57,N=41*W,V=THREE.Vector3,S=smooth26;
 const d=new V(),a=new V(),b=new V();
 const mobility=Float64Array.from({length:N},(_,i)=>
  S(9,18,i%W)*(1-S(45,52,i%W))*(.15+.85*S(5,16,Math.floor(i/W))));
 const groups=[12,6,3,1].map(step=>{
  const edges=[];
  for(let f=0;f<2;f++){
   const rest=silk[f].source.attributes.position;
   const p=panels[f].p;
   for(let i=0;i<N;i++){
    const c=i%W,r=Math.floor(i/W);
    for(const stride of [1,W]){
     if(stride===1?c+step>=W:r+step>40)continue;
     const j=i+stride*step,x=mobility[i],y=mobility[j];
     if(!x&&!y)continue;
     let length=0;
     for(let k=i;k<j;k+=stride)
      length+=a.fromBufferAttribute(rest,k).distanceTo(b.fromBufferAttribute(rest,k+stride));
     edges.push({u:p[i],v:p[j],x:x/(x+y+.16),y:y/(x+y+.16),limit:length*1.075});
    }
   }
  }
  return edges;
 });
 const [left,right]=panels;
 return ()=>{
  for(const edges of groups)for(let pass=0;pass<6;pass++){
   for(let n=0;n<edges.length;n++){
    const {u,v,x,y,limit}=edges[pass%2?n:edges.length-1-n];
    const len=d.subVectors(v,u).length();
    if(len<=limit)continue;
    d.multiplyScalar(.72*(len-limit)/len);
    u.addScaledVector(d,x);
    v.addScaledVector(d,-y);
   }
   for(const row of [0,40])for(let c=10;c<52;c++){
    const i=row*W+c;
    right.p[i].copy(left.p[i].lerp(right.p[i],.5));
   }
  }
 };
}
