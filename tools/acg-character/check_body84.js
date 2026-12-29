// Refit a bind-space hierarchy to full skin vertices, including covered faces.
function checker(body,v){
 const g=body.geometry,s=body.skeleton,{skinIndex:k,skinWeight:w}=g.attributes;
 const X=v.knees.source.attributes.position.array;
 window.fitCoverage(body,false,false);
 const F=g.index.array.slice();applyVisibility();
 if(F.length!==295244*3)throw Error('Incomplete skin');
 if(!body.bindMatrix.equals(new THREE.Matrix4()))throw Error('Unexpected bind matrix');
 const P=new Float64Array(X.length),parts=new Map();
 function group(i){
  let b=i*4;for(let h=b+1;h<i*4+4;h++)if(w.array[h]>w.array[b])b=h;
  let name=s.bones[k.array[b]].name;
  if(!/^(Right|Left)/.test(name))return /Head|Neck/.test(name)?'Head':'Body';
  const side=name[0],part=name.replace(/^(Right|Left)/,'');
  return side+(/Arm|Leg|Foot/.test(part)?part:'Hand');
 }
 for(let t=0;t<F.length;t+=3){
  const key=group(F[t]);if(!parts.has(key))parts.set(key,[]);
  parts.get(key).push(t);
 }
 const nodes=[];
 function build(tris){
  let n={tris,l:null,r:null,x:0,y:0,z:0,X:0,Y:0,Z:0};
  if(tris.length>12){
   let ax=0,max=-1;
   for(let j=0;j<3;j++){
    let lo=Infinity,hi=-Infinity;
    for(const t of tris){const a=X[3*F[t]+j];lo=Math.min(lo,a);hi=Math.max(hi,a)}
    if(hi-lo>max){max=hi-lo;ax=j}
   }
   tris.sort((a,b)=>X[3*F[a]+ax]-X[3*F[b]+ax]);
   const mid=tris.length>>1;
   n.l=build(tris.slice(0,mid));n.r=build(tris.slice(mid));n.tris=null;
  }
  nodes.push(n);return n;
 }
 const roots=Array.from(parts,([name,t])=>[name,build(t)]).sort();
 const pairs=[];
 for(const [a,u] of roots)for(const [b,v] of roots){
  if(a>=b)continue;
  if(a==='Body'&&b==='Head')continue;
  if(a[0]===b[0]&&['HandLowerArm','LowerArmUpperArm','LowerLegUpperLeg','FootLowerLeg'].includes(a.slice(1)+b.slice(1)))continue;
  pairs.push([a+'-'+b,u,v]);
 }
 function refresh(){
  const p=body.geometry.attributes.position.array;
  s.update();const M=s.boneMatrices;
  for(let i=0,h=0;i<p.length;i+=3,h+=4){
   const x=p[i],y=p[i+1],z=p[i+2];let a=0,b=0,c=0;
   for(let j=h;j<h+4;j++){
    const t=w.array[j];if(!t)continue;const m=16*k.array[j];
    a+=t*(M[m]*x+M[m+4]*y+M[m+8]*z+M[m+12]);
    b+=t*(M[m+1]*x+M[m+5]*y+M[m+9]*z+M[m+13]);
    c+=t*(M[m+2]*x+M[m+6]*y+M[m+10]*z+M[m+14]);
   }
   P[i]=a;P[i+1]=b;P[i+2]=c;
  }
  for(const n of nodes){
   const a=n.l,b=n.r;
   if(a){
    n.x=Math.min(a.x,b.x);n.y=Math.min(a.y,b.y);n.z=Math.min(a.z,b.z);
    n.X=Math.max(a.X,b.X);n.Y=Math.max(a.Y,b.Y);n.Z=Math.max(a.Z,b.Z);
   }else{
    let x=Infinity,y=x,z=x,A=-x,B=A,C=A;
    for(const t of n.tris)for(let j=t;j<t+3;j++){
     const i=3*F[j];x=Math.min(x,P[i]);y=Math.min(y,P[i+1]);z=Math.min(z,P[i+2]);
     A=Math.max(A,P[i]);B=Math.max(B,P[i+1]);C=Math.max(C,P[i+2]);
    }
    n.x=x;n.y=y;n.z=z;n.X=A;n.Y=B;n.Z=C;
   }
  }
 }
 // Test all six edges against the opposite triangle. Coplanar contact is excluded.
 const V=THREE.Vector3,ray=new THREE.Ray(),a=new V(),b=new V(),c=new V(),end=new V(),pt=new V();
 function edges(i,j){
  a.fromArray(P,3*F[j]);b.fromArray(P,3*F[j+1]);c.fromArray(P,3*F[j+2]);
  for(let h=0;h<3;h++){
   ray.origin.fromArray(P,3*F[i+h]);end.fromArray(P,3*F[i+(h+1)%3]);
   ray.direction.subVectors(end,ray.origin);
   if(ray.intersectTriangle(a,b,c,false,pt)&&pt.distanceToSquared(ray.origin)<=ray.direction.lengthSq())return true;
  }
  return false;
 }
 let count,far,worst,hip,shoulder,local;
 function walk(a,b){
  if(a.x>b.X||a.X<b.x||a.y>b.Y||a.Y<b.y||a.z>b.Z||a.Z<b.z)return;
  if(a.l){walk(a.l,b);walk(a.r,b);return}
  if(b.l){walk(a,b.l);walk(a,b.r);return}
  for(const i of a.tris)for(const j of b.tris){
   const u=F[i],v=F[i+1],w=F[i+2],x=F[j],y=F[j+1],z=F[j+2];
   if(u===x||u===y||u===z||v===x||v===y||v===z||w===x||w===y||w===z)continue;
   // Classify only the immediate shared fold as local.
   const seam=hip ? X[u*3+1]<1.01 && X[x*3+1]>.70 :
     shoulder && Math.abs(X[x*3])<.213 && X[u*3+1]>1.235;
   let sep=false;
   for(let h=0;h<3;h++){
    if(Math.min(P[3*u+h],P[3*v+h],P[3*w+h])>Math.max(P[3*x+h],P[3*y+h],P[3*z+h])||
       Math.max(P[3*u+h],P[3*v+h],P[3*w+h])<Math.min(P[3*x+h],P[3*y+h],P[3*z+h])){sep=true;break}
   }
   if(!sep&&(edges(i,j)||edges(j,i))){
    if(seam){local++;continue}
    count++;
    const dist=Math.hypot(X[3*u]-X[3*x],X[3*u+1]-X[3*x+1],X[3*u+2]-X[3*x+2]);
    if(dist>far){far=dist;worst=[u,x]}
   }
  }
 }
 return ()=>{
  refresh();const hits={};
  for(const [key,a,b] of pairs){
   hip=/^Body-[LR]UpperLeg$/.test(key);
   shoulder=/^Body-[LR]UpperArm$/.test(key);
   count=far=local=0;walk(a,b);
   if(local)hits['joint:'+key]=[local];
   if(count)hits[key]=[count,Math.round(far*1000),worst];
  }
  return hits;
 };
}

;(()=>{
 window.freeze=true;
 const smooth=x=>THREE.MathUtils.smoothstep(x,0,1);
 // BODY_MOTION

 $('studioProp').value='off';
 if(state.layer!=='dressed')throw Error('Inspect the initial mount before changing layers');
 const v=views[0],V=THREE.Vector3,M=THREE.Matrix4;
 const role=asset.model.userData.rainProfile;
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const clips=[...asset.actualClips];
 window.catalog=clips.map(([id,c])=>[id,c.name,c.duration]);
 const test=checker(body,v);
 if(role!=='amemori_sumiha'||state.layer!=='dressed'||asset.outfit.get('pack')!=='original')throw Error('Unexpected outfit');
 window.audit=(index,samples,live)=>{

  applyVisibility();
  const [id,c]=clips[index],D=c.duration;
  if(!(D>0))throw Error(c.name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);

   if(live)window.fitFrame(v,t);
   else {apply40b(v,t,role);preserveKnees(v);shapeBends(v)}
   v.clone.updateMatrixWorld(true);
  }

  const rows=[],wrists=[];
  for(const phase of samples){
   pose(D*phase);
   rows.push(test());
   wrists.push(['LeftHand','RightHand'].map(name=>v.bones.get(name).getWorldPosition(new V()).toArray()));
  }
  return {index,id,D,samples,rows,wrists};
 };
})()
