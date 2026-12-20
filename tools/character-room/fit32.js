// Local fitting edits on Review31. Coordinates are in the shared bind pose.
function fit32(meshes,role,cleanup,find,hide,attach,plain,grid,updates){
 const T=THREE,V=T.Vector3,S=smooth26;
 function reshape(m,edit){
  const original=m.geometry,g=original.clone(),p=g.attributes.position;
  const {skinIndex:ids,skinWeight:weights}=g.attributes;
  const bone=name=>{
   const id=m.skeleton.bones.findIndex(b=>b.name===name);
   if(id<0)throw Error(name);
   return id;
  };
  const chest=bone('Chest'),upper=bone('UpperChest');
  const set=(i,w)=>{
   ids.setXYZW(i,chest,upper,0,0);
   weights.setXYZW(i,1-w,w,0,0);
  };
  for(let i=0;i<p.count;i++){
   const v=new V().fromBufferAttribute(p,i);
   edit(v,w=>set(i,w));
   p.setXYZ(i,v.x,v.y,v.z);
  }
  g.computeBoundingSphere();g.computeVertexNormals();m.geometry=g;
  cleanup.push(()=>{if(m.geometry===g)m.geometry=original;g.dispose()});
 }
 if(role==='roen'){
  for(const m of meshes){
   const n=m.userData.name||m.name;
   // Both primitives of the hood (lining and shell) inherit the node name.
   if(/^Hood( binding| stitch)?(\.001)?$/.test(n)||/^Hood(001)?_[12]$/.test(m.name)){
    reshape(m,(v,set)=>{set(1);
     const rear=1-S(-.135,.045,v.z),high=S(1.355,1.49,v.y);
     const front=S(.025,.098,v.z);
     v.x*=1+.085*high+.19*front*S(1.309,1.387,v.y);
     v.z-=rear*(.008+.023*high);
     v.y-=rear*(.006+.036*high)+.009*front;
    });
    // Rest shape alone cannot clear the low side locks during head tilt.
    // Move the shell and trim in the same head-relative clearance field.
    const g=m.geometry,p=g.attributes.position,rest=p.clone(),skin=m.skeleton;
    const upper=skin.bones.findIndex(b=>b.name==='UpperChest');
    const head=skin.bones.findIndex(b=>b.name==='Head');
    const toHead=new T.Matrix4(),back=new T.Matrix4(),point=new V();
    updates.push(()=>{
     back.multiplyMatrices(skin.bones[upper].matrixWorld,skin.boneInverses[upper]);
     toHead.multiplyMatrices(skin.bones[head].matrixWorld,skin.boneInverses[head]).invert().multiply(back);
     back.copy(toHead).invert();
     for(let i=0;i<p.count;i++){
      point.fromBufferAttribute(rest,i).applyMatrix4(toHead);
      const {x,y,z}=point;
      const r=Math.hypot(x,z+.012);
      const lower=S(1.392,1.487,y),nape=1-S(.01,.09,z);
      const shift=lower*nape*Math.max(0,.166-r)*.72;
      point.x+=shift*Math.sign(x)*S(.015,.075,Math.abs(x));
      point.z-=shift*(1-S(-.09,-.016,z))*.6;
      point.y-=shift*.54;
      point.applyMatrix4(back);
      p.setXYZ(i,point.x,point.y,point.z);
     }
     p.needsUpdate=true;g.computeVertexNormals();
    });
   }else if(/^(Collar|Jersey)$/.test(n)&&m.userData.wardrobeSlot==='middle'){
    reshape(m,v=>{
     const neck=S(1.367,1.419,v.y);
     v.y-=neck*.012;
     v.x*=1-neck*.058;
     v.z*=1-neck*.074;
    });
   }else if(/^(Monitor|Headband)(\.[0-9]+)?$/.test(n)){
    reshape(m,(v,set)=>{
     set(1);
     v.y-=.025+.004*S(.025,.09,v.z);
     v.z+=.018*S(-.06,.09,v.z);
     v.x*=1+.19*(1-S(.035,.085,v.z));
    });
   }
  }
 }
 if(role==='amemori_sumiha'){
  for(const m of meshes){
   const n=m.userData.name||m.name;
   if(m.userData.wardrobeSlot!=='pack'||! /^(Shoulder strap|Strap pad|Strap leather|Webbing rivet|Piping|Sternum belt|Sternum plate|Buckle|Slider|Pin|Rivet|Latch)(\.[0-9]+)?$/.test(n))continue;
   reshape(m,(v,set)=>{
    const {x,y,z}=v,front=S(.005,.105,z),shoulder=S(1.32,1.38,y);
    const sewn=S(-.16,-.075,z);
    if(!sewn)return;
    set(sewn*S(1.2,1.365,y)*.87);
    v.y-=sewn*shoulder*(.002+.007*(1-front));
    v.z+=sewn*(.025*(1-S(-.09,-.025,z))-.019*front);
    v.x-=Math.sign(x)*sewn*front*S(.042,.095,Math.abs(x))*.012;
   });
  }
 }
 if(role!=='yeh_chengxi')return;
 const lapel=find('Sailor lapel'),trim=find('Braid');
 for(const n of ['Sailor lapel','Sailor lapel.001','Braid','Braid.001','Yoke','Bib','Soutache','Soutache.001','Ribbon collar'])hide(find(n));
 // A single continuous U-shaped collar. The inner rail follows the neck,
 // the outer rail runs over both shoulders into the curved sailor flap.
 const rails=[
  [[0,1280,144],[6,1280,145]],
  [[22,1313,132],[65,1310,135]],
  [[45,1347,110],[108,1349,105]],
  [[56,1381,72],[127,1380,64]],
  [[57,1407,30],[134,1393,16]],
  [[57,1410,-12],[134,1389,-40]],
  [[49,1407,-43],[124,1374,-81]],
  [[33,1408,-65],[102,1330,-100]],
  [[17,1409,-75],[62,1301,-109]],
  [[0,1410,-78],[0,1286,-112]]
 ];
 const curve=k=>{
  const pts=rails.map(r=>new V(...r[k]).multiplyScalar(.001));
  return new T.CatmullRomCurve3([...pts,...pts.slice(0,-1).reverse().map(p=>p.clone().multiply(new V(-1,1,1)))]);
 };
 const inner=curve(0),outer=curve(1),rows=108;
 const chest=lapel.skeleton.bones.findIndex(b=>b.name==='UpperChest');
 if(chest<0)throw Error('Missing collar bone');
 function panel(from,to,cols,source,lift){
  const g=grid(cols,rows),p=g.attributes.position,ids=[],weights=[];
  for(let i=0;i<=rows;i++){
   const a=inner.getPoint(i/rows),b=outer.getPoint(i/rows);
   const angle=Math.min(i,rows-i)/rows*2;
   for(let j=0;j<=cols;j++){
    const t=from+(to-from)*j/cols,v=a.clone().lerp(b,t);
    const bulge=.009*Math.sin(t*Math.PI)+lift;
    v.y+=bulge*Math.sin(angle*Math.PI);
    v.z+=bulge*Math.cos(angle*Math.PI)-.011*S(.7,.94,angle)*(1-S(.26,.7,t));
    p.setXYZ(i*(cols+1)+j,v.x,v.y,v.z);
    ids.push(chest,0,0,0);weights.push(1,0,0,0);
   }
  }
  g.setAttribute('skinIndex',new T.Uint16BufferAttribute(ids,4));
  g.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));
  g.computeVertexNormals();
  const mat=plain(source);
  attach(lapel,g,mat,true);
  updates.push(()=>mat.color.copy(source.material.color));
 }
 panel(0,1,24,lapel,0);
 panel(.815,.87,2,trim,.0014);
 panel(.91,.937,2,trim,.0014);
}




