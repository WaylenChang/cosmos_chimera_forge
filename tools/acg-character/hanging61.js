 // Keep rigid sets together. Blend displacement out at sewn or hooked ends.
 function place61(m,edit){
  const src=m.geometry,g=src.clone(),p=g.attributes.position,v=new V();
  for(let i=0;i<p.count;i++){
   v.fromBufferAttribute(p,i);edit(v);p.setXYZ(i,v.x,v.y,v.z);
  }
  g.computeVertexNormals();g.computeBoundingSphere();m.geometry=g;
  cleanup.push(()=>{if(m.geometry===g)m.geometry=src;g.dispose()});
 }
 for(const m of meshes){
  if(!m.isSkinnedMesh)continue;
  const n=name(m),base=n.split('.')[0],slot=m.userData.wardrobeSlot,S=smooth26;
  if(role==='amemori_sumiha'){
   if(slot==='ear'&&['Braided drop','Tip'].includes(base))
    place61(m,v=>{
     // Pivot the complete drop about the stud, preserving bead spacing.
     const y=v.y-1.475,z=v.z-.017,a=.61;
     v.y=1.475+y*Math.cos(a)+z*Math.sin(a);
     v.z=.017+z*Math.cos(a)-y*Math.sin(a);
    });
   if(slot==='bottoms'&&['Game strap','Game strap cord','Pocket game ivory','Pocket game shell','Key','D pad','Screen','Tab'].includes(base))
    place61(m,v=>{v.z+=.022*(1-S(.932,1.04,v.y))});
   if(slot==='pack'&&['Lantern','Dapple','Holder'].includes(base))
    place61(m,v=>{
     const w=base==='Holder'?1-S(1.104,1.172,v.y):1;
     v.z-=.078*w;v.x+=Math.sign(v.x)*.014*w;
    });
   if(slot==='bottoms'&&['Hip pocket','Pocket binding','Pocket flap'].includes(base))
    place61(m,v=>{v.x-=.013});
   if(slot==='middle'&&['Fringe','Silk gleam','Tassel cord','Ferrule'].includes(base))
    place61(m,v=>{v.z+=.016*(1-S(1.082,1.132,v.y))});
   if(n==='Prayer slip')place61(m,v=>{v.z+=.018*(1-S(.925,1.074,v.y))});
  }
  if(role==='roen'){
   if(slot==='outer'&&base==='Headband')place61(m,v=>{
    const front=S(-.035,.083,v.z);
    v.x*=1+.16*(1-front);
    v.z-=.043*(1-front);
    v.y+=.014*(1-front);
   });
   if(n==='Tool loop')place61(m,v=>{
    const w=1-S(.966,1.012,v.y);v.x+=.013*w;v.z+=.012*w;
   });
   if(slot==='pack'&&['Lanyard','Puzzle','Tile'].includes(base))place61(m,v=>{
    v.z-=.023*(base==='Lanyard'?1-S(1.08,1.165,v.y):1);
   });
  }
  if(role==='yeh_chengxi'){
   if(slot==='bottoms'&&['Map wallet','Map flap','Map keeper','Map tape','Press stud','Pouch mount'].includes(base))
    place61(m,v=>{v.x-=base==='Pouch mount' ? .012:.025});
   if(slot==='bottoms'&&['Case','Dial','Compass rose','Needle','Pivot','Wind rose','Bezel','Bail'].includes(base))
    place61(m,v=>{v.z+=.015*(base==='Bail'?1-S(.895,.913,v.y):1)});
   if(slot==='pack'&&['Netting','Satchel','Crystal','Refraction','Snap hook'].includes(base))
    place61(m,v=>{
     const w=base==='Snap hook'?1-S(1.058,1.12,v.y):1;
     v.x+=.028*w;v.z+=.023*w;
    });
   if(slot==='pack'&&['Tool roll','Tie.002','Tie.003'].includes(n))
    place61(m,v=>{v.x-=.019;v.z+=.083});
  }
 }
