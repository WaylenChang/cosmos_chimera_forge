  // Additional wearables use the Drive action map. The saddle belongs to the
  // mount and follows a level seat frame, independent of the rider's chest.
  const accessoryMap={
   swim_idle:['DivingMask'],swim_move:['DivingMask'],
   dive_idle:['DivingMask','DivingRebreather'],dive_move:['DivingMask','DivingRebreather'],
   mount_idle:['MountSaddle'],mount_run:['MountSaddle'],glide:['GliderWing'],
   weapon_draw:['WeaponScabbard'],weapon_sheathe:['WeaponScabbard'],
   climb_idle:['ClimbingRopeCoil'],climb_move:['ClimbingRopeCoil'],
   command_attack:['OverloadBracer'],command_recall:['OverloadBracer'],
   command_point:['OverloadBracer'],command_overload:['OverloadBracer']
  };
  function accessories(v,id,save){
   const list=prop.value==='auto'&&['body','dressed'].includes(state.layer)&&accessoryMap[id];
   if(v.aux418&&(!list||id!==v.aux418.name)){
    v.scene.remove(v.aux418);v.aux418=null;
   }
   if(!list)return;
   const mount=/^mount_/.test(id),glide=id==='glide';
   if(!v.aux418){
    const root=v.aux418=new THREE.Group();root.name=id;
    for(const key of list){
     const model=load(key);model.name=key;root.add(model);
    }
    if(mount||glide)for(const side of ['Right','Left']){
     const handle=new THREE.Group();handle.name=side;root.add(handle);
     const radius=glide?.01521:.012;
     bar(handle,new V(0,-.06,0),new V(0,.06,0),radius,0x6f3929,'binding');
     for(const dir of [-1,1]){
      bar(root,new V(),up.clone(),.0045,0xa47741,side+dir);
     }
    }
    v.scene.add(root);
   }
   const root=v.aux418;
   const pos=name=>point(v.bones.get(name));
   function worn(key,bone,x,y,z){
    const m=root.getObjectByName(key);if(!m)return;
    const b=v.bones.get(bone),sk=v.knees?.mesh?.skeleton;
    if(!sk)return;
    const rest=sk.boneInverses[sk.bones.indexOf(b)];
    const world=new THREE.Matrix4().multiplyMatrices(b.matrixWorld,rest);
    m.position.set(x,y,z).applyMatrix4(world);
    m.quaternion.setFromRotationMatrix(new THREE.Matrix4().extractRotation(world));
    return m;
   }
   worn('DivingMask','Head',0,1.512,.105)?.scale.set(1.11,1,1.16);
   worn('DivingRebreather','UpperChest',0,1.157,-.306)?.scale.set(.89,.91,.91);
   worn('ClimbingRopeCoil','UpperChest',.105,1.081,-.275)?.rotateY(Math.PI);
   if(id.startsWith('command_')){
    const m=root.getObjectByName('OverloadBracer');
    const wrist=pos('RightHand'),elbow=pos('RightLowerArm');
    m.position.copy(wrist).lerp(elbow,.44);
    m.quaternion.setFromUnitVectors(up,wrist.clone().sub(elbow).normalize());
    m.scale.set(.9,.67,.9);
   }
   if(!mount&&!glide)return;
   const gear=root.children[0];
   if(mount)gear.position.copy(pos('Hips')).add(new V(0,-.108,.01));
   else{
    gear.position.copy(pos('Head')).add(new V(0,.327,.111));
    gear.scale.set(1.32,1,1.16);
   }
   for(const [i,side] of ['Right','Left'].entries()){
    const hand=v.bones.get(side+'Hand'),data=profiles[side][glide?30:24],s=i?1:-1;
    const handle=root.getObjectByName(side);
    const q=rot(hand),p=point(hand);
    handle.position.copy(p).add(new V().fromArray(data.position).applyQuaternion(q));
    handle.quaternion.copy(q).multiply(new Q().fromArray(data.quaternion));
    for(const [key,value] of Object.entries(data.bones)){
     const b=v.bones.get(key);save(b);b.quaternion.fromArray(value);
    }
    for(const dir of [-1,1]){
     const line=root.getObjectByName(side+dir);
     const a=new V(0,.06*dir,0).applyQuaternion(handle.quaternion).add(handle.position);
     const b=gear.position.clone().add(glide?new V(s*(.47+.173*dir),.098,-.112):new V(s*.06,.09,.157+.017*dir));
     line.position.copy(a).lerp(b,.5);line.scale.y=a.distanceTo(b);
     line.quaternion.setFromUnitVectors(up,b.sub(a).normalize());
    }
   }
   v.clone.updateMatrixWorld(true);
  }
