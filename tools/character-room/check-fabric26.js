(async()=>{
 window.freeze=true;
 $('studioProp').value='off';
 $('wardrobeTools').querySelectorAll('button')[1].click();
 selectLayer('dressed');
 const v=views[0],results=[];
 for(const style of ['original','alternate']){
  for(const [slot,val] of asset.outfit)if(val!=='off')asset.outfit.set(slot,style);
  asset.outfit.set('pack','original');applyVisibility();
  for(const clip of ['idle','walk','run','getup','trap_place']){
   const [id,c]=[...asset.actualClips].find(([id,c])=>c.name==='chr_'+clip);
   v.mixer.stopAllAction();v.clip=c;v.id=id;
   const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
   action.clampWhenFinished=true;action.reset().play();
   function pose(t){
    action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
    v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
   }
   const travel={},peak={},frames=Math.min(60,Math.floor(c.duration*30));
   let cuff=0,drift=0;
   for(let j=0;j<=frames;j++){
    pose(j/30);
    const state=v.fabric26;
    for(const [key,s] of state.streams){
     const size=s.offset.length()*1000;
     if(!Number.isFinite(size))throw Error('Invalid '+key);
     peak[key]=Math.max(peak[key]||0,size);
    }
    for(const p of state.parts){
     if(p.mesh.geometry!==p.geo)throw Error('Detached '+p.mesh.name);
     if(!p.mesh.visible)continue;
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
       rest.y+=len;
       const target=rest.applyMatrix4(state.streams.get(p.key).frame).addScaledVector(state.streams.get(p.key).down,len);
       for(let k=0;k<3;k++)point.addScaledVector(new THREE.Vector3().fromBufferAttribute(p.geo.morphAttributes.position[k],i),p.mesh.morphTargetInfluences[k]); const actual=new THREE.Vector3();for(let k=0;k<4;k++){const idx=p.geo.attributes.skinIndex.array[4*i+k],sk=p.mesh.skeleton;actual.addScaledVector(point.clone().applyMatrix4(sk.boneInverses[idx]).applyMatrix4(sk.bones[idx].matrixWorld),p.geo.attributes.skinWeight.array[4*i+k]);}
       cuff=Math.max(cuff,actual.distanceTo(target)*1000);
      }
     }
    }
   }
   const read=()=>[...v.fabric26.streams.values()].map(s=>s.offset.clone());
   const end=read();pose(frames/30);drift=Math.max(...read().map((p,i)=>p.distanceTo(end[i])));
   pose(0);const reset=Math.max(...read().map(p=>p.length()));
   if(drift||reset)throw Error('Pause/rewind');
   results.push({style,clip,frames:frames+1,peak,travel,cuff,drift,reset});
  }
 }
 return results;
})()

