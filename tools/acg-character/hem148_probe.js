 const clips=[...asset.actualClips];
 const summary={};
 for(const name of ['chr_run','chr_walk','chr_climb_move','chr_interact_pickup','chr_mine_pick','chr_idle']){
  const [id,c]=clips.find(([,c])=>c.name===name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const n=Math.round(c.duration*30);
  summary[name]=0;
  for(let j=0;j<n;j++){
   const phase=(j+n)%n,t=phase*c.duration/n;
   const hold=j>=n;
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,hold?0:t));
   window.freeze=phase!==0;
   v.clone.updateMatrixWorld(true);window.fitFrame(v,hold?(j-n)/30:t);v.clone.updateMatrixWorld(true);
   window.freeze=true;
   if(j<0)continue;


   if(j===0||j===Math.floor(n/2)||j===8)pictures[name+j]=['hip','sideHem','rearHem'].map(shot);
   const root=surface(),hits=[],attachments=[],panels=[];
   let waist=0,pinned=0;
   for(const {mesh:m} of v.meshes){
    if(!m.visible||!m.isSkinnedMesh||!['Red skirt','Over skirt','Apron'].includes(m.userData.studyPart))continue;
    const h=inspect(root,{mesh:m,geo:m.geometry});
    const panel=m.userData.studyPart!=='Apron';
    if(h.length)(panel?hits:attachments).push([m.name,h.length,...h[0]]);
    if(!panel)continue;
    const p=m.geometry.attributes.position;
    const rest=asset.model.getObjectByName(m.name)?.geometry?.attributes.position;
    if(!rest||rest.count!==p.count||rest===p)throw Error('Missing source '+m.name);
    for(let i=0;i<p.count;i++)if(rest.getY(i)>=1.071){
     pinned++;
     waist=Math.max(waist,Math.hypot(p.getX(i)-rest.getX(i),p.getY(i)-rest.getY(i),p.getZ(i)-rest.getZ(i)));
    }
    if(p.count===570){
     const row=[];
     for(let i=7;i<285;i+=15)row.push(...m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).toArray());
     panels.push([m.name,row]);
    }
   }
   if(!pinned||!panels.length)throw Error('No skirt anchors');
   results.push({name,j,hits,attachments,waist,pinned,panels});
   summary[name]+=hits.reduce((s,h)=>s+h[1],0);
  }
 }
 return {summary,pictures,results};
})()
