// Horizontal support planes from the dressed skirt. Rebuild after leg fitting.
function skirt125(view){
 const V=THREE.Vector3,pt=new V(),K=32,H=80;
 const planes=Array.from({length:K},(_,i)=>{
  const a=i*2*Math.PI/K;
  return {x:Math.cos(a),z:Math.sin(a),h:new Float32Array(H)};
 });
 const meshes=view.meshes.map(q=>q.mesh).filter(m=>(m.userData.name||m.name).startsWith('Knife pleat'));
 function update(){
  for(const {h} of planes)h.fill(-100);
  for(const m of meshes)if(m.visible){
   const p=m.geometry.attributes.position;
   for(let i=0;i<p.count;i+=2){
    m.boneTransform(i,pt.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
    const y=pt.y*50-10;
    for(const {x,z,h} of planes){
     const d=x*pt.x+z*pt.z;
     for(let k=Math.max(0,Math.ceil(y-2));k<=Math.min(H-1,y+2);k++)
      h[k]=Math.max(h[k],d-.004*(y-k)**2);
    }
   }
  }
  // Extend the last occupied slice with a sloping boundary.
  for(const {h} of planes){
   for(let k=1;k<H;k++)h[k]=Math.max(h[k],h[k-1]-.027);
   for(let k=H-2;k>=0;k--)h[k]=Math.max(h[k],h[k+1]-.027);
  }
 }
 function contact(p,d){
  const y=p.y*50-10,k=Math.floor(y);
  d.set(0,0,0);
  if(k<0||k>=H-1)return;
  let sum=0,min=Infinity;
  for(const {x,z,h} of planes){
   const gap=h[k]+(h[k+1]-h[k])*(y-k)+.012-x*p.x-z*p.z;
   if(gap<=0){d.set(0,0,0);return}
   min=Math.min(gap,min);
   const w=Math.exp(-gap/.035);
   sum+=w;d.x+=w*x;d.z+=w*z;
  }
  // Smooth the normal across facets. Opposing pressures cancel at the centre.
  if(sum)d.multiplyScalar(.023*Math.tanh(min/.025)*smooth26(0,.014,min)/sum);
 }
 return {update,contact};
}
function contact125(silk,panels){
 const V=THREE.Vector3,W=57,N=W*41,S=smooth26;
 const a=new V(),b=new V(),d=new V(),u=new V(),n=new V(),q=new V();
 const sign=silk.map(({source})=>{
  const at=i=>new V().fromBufferAttribute(source.attributes.position,i),i=25*W+36;
  return Math.sign(at(i+1).sub(at(i-1)).cross(at(i+W).sub(at(i-W))).dot(at(i+N).sub(at(i))));
 });
 // Filter only pressure, never the animated positions. Share samples
 // across the two faces and hold the facing rigid across its width.
 const field=()=>Array.from({length:N},()=>new V());
 const pressure=field(),tmp=field();
 return skirt=>{
  for(const panel of panels)panel.read();
  if(skirt){
   for(let r=10;r<=40;r++)for(let c=14;c<=52;c++){
    const i=r*W+c;
    skirt.contact(q.lerpVectors(panels[0].base[i],panels[1].base[i],.5),pressure[i]);
   }
   for(const horizontal of [true,false,true,false]){
    const [src,dst]=horizontal?[pressure,tmp]:[tmp,pressure];
    for(let r=10;r<=40;r++)for(let c=14;c<=52;c++){
     const v=dst[r*W+c].set(0,0,0);
     for(let j=-10;j<=10;j++){
      const k=horizontal?r*W+Math.max(14,Math.min(52,c+j)):Math.max(10,Math.min(40,r+j))*W+c;
      v.addScaledVector(src[k],(11-Math.abs(j))/121);
     }
    }
   }
  }
  for(const [f,{base,p,position,refs}] of panels.entries()){
   if(skirt)for(let r=11;r<=40;r++)for(let c=15;c<W;c++){
    p[r*W+c].addScaledVector(pressure[r*W+Math.min(52,c)],S(10,26,r)*S(14,34,c));
   }
   for(let r=11;r<=40;r++)for(let c=15;c<W;c++){
    const i=r*W+c;
    d.subVectors(p[i],base[i]);
    for(const j of [i,i+N]){
     u.copy(d);
     if(!skirt&&j!==i&&r<40&&c<52){
      a.fromBufferAttribute(position,j).applyMatrix4(refs[j].m).sub(base[i]);
      n.subVectors(p[i+1],p[i-1]).cross(b.subVectors(p[i+W],p[i-W]));
      if(n.lengthSq()>1e-16){
       n.setLength(sign[f]*a.length()); if(n.dot(a)<0)n.negate();
       b.copy(a).lerp(n,.45*S(14,19,c)*(1-S(48,52,c))*S(10,15,r)*(1-S(37,40,r)));
       if(b.lengthSq()>1e-16)u.add(b.setLength(a.length())).sub(a);
      }
     }
     u.applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+u.x,position.getY(j)+u.y,position.getZ(j)+u.z);
    }
   }
  }
 };
}
