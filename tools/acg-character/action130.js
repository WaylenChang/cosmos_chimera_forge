// Transport a contact patch as one field on both faces. Bend only at
// sub-panel scale. Never fit the whole span to a line or change the update clock.
function action127(silk,panels){
 const W=57,N=W*41,V=THREE.Vector3,S=smooth26;
 const sk=silk[0].mesh.skeleton,k=sk.bones.findIndex(b=>b.name==='Hips');
 if(k<0)throw Error('Missing hips');
 const frame=new THREE.Matrix4(),side=silk[0].key==='Left'?1:-1;
 const dir=new V(),pt=new V(),delta=new V(),local=new V(),bend=new V();
 const field=new Float64Array(N),tmp=new Float64Array(N);
 return (skirt,clip)=>{
  const pickup=clip==="chr_interact_pickup";
  for(const p of panels)p.read();
  frame.multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
  dir.set(side*(pickup?.74:1),0,pickup?.67:.24).transformDirection(frame);dir.y=0;dir.normalize();
  // Measure support in one outward direction, gated by the full envelope.
  for(let r=10;r<=40;r++)for(let c=14;c<=52;c++){
   const i=r*W+c;
   pt.lerpVectors(panels[0].base[i],panels[1].base[i],.5);
   const depth=skirt.depth(pt);
   // A deep fold can straddle multiple pleats. Avoid dragging its
   // entire return through a neighbouring pleat.
   field[i]=pickup?depth:depth*(1-.8*S(.032,.073,depth));
  }
  for(const h of [true,false,true,false]){
   const [a,b]=h?[field,tmp]:[tmp,field];
   for(let r=10;r<=40;r++)for(let c=14;c<=52;c++){
    let t=0;
    for(let j=-10;j<=10;j++){
     const i=h?r*W+Math.max(14,Math.min(52,c+j)):Math.max(10,Math.min(40,r+j))*W+c;
     t+=a[i]*(11-Math.abs(j));
    }
    b[r*W+c]=t/121;
   }
  }
  const mean=field.reduce((a,b)=>a+b,0)/(31*39);
  for(const {base,position,refs} of panels){
   for(let r=11;r<=40;r++)for(let c=15;c<W;c++){
    const i=r*W+c,w=S(10,24,r)*S(14,31,c);
    const depth=field[r*W+Math.min(c,52)];
    const push=pickup?w*depth:S(12,29,r)*S(14,34,c)*(.22*mean+.25*depth)*(1-.7*S(37,52,c));
    delta.copy(dir).multiplyScalar(push);
    if(c<52&&r<40){
     bend.addVectors(base[i-1],base[i+1]).add(base[i-W]).add(base[i+W]).multiplyScalar(.25).sub(base[i]);
     delta.addScaledVector(bend.clampLength(0,.003),.65*w*(1-S(48,52,c))*(1-S(37,40,r)));
    }
    for(const j of [i,i+N]){
     local.copy(delta).applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+local.x,position.getY(j)+local.y,position.getZ(j)+local.z);
    }
   }
  }
 };
}
