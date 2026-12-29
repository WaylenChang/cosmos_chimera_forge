// Build the front support from current pleats after leg fitting. Live gait
// has a coupled skirt pass and retains its existing contact order.
function pleats115(view){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26;
 const frame=new M(),inv=new M(),forward=new V(),pt=new V();
 const field=new Float32Array(64*64);
 const pleats=view.meshes.map(q=>q.mesh).filter(m=>(m.userData.name||m.name).startsWith('Knife pleat'));
 function update(){
  field.fill(-1);
  for(const m of pleats){
   if(!m.visible)continue;
   const sk=m.skeleton,k=sk.bones.findIndex(b=>b.name==='Hips');
   frame.multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
   inv.copy(frame).invert();
   forward.set(0,0,1).transformDirection(frame);
   forward.y=0;forward.normalize();
   const p=m.geometry.attributes.position;
   for(let i=0;i<p.count;i+=2){
    m.boneTransform(i,pt.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(inv);
    if(pt.z<0)continue;
    const x=32+pt.x*80,y=(pt.y-.5)*80;
    for(let j=Math.max(0,Math.ceil(y-2));j<=Math.min(63,y+2);j++)
     for(let k=Math.max(0,Math.ceil(x-2));k<=Math.min(63,x+2);k++){
      const n=j*64+k;
      field[n]=Math.max(field[n],pt.z-.003*((j-y)**2+(k-x)**2));
     }
   }
  }
 }
 function pressure(panels){
  let push=0;
  for(const {p} of panels)for(let r=14;r<=40;r+=2)for(let c=18;c<=56;c+=2){
   pt.copy(p[r*57+c]).applyMatrix4(inv);
   const x=32+pt.x*80,y=(pt.y-.5)*80;
   if(x<=0||x>=63||y<=0||y>=63)continue;
   const a=Math.floor(x),b=Math.floor(y),n=b*64+a,u=x-a,v=y-b;
   const z=(field[n]*(1-u)+u*field[n+1])*(1-v)+(field[n+64]*(1-u)+u*field[n+65])*v;
   push=Math.max(push,(z+.012-pt.z)*S(-.02,.06,pt.z)*S(16,32,c)*S(10,23,r));
  }
  return forward.clone().multiplyScalar(.115*Math.tanh(push/.115));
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
  return {panel,cut,sign};
 });
 for(let i=40*W;i<N;i++)data[0].cut[i]=data[1].cut[i]=.5*(data[0].cut[i]+data[1].cut[i]);
 return skirt=>{
  for(const panel of panels)panel.read();
  const shift=skirt?skirt.pressure(panels):new V();
  for(const {panel,cut,sign} of data){
   const {p,base,refs,position}=panel;
   for(let r=11;r<=40;r++){
    const start=r*W;
    for(let c=lo+1;c<W;c++)p[start+c].addScaledVector(shift,S(12,36,c)*S(10,32,r));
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
