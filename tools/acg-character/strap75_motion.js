  const fit=[],tex=[],steps=Math.round(D*fps);
  const skeleton=body.skeleton,chestIndex=skeleton.bones.findIndex(b=>b.name==='UpperChest');
  const ribbons=[];
  v.clone.traverseVisible(m=>{
   if(m.isSkinnedMesh&&/^(Shoulder harness|Shoulder strap)/.test(m.userData.name||m.name))ribbons.push(m);
  });
  if(ribbons.length!==2)throw Error('Missing webbing');
  function tracks(){
   const chest=new M().multiplyMatrices(skeleton.bones[chestIndex].matrixWorld,skeleton.boneInverses[chestIndex]).invert();
   return ribbons.map(m=>{
    const p=m.geometry.attributes.position,w=role==='roen'?12:role==='yeh_chengxi'?20:7,rows=role==='amemori_sumiha'?61:p.count/w;
    const at=i=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(chest);
    const edges=role==='roen'?[3,9]:role==='yeh_chengxi'?[0,10]:[0,6];
    return Array.from({length:rows},(_,j)=>edges.map(k=>at(j*w+k).toArray().map(x=>Math.round(x*100000)/100)));
   });
  }
  for(let frame=0;frame<=steps;frame++){
   const time=frame*D/steps;
   pose(time);
   const sample=scan35();
   fit.push({frame,time,results:sample.results,tracks:tracks()});
   if([0,Math.floor(steps/4),Math.floor(steps/2),Math.floor(3*steps/4)].includes(frame))
    tex.push(shot('side'),shot('front'));
  }
  return {remount,fit,tex,role,style,index,clip:c.name,D,steps};
 };
})();
