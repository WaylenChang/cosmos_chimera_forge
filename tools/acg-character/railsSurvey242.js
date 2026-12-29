 // Sample both rendered rails and the midline in the moving chest frame.
 const previous242=new Map();
 function track242(){
  const sk=body.skeleton,id=sk.bones.findIndex(b=>b.name==='UpperChest');
  const frame=new THREE.Matrix4().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]).invert();
  const readings={};
  for(const {mesh:m} of v.meshes){
   const key=m.userData.name||m.name;
   if(!m.visible||m.userData.wardrobeSlot!=='pack'||!/^(Shoulder strap|Strap pad|Strap leather)(\.\d+)?$/.test(key))continue;
   const pos=m.geometry.attributes.position;
   const width=key.startsWith('Shoulder strap')?7:9,n=pos.count/2;
   if(n!==width*(width===7?61:25)||key in readings)throw Error('Unexpected webbing '+key);
   const at=i=>m.boneTransform(i,new V().fromBufferAttribute(pos,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
   const prev=previous242.get(m),now=[];
   let lo=Infinity,hi=0,travel=0;
   for(let j=0;j<n;j+=width)for(const k of [0,(width-1)/2,width-1]){
    const a=at(j+k),b=at(j+k+n),gap=a.distanceTo(b);
    lo=Math.min(lo,gap);hi=Math.max(hi,gap);
    for(const point of [a,b]){
     if(prev)travel=Math.max(travel,point.distanceTo(prev[now.length]));
     now.push(point);
    }
   }
   previous242.set(m,now);
   readings[key]=[lo*1000,hi*1000,travel*1000];
   if(!readings[key].every(Number.isFinite))throw Error('Nonfinite rail '+key);
  }
  if(Object.keys(readings).length!==6||v.cloth86.sides.length!==2)throw Error('Missing webbing');
  const anchors=[];
  const shifts=v.cloth86.sides.map(side=>{
   const q=side.strap.nodes;
   if(!side.fitted||q.length!==47)throw Error('Missing fitted strap '+side.side);
   const residual=Math.max(q[0].shift.length(),q[46].shift.length());
   if(!(residual<1e-12))throw Error('Unpinned strap '+side.side+' '+residual);
   anchors.push(1000*residual);
   const peak=Math.max(...q.map(node=>node.shift.length()))*1000;
   if(!(peak<=4.00001))throw Error('Invalid strap shift');
   return peak;
  });
  return {readings,shifts,anchors};
 }
