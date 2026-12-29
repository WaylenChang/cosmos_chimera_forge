// Build the front support from current pleats after leg fitting. Live gait
// has a coupled skirt pass and retains its existing contact order.
function pleats115(view){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26;
 const frame=new M(),inv=new M(),pt=new V();

 const pleats=view.meshes.map(q=>q.mesh).filter(m=>(m.userData.name||m.name).startsWith('Knife pleat'));
 const side=new V(),center=new V();
 const rails=[new Float32Array(64),new Float32Array(64)];
 function update(){
  for(const rail of rails)rail.fill(-1);
  for(const m of pleats){
   if(!m.visible)continue;
   const sk=m.skeleton,k=sk.bones.findIndex(b=>b.name==='Hips');
   frame.multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
   inv.copy(frame).invert();
   const p=m.geometry.attributes.position;
   for(let i=0;i<p.count;i+=2){
    m.boneTransform(i,pt.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(inv);
    const y=(pt.y-.5)*80;
    for(let j=Math.max(0,Math.ceil(y-2));j<=Math.min(63,y+2);j++)
     for(let f=0;f<2;f++){
      const reach=(f?1:-1)*pt.x*.8+pt.z*.6;
      rails[f][j]=Math.max(rails[f][j],reach-.003*(j-y)**2);
     }
   }
  }
 }
 function pressure(panels){
  const [a,b]=panels.map(q=>q.p);
  const s=Math.sign(center.lerpVectors(a[14],b[14],.5).applyMatrix4(inv).x)||1;
  const rail=rails[s>0?1:0];
  side.set(s*.8,0,.6).transformDirection(frame);
  side.y=0;side.normalize();
  let push=0;
  for(const {p} of panels)for(let r=12;r<=40;r+=2)for(let c=16;c<=56;c+=2){
   pt.copy(p[r*57+c]).applyMatrix4(inv);
   const y=(pt.y-.5)*80,j=Math.floor(y);
   if(j<0||j>=63)continue;
   const wall=rail[j]+(rail[j+1]-rail[j])*(y-j);
   const depth=wall+.012-(s*pt.x*.8+pt.z*.6);
   push=Math.max(push,depth*S(-.08,.04,pt.z)*S(-.10,.04,s*pt.x)*S(14,32,c)*S(10,21,r));
  }
  return side.clone().multiplyScalar(.145*Math.tanh(push/.145));
 }
 return {update,pressure};
}
function finish115(silk,panels){
 const V=THREE.Vector3,S=smooth26,W=57,N=W*41,lo=14,hi=52;
 const arc=new Float64Array(W),a=new V(),b=new V(),d=new V(),u=new V(),normal=new V();
 const data=panels.map((panel,f)=>{
  const rest=silk[f].source.attributes.position,cut=new Float64Array(N);
  const at=i=>new V().fromBufferAttribute(rest,i);
  const k=25*W+36;
  const sign=Math.sign(at(k+1).sub(at(k-1)).cross(at(k+W).sub(at(k-W))).dot(at(k+N).sub(at(k))));
  for(let i=0;i<N;i++)if(i%W>lo)cut[i]=cut[i-1]+at(i).distanceTo(at(i-1));
  const depth=new Float64Array(W);
  for(let c=lo;c<W;c++)for(let r=11;r<=40;r++)depth[c]+=at(r*W+c).distanceTo(at((r-1)*W+c));
  return {panel,cut,sign,depth};
 });
 for(let i=40*W;i<N;i++)data[0].cut[i]=data[1].cut[i]=.5*(data[0].cut[i]+data[1].cut[i]);
 return (skirt,cloth)=>{
  for(const panel of panels)panel.read();
  if(skirt){
   // Release the collapsed portion of the hanging span along the grid pull.
   // Share the translation across both faces and the five facing columns.
   const [l,h]=panels.map(q=>q.p);
   const pull=cloth.drop(new V()).normalize();
   const release=new Float64Array(W);
   for(let c=lo;c<=hi;c++){
    const i=10*W+c,j=40*W+c;
    a.lerpVectors(l[j],h[j],.5).sub(b.lerpVectors(l[i],h[i],.5));
    const rest=.5*(data[0].depth[c]+data[1].depth[c]);
    const slack=Math.max(0,rest*.94-a.length());
    release[c]=slack*S(14,36,c);
   }
   for(let c=lo+1;c<W;c++){
    let length=0;
    for(let k=-6;k<=6;k++)length+=(7-Math.abs(k))*release[Math.max(lo,Math.min(hi,Math.min(hi,c)+k))];
    for(let r=11;r<=40;r++){
     const scale=(r-10)/30*length/49;
     l[r*W+c].addScaledVector(pull,scale);
     h[r*W+c].addScaledVector(pull,scale);
    }
   }
  }
  const shift=skirt?skirt.pressure(panels):new V();
  for(const {panel,cut,sign} of data){
   const {p,base,refs,position}=panel;
   for(let r=11;r<=40;r++){
    const start=r*W;
    for(let c=lo+1;c<W;c++)p[start+c].addScaledVector(shift,S(11,29,c)*S(10,32,r));
    // Re-space along the loaded arc, preserving both endpoints.
    for(let c=lo+1;c<=hi;c++)arc[c]=arc[c-1]+p[start+c].distanceTo(p[start+c-1]);
    const scale=arc[hi]/cut[start+hi];
    for(let c=lo+1;c<=hi;c++)panel.path[c].copy(p[start+c]);
    panel.path[lo].copy(p[start+lo]);
    for(let c=lo+1,j=lo+1;c<hi;c++){
     const goal=cut[start+c]*scale;
     while(j<hi&&arc[j]<goal)j++;
     const t=(goal-arc[j-1])/Math.max(1e-10,arc[j]-arc[j-1]);
     p[start+c].lerp(a.lerpVectors(panel.path[j-1],panel.path[j],t),.7*S(10,19,r));
    }
   }
   for(let r=11;r<=40;r++)for(let c=lo+1;c<W;c++){
    const i=r*W+c;
    d.subVectors(p[i],base[i]);
    for(const j of [i,i+N]){
     u.copy(d);
     if(j>=N&&r<40&&c<52){
      a.fromBufferAttribute(position,j).applyMatrix4(refs[j].m);
      b.subVectors(a,base[i]);
      const thickness=b.length();
      normal.subVectors(p[i+1],p[i-1]).cross(u.subVectors(p[i+W],p[i-W]));
      if(normal.lengthSq()>1e-16){
       normal.setLength(sign*thickness);
       b.lerp(normal,S(14,21,c)*(1-S(47,52,c))*S(10,16,r)*(1-S(37,40,r))).setLength(thickness);
      }
      u.subVectors(p[i],a).add(b);
     }
     u.applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+u.x,position.getY(j)+u.y,position.getZ(j)+u.z);
    }
   }
  }
 };
}
