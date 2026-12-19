(async()=>{
 window.freeze=true;
 $('studioProp').value='off';
 $('wardrobeTools').querySelectorAll('button')[1].click();
 selectLayer('dressed');
 const v=views[0],results=[];
 const body=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const rain=asset.model.userData.rainProfile==='amemori_sumiha';
 function coverageCheck(){
  if(!rain)return 0;
  const lining=body.lining28;
  if(!lining?.visible||lining.skeleton!==body.skeleton)throw Error('Missing lining');
  const g=body.geometry,orig=(g.fittingSource||g).kneeSource;
  const a=orig.index.array,p=orig.attributes.position;
  const ids=lining.geometry.index.array;
  let count=0;
  const covered=(x,y,z)=>{const h=(p.getY(x)+p.getY(y)+p.getY(z))/3;return h>.79&&h<.998};
  for(let i=0;i<a.length;i+=3){
   if(!covered(a[i],a[i+1],a[i+2]))continue;
   for(let j=0;j<3;j++)if(a[i+j]!==ids[count++])throw Error('Lining hole');
  }
  if(!count||ids.length!==count)throw Error('Lining length');
  for(let i=0;i<g.drawRange.count;i+=3){
   if(covered(g.index.array[i],g.index.array[i+1],g.index.array[i+2]))throw Error('Overlap');
  }
  return count/3;
 }
 if(rain){
  selectLayer('body');applyVisibility();
  if(body.lining28?.visible)throw Error('Lining in body mode');
  selectLayer('dressed');asset.outfit.set('bottoms','off');applyVisibility();
  if(body.lining28?.visible)throw Error('Lining without skirt');
  asset.outfit.set('bottoms','original');applyVisibility();
 }
 for(const style of ['original','alternate']){
  for(const [slot,val] of asset.outfit)if(val!=='off')asset.outfit.set(slot,style);
  asset.outfit.set('pack','original');applyVisibility();
  const faces=coverageCheck();
  for(const clip of ['idle','walk','run','getup','trap_place']){
   const [id,c]=[...asset.actualClips].find(([id,c])=>c.name==='chr_'+clip);
   v.mixer.stopAllAction();v.clip=c;v.id=id;
   const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
   action.clampWhenFinished=true;action.reset().play();
   function pose(t){
    action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
    v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   }
   const bend={},travel={},peak={},frames=Math.min(60,Math.floor(c.duration*30));
   let renderError=0,error=0,cuff=0,drift=0;
   for(let j=0;j<=frames;j++){
    pose(j/30);
    const state=v.fabric26;
    if(!v.crown28||rain&&!body.lining28.visible)throw Error('Overlay missing');
    for(const [key,s] of state.streams){
     const size=s.offset.length()*1000;
     if(!Number.isFinite(size))throw Error('Invalid '+key);
     peak[key]=Math.max(peak[key]||0,size);
    }
    for(const {key,cloth,grid,mesh} of state.tailor.chains){
     const pts=cloth.nodes;
     if(grid){
      const pos=grid.attributes.position;
      for(let k=0;k<pts.length;k++){
       const vertex=new THREE.Vector3().fromBufferAttribute(pos,7*k+3).applyMatrix4(mesh.matrixWorld);
       renderError=Math.max(renderError,vertex.distanceTo(pts[k])*1000);
      }
     }
     const chord=new THREE.Line3(pts[0],pts[pts.length-1]);
     const tmp=new THREE.Vector3();
     let length=0;
     for(let i=1;i<pts.length;i++){
      length+=pts[i].distanceTo(pts[i-1]);
      chord.closestPointToPoint(pts[i],true,tmp);
      bend[key]=Math.max(bend[key]||0,tmp.distanceTo(pts[i])*1000);
     }
     if(!Number.isFinite(length))throw Error(key);
     error=Math.max(error,Math.abs(length-cloth.length)*1000);
    }
    for(const p of state.parts){
     if(p.mesh.geometry!==p.geo)throw Error('Detached '+p.mesh.name);
     if(!p.mesh.visible||!p.geo.drawRange.count)continue;
     const pos=p.geo.attributes.position,base=p.source.attributes.position;
     if(!p.upper){
      for(let i=0;i<pos.count;i+=7){
       const dist=new THREE.Vector3().fromBufferAttribute(pos,i).distanceTo(new THREE.Vector3().fromBufferAttribute(base,i))*1000;
       if(!Number.isFinite(dist))throw Error(p.key);
       travel[p.key]=Math.max(travel[p.key]||0,dist);
      }
      continue;
     }
     for(let i=0;i<pos.count;i+=19){
      const point=new THREE.Vector3().fromBufferAttribute(pos,i);
      if(!Number.isFinite(point.length()))throw Error(p.mesh.name);
      if(p.mesh.name==='Cuff'||p.mesh.name==='Cuff001'){
       const rest=new THREE.Vector3().fromBufferAttribute(base,i),len=p.source.morphAttributes.position[0].getX(i);
       if(len>0)continue;
       const target=rest.applyMatrix4(state.streams.get(p.key).frame).addScaledVector(state.streams.get(p.key).down,len);
       for(let k=0;k<3;k++)point.addScaledVector(new THREE.Vector3().fromBufferAttribute(p.geo.morphAttributes.position[k],i),p.mesh.morphTargetInfluences[k]); const actual=new THREE.Vector3();for(let k=0;k<4;k++){const idx=p.geo.attributes.skinIndex.array[4*i+k],sk=p.mesh.skeleton;actual.addScaledVector(point.clone().applyMatrix4(sk.boneInverses[idx]).applyMatrix4(sk.bones[idx].matrixWorld),p.geo.attributes.skinWeight.array[4*i+k]);}
       cuff=Math.max(cuff,actual.distanceTo(target)*1000);
      }
     }
    }
   }
   const read=()=>[...v.fabric26.streams.values()].map(s=>s.offset.clone());
   const chains=()=>v.fabric26.tailor.chains.flatMap(q=>q.cloth.nodes.map(n=>n.clone()));const prior=chains();const end=read();pose(frames/30);drift=Math.max(...read().map((p,i)=>p.distanceTo(end[i])));
   drift=Math.max(drift,...chains().map((p,i)=>p.distanceTo(prior[i])));
   pose(0);const reset=Math.max(...read().map(p=>p.length()));
   if(drift>1e-6||reset||error>.01||!(renderError<.01)||!(cuff<.01))throw Error('Pause/rewind');
   results.push({style,faces,clip,frames:frames+1,peak,travel,bend,error,renderError,cuff,drift,reset});
  }
 }
 return results;
})()

