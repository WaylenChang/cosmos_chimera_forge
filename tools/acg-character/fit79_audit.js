
  const times=index===92?[0]:index===120?[0,8/22,9/22,10/22,.75]:[.24,.4,.55,.72];
  for(const t of times){
   const states=[],record={t};
   for(const mode of (index===92?['off','on','off','on']:['on'])){
    selectLayer('dressed');asset.outfit.set('pack',mode==='on'?style:'off');applyVisibility();
    pose(D*t);
    const points=[],cloth=[];
    v.clone.traverseVisible(m=>{
     if(!m.isSkinnedMesh||!m.geometry.drawRange.count)return;
     const n=m.userData.name||m.name;
     if(/^(Shoulder harness|Shoulder strap)/.test(n))points.push(m.geometry.attributes.position.array.slice());
     if(/^(Kosode|Lapel|Hood|Jersey|Underlayer|Blouse|Windbreaker|Inner|Collar return)/.test(n)||m.parent?.userData?.name==='Sailor lapel')cloth.push(m.geometry.attributes.position.array.slice());
    });
    if(points.length!==(mode==='on'?2:0)||!cloth.length)throw Error('Mount');
    if(states.length>=2){
     let peak=0;
     for(const [i,p] of points.concat(cloth).entries()){
      const prior=states[states.length-2][i];
      if(p.length!==prior.length)throw Error('Topology');
      for(let j=0;j<p.length;j++)peak=Math.max(peak,Math.abs(p[j]-prior[j]));
     }
     record[mode]=1000*peak;
    }
    if(states.length===2)record.recovered=points.length===0;
    states.push(points.concat(cloth));
   }
   const {results,contact}=scan35();
   fit.push({...record,results,contact});
   for(const k of index===92?['straight','angle','left','profileR','behind','high','neck77','nape77']:['angle','neck77','nape77'])tex.push(shot(k));
  }
  return {fit,tex,role,style,index,clip:c.name};
 };
})();
