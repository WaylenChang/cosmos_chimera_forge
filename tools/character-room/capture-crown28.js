(async()=>{
 const tick=()=>new Promise(r=>requestAnimationFrame(r));
 window.freeze=true;$('studioProp').value='off';$('wardrobeTools').querySelectorAll('button')[1].click();
 const V=THREE.Vector3;
 window.shoot=async tag=>{
  const low=tag.startsWith('low'),clip=tag==='lowRun'?'run':'idle';
  const c=$('clipSelect');c.value=[...asset.actualClips.keys()].find(x=>x.endsWith(':chr_'+clip));c.dispatchEvent(new Event('change'));
  await tick();await tick();selectLayer('dressed');$('wardrobeTools').querySelectorAll('button')[1].click();
  for(const [slot,val] of asset.outfit)if(val!=='off')asset.outfit.set(slot,tag==='lowAlt'?'alternate':'original');
  asset.outfit.set('pack','off');if(!low&&tag!=='hat')asset.outfit.set('hat','off');
  applyVisibility();yaw=0;pitch=0;clock=clip==='idle'?.3:.25;
  await tick();await tick();await tick();
  const v=views[0],cam=v.camera.clone(),body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
  const sk=body.skeleton,i=sk.bones.findIndex(b=>b.name===(low?'Hips':'Head'));
  const frame=new THREE.Matrix4().multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
  const center=new V(0,low?.891:1.554,0).applyMatrix4(frame);
  const dir=new V(...({front:[0,0,1],quarter:[.8,.05,1],side:[1,0,0],back:[0,0,-1],high:[.5,1,.6],top:[0,1,.001],hat:[.3,.35,1],low:[.35,-1,.39],lowAlt:[.35,-1,.39],lowBack:[-.3,-1,-.46],lowRun:[.35,-1,.39]})[tag]).transformDirection(frame);
  cam.position.copy(center).addScaledVector(dir,low?1.2:1);
  cam.up.set(0,tag==='top'?0:1,tag==='top'?-1:0).transformDirection(frame);
  cam.lookAt(center);cam.aspect=1;cam.fov=low?40:29;cam.near=.03;cam.zoom=1;cam.updateProjectionMatrix();
  const old=renderer.getViewport(new THREE.Vector4()),test=renderer.getScissorTest(),size=renderer.getSize(new THREE.Vector2());
  const n=Math.min(size.x,size.y,610);
  renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);renderer.render(v.scene,cam);
  const canvas=document.createElement('canvas');canvas.width=canvas.height=450;
  const w=n*renderer.getPixelRatio(),dom=renderer.domElement;
  canvas.getContext('2d').drawImage(dom,0,dom.height-w,w,w,0,0,450,450);
  renderer.setViewport(old);renderer.setScissorTest(test);
  return {tag,clip,clock,dir:dir.toArray(),outfit:[...asset.outfit],body:body.geometry.drawRange.count,visible:v.meshes.filter(e=>e.mesh.visible).map(e=>e.mesh.name),jpg:canvas.toDataURL('image/jpeg',.96)};
 };
})()
