  const modes=index===92?['body','middle','inner','outer','dressed','bind']:['dressed'];
  for(const mode of modes){
   for(const [slot,x] of defaults)asset.outfit.set(slot,x);
   selectLayer(mode==='body'?'body':'dressed');
   asset.outfit.set('pack','off');
   if(['middle','inner','outer'].includes(mode))for(const slot of ['inner','middle','outer']){
    if(defaults.has(slot))asset.outfit.set(slot,(rain ? slot==='middle' : slot===mode)?style:'off');
   }
   if(rain&&mode==='inner')asset.outfit.set('bottoms','off');
   applyVisibility();
   const shots=index===92?[0]:[0,.25,.5,.75];
   for(const time of shots){
    pose(time*D);
    if(mode==='bind'){
     v.mixer.stopAllAction();
     body.skeleton.pose();
     v.clone.updateMatrixWorld(true);
    }
    const hidden=[];
    if(rain&&mode==='inner'){
     // Restore arms masked by the shared sleeve slot for this lining-only cutaway.
     asset.outfit.set('middle','off');
     window.fitCoverage(body,true,false);
     asset.outfit.set('middle',style);
    }
    if(rain&&['inner','outer'].includes(mode)){
     for(const {mesh:m} of v.meshes){
      if(!m.visible||m.userData.wardrobeSlot!=='middle')continue;
      const n=m.userData.name||m.name;
      if((n==='Inner')!==(mode==='inner')){hidden.push(m);m.visible=false}
     }
    }
    const seen=[];
    v.clone.traverseVisible(m=>{if(m.isMesh&&m.geometry.drawRange.count)seen.push(m.userData.name||m.name)});
    const start=tex.length;
    if(asset.outfit.get('pack')!=='off')throw Error('Pack enabled');
    const parts=[];
    if(mode==='dressed'&&index===92)v.clone.traverseVisible(m=>{
      if(!m.isSkinnedMesh||!m.geometry.drawRange.count)return;
      const g=m.geometry,p=g.attributes.position;
      g.computeBoundingBox();
      const box=g.boundingBox;
      if(box.max.y<.91||box.min.y>1.44)return;
      parts.push([m.userData.wardrobeSlot,m.userData.name||m.name,p.count,...[...box.min.toArray(),...box.max.toArray()].map(x=>Math.round(x*1000))]);
    });
    const get=n=>v.meshes.map(q=>q.mesh).find(m=>m.visible&&(m.userData.name||m.name)===n);
    const roen=role==='roen',a=get(roen?'Collar':'Underlayer'),b=get(roen?'Jersey':'Elastic');
    let gap=null;
    if(a&&b){
     gap=0;
     const at=(m,i)=>m.boneTransform(i,new V().fromBufferAttribute(m.geometry.attributes.position,i)).applyMatrix4(m.matrixWorld);
     for(let j=0;j<(roen?48:40);j++)gap=Math.max(gap,at(a,(roen?288:480)+j).distanceTo(at(b,(roen?96:0)+j)));
     if(!(gap<1e-5))throw Error('Seam drift '+gap);
    }
    for(const k of index===92?['straight','angle','left','profileR','behind','high','neck77','nape77']:['angle'])tex.push(shot(k));
    let widths=[];
    const shirt=get('Blouse'),band=get('Selvedge');
    if(shirt){
     if(!band||band.geometry.attributes.position!==shirt.geometry.attributes.position)throw Error('Detached trim');
     const point=i=>shirt.boneTransform(i,new V().fromBufferAttribute(shirt.geometry.attributes.position,i)).applyMatrix4(shirt.matrixWorld);
     widths=[10,16,18,21].map(r=>1000*point(96*r+1).distanceTo(point(96*r+95)));
     if(!widths.every(w=>w>0&&Number.isFinite(w)))throw Error('Collapsed front');
    }
    for(const m of hidden)m.visible=true;
    fit.push({parts,mode,time,start,gap,widths,seen,outfit:Object.fromEntries(asset.outfit),skin:body.geometry.drawRange.count});
   }
  }
  return {fit,tex,role,style,index,clip:c.name};
 };
})();
