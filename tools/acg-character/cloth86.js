// World-space residual modes on the fitted 82cpack cut. Keep simulation
// inputs independent of display corrections, the camera and strap visibility.
function cloth86(view){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26;
 const skin=view.meshes.find(({mesh})=>mesh.isSkinnedMesh).mesh.skeleton;
 const frames=new Map();
 function bone(name){
  if(!frames.has(name)){
   const i=skin.bones.findIndex(b=>b.name===name);
   if(i<0)throw Error('Missing cloth support '+name);
   frames.set(name,{i,m:new M()});
  }
  return frames.get(name).m;
 }
 const chest=bone('UpperChest'),hips=bone('Hips');
 const sides=[-1,1].map(sign=>{
  const side=sign>0?'Left':'Right';
  return {side,sign,leg:bone(side+'UpperLeg'),arm:bone(side+'UpperArm'),fore:bone(side+'LowerArm'),
   strap:bob85(53,.004),pleat:bob85(25,.029),outer:bob85(29,.021),
   elbow:bob85(31,.019),wrist:bob85(25,.028),load:new V()};
 });
 const p=new V(),a=new V(),b=new V(),axis=new V(),offset=new V(),inv=new THREE.Matrix3();
 let packed,style;
 const api={sides,enabled:true,
  advance(dt){
   for(const {i,m} of frames.values())m.multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]);
   const active=asset.outfit.get('pack')!=='off',cut=asset.outfit.get('middle');
   inv.setFromMatrix4(chest).invert();
   for(const h of sides){
    const k=h.sign;
    // Resolve the load in the tangent plane of the thorax. Normal
    // pressure and the crosswise tilt still come from the rail solve.
    p.set(k*.102,1.19,-.23).applyMatrix4(chest);
    axis.set(0,0,1).transformDirection(chest);
    h.strap.step(p,axis,!active||active!==packed?-1:dt);
    h.load.copy(h.strap.x).applyMatrix3(inv);
    for(const [mode,height] of [[h.pleat,.825],[h.outer,.865]]){
     a.set(k*.094,1.077,.006).applyMatrix4(hips);
     b.set(k*.123,height,.02).applyMatrix4(h.leg);
     p.set(k*.123,height,.02).applyMatrix4(hips).lerp(b,.58);
     axis.subVectors(p,a).normalize();
     mode.step(p,axis,dt);
    }
    // The sleeve is already gravity-draped. Resolve the additional
    // inertial bend perpendicular to its hanging direction.
    for(const [mode,m,x] of [[h.elbow,h.arm,.237],[h.wrist,h.fore,.393]]){
     p.set(k*x,1.27,0).applyMatrix4(m);
     axis.set(0,-1,0);
     mode.step(p,axis,style!==cut?-1:dt);
    }
   }
   packed=active;style=cut;
  },
  rail(x,j,pad){
   const t=pad?(j+20)/46:j/46;
   // Pin both ends. The shoulder pad and leather share one load field.
   return offset.copy(sides[x>0?1:0].load).multiplyScalar(api.enabled?Math.sin(Math.PI*Math.min(1,t))**2:0);
  },
  sleeve(pair,side,upper){
   if(!api.enabled)return;
   const h=sides[side>0?1:0];
   inv.setFromMatrix4(upper).invert();
   const rotation=new THREE.Quaternion(),root=new V(),point=new V();
   // Rotate each hanging strip about its mounted top. A common pivot
   // keeps the two faces and the lining together through the turn.
   for(let c=14;c<57;c++){
    const t=S(14,51,c),k=10*57+c;
    root.fromBufferAttribute(pair[0],k).lerp(point.fromBufferAttribute(pair[1],k),.5);
    axis.fromBufferAttribute(pair[0],k+30*57).sub(root);
    offset.lerpVectors(h.elbow.x,h.wrist.x,t).applyMatrix3(inv).multiplyScalar(.72*S(14,38,c));
    const radius=Math.max(.22,axis.length());
    if(axis.lengthSq()<1e-8)continue;
    axis.normalize();
    rotation.setFromUnitVectors(axis,point.copy(axis).addScaledVector(offset,1/radius).normalize());
    for(let row=11;row<=40;row++){
     const weight=S(10,21,row);
     for(const pos of pair)for(const layer of [0,2337]){
      const i=layer+57*row+c;
      p.fromBufferAttribute(pos,i);
      point.copy(p).sub(root).applyQuaternion(rotation).add(root);
      p.lerp(point,weight);pos.setXYZ(i,p.x,p.y,p.z);
     }
    }
   }
  },
  skirts(targets){
   if(!api.enabled)return;
   const transforms=new Map(),blend=new M(),outerFrame=new M();
   for(const t of targets){
    const {m,geo}=t,part=m.userData.studyPart;
    if(!m.visible||m.geometry!==geo||!['Red skirt','Over skirt'].includes(part))continue;
    const {position:pos,skinWeight:w,skinIndex:ids}=geo.attributes;
    const mode=part==='Red skirt'?'pleat':'outer';
    const rest=t.source.attributes.position,sk=m.skeleton;
    let bones=transforms.get(sk);
    if(!bones){bones=[];transforms.set(sk,bones)}
    outerFrame.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
    for(let i=0;i<pos.count;i++){
     const d=S(0,mode==='pleat'?.271:.229,1.071-rest.getY(i));
     if(!d)continue;
     offset.lerpVectors(sides[0][mode].x,sides[1][mode].x,S(-.103,.103,rest.getX(i))).multiplyScalar(d);
     const e=blend.elements;e.fill(0);
     for(let j=i*4;j<i*4+4;j++){
      const weight=w.array[j];if(!weight)continue;
      const k=ids.array[j],f=bones[k]??=new M().multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
      for(let l=0;l<16;l++)e[l]+=weight*f.elements[l];
     }
     inv.setFromMatrix4(blend.multiply(m.bindMatrix).premultiply(outerFrame));
     if(Math.abs(inv.determinant())<1e-8)throw Error('Singular pleat '+m.name);
     p.fromBufferAttribute(pos,i).add(offset.applyMatrix3(inv.invert()));
     pos.setXYZ(i,p.x,p.y,p.z);
    }
    t.dirty=true;pos.needsUpdate=true;geo.computeVertexNormals();
   }
  }
 };
 return api;
}
