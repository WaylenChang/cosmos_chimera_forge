// Integrate each material station in world axes relative to the moving waist.
// Body translation is already in motion88. Preserve rotational inertia here.
// A critically damped spring with a held target has an exact finite-step update.
function follow150(){
 const history=new WeakMap(),toWorld=new THREE.Matrix3(),toLocal=new THREE.Matrix3();
 let dt,stamp=0,active=false;
 return {
  step(view,inv){
   active=['chr_walk','chr_run'].includes(view.clip?.name);
   dt=view.cloth86.elapsed;
   toLocal.setFromMatrix4(inv);toWorld.copy(toLocal).invert();
   stamp++;
  },
  begin(mesh,n){
   if(!active)return null;
   let state=history.get(mesh);
   if(!state){
    state={positions:new Float64Array(n*3),speeds:new Float64Array(n*3)};
    history.set(mesh,state);
   }
   state.reset=dt<0||state.stamp!==stamp-1;
   state.stamp=stamp;
   return state;
  },
  solve(state,i,q,y,lift){
   const drop=THREE.MathUtils.smoothstep(1.071-y,0,.26);
   if(!state||drop===0)return;
   const free=1-.88*THREE.MathUtils.smoothstep(lift,0,.048);
   const rate=60-36*drop*free,decay=Math.exp(-rate*dt);
   const p=state.positions,v=state.speeds;
   q.y-=1.071;
   q.applyMatrix3(toWorld);
   for(let j=0;j<3;j++){
    const k=i*3+j,target=q.getComponent(j);
    if(state.reset){p[k]=target;v[k]=0;continue}
    const error=p[k]-target,b=v[k]+rate*error;
    p[k]=target+(error+b*dt)*decay;
    v[k]=(v[k]-rate*b*dt)*decay;
    q.setComponent(j,target+drop*free*(j===1?.52:.68)*(p[k]-target));
   }
   q.applyMatrix3(toLocal);
   q.y+=1.071;
  }
 };
}
// Add a small allowance along the existing turned edge. Never separate
// stitched rows or move the arm-facing lining into the limb.
function sleeveLoft150(p){
 const W=57,N=41*W;
 for(let r=1;r<40;r++)for(let c=1;c<W;c++){
  const i=r*W+c,k=3*i,b=k+3*N,a=p.array;
  const dx=a[k]-a[b],dy=a[k+1]-a[b+1],dz=a[k+2]-a[b+2];
  const len=Math.hypot(dx,dy,dz);
  if(len<1e-6)continue;
  const scale=Math.min(4,.0011/len)*smooth26(4,14,c)*smooth26(5,14,r)*smooth26(0,4,40-r)
   *(.55+.45*smooth26(44,55,c));
  a[k]+=scale*dx;a[k+1]+=scale*dy;a[k+2]+=scale*dz;
 }
}
