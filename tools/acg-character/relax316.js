// Equalize contact rotations within a cut only when both walls improve.
// Each yarn still rotates rigidly around its own sewn point.
function relax316(s,spin,blocked){
 if(s.fabric.give||blocked(s))return;
 const {world:x,lining:y,pattern:q,innerCut:b,n,width:w}=s,V=THREE.Vector3;
 const d=new V(),e=new V(),a=new V(),h=new V(),g=new V(),z=new V();
 const ix=s.t.geo.index.array;
 function strain(){
  let peak=0;
  for(let r=0;r<n;r+=w){
   let u=0,v=0;
   for(let i=r+1;i<r+w;i++){
    u+=x[i].distanceTo(x[i-1])-q[i].distanceTo(q[i-1]);
    v+=y[i].distanceTo(y[i-1])-b[i].distanceTo(b[i-1]);
   }
   peak=Math.max(peak,u,v);
  }
  return peak;
 }
 const old=strain();
 if(old<.0001)return;
 function flags(){
  let reverse=0,opposed=0;
  for(let j=0;j<ix.length;j+=3){
   const i=ix[j],k=ix[j+1],l=ix[j+2];
   if(Math.max(i,k,l)>=n)continue;
   function signed(f,t){
    a.crossVectors(d.subVectors(f[k],f[i]),e.subVectors(f[l],f[i]));
    return a.dot(g.subVectors(t[i],f[i]).add(h.subVectors(t[k],f[k])).add(h.subVectors(t[l],f[l])));
   }
   if(signed(q,b)*signed(x,y)<0)reverse++;
   if(a.dot(z.crossVectors(d.subVectors(y[k],y[i]),e.subVectors(y[l],y[i])))<0)opposed++;
  }
  return [reverse,opposed];
 }
 const [rev,opp]=flags(),mean=new V();
 for(const u of spin)mean.add(u);
 mean.multiplyScalar(1/w);
 const X=x.map(p=>p.clone()),Y=y.map(p=>p.clone());
 const quat=v=>new THREE.Quaternion().setFromAxisAngle(d.copy(v).normalize(),v.length());
 for(const mix of [1,.75,.5,.25,.125]){
  for(let c=0;c<w;c++){
   const rot=quat(e.lerpVectors(spin[c],mean,mix)).multiply(quat(spin[c]).invert());
   for(let i=c;i<n;i+=w){
    x[i].subVectors(X[i],X[c]).applyQuaternion(rot).add(X[c]);
    y[i].subVectors(Y[i],X[c]).applyQuaternion(rot).add(X[c]);
   }
  }
  if(strain()>=old-.00001)continue;
  const [r,o]=flags();
  if(r<=rev&&o<=opp&&!blocked(s))return;
 }
 for(let i=0;i<n;i++){x[i].copy(X[i]);y[i].copy(Y[i]);}
}
