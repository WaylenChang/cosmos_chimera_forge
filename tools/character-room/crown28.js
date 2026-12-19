// Review28. Coordinates follow the bind-space fitting studies, in mm.
// A swept lock has a broad ridge and tapered, buried endpoints.
function crown28(view,role){
 const T=THREE,V=T.Vector3;
 const find=n=>view.meshes.find(e=>(e.mesh.userData.name||e.mesh.name)===n)?.mesh;
 const rain=role==='amemori_sumiha',yeh=role==='yeh_chengxi';
 const cap=find(rain?'Chignon base':'Crown'),skin=cap.skeleton;
 const j=skin.bones.findIndex(b=>b.name==='Head');
 const group=new T.Group();group.matrixAutoUpdate=false;
 cap.add(group);
 const positions=[],indices=[],colors=[];
 const brown=(find(rain?'Silk lock':'Lock'+(yeh?'':'.039'))||cap).material;
 const color=brown.color;
 function lock(path,width,thick,shade=1,center=[0,1550,-10],tint=color){
  const curve=new T.CatmullRomCurve3(path.map(a=>new V(...a)));
  const count=32,sides=20,origin=new V(...center);
  const start=positions.length/3;
  const across=new V(),prev=new V();
  for(let k=0;k<=count;k++){
   const t=k/count,o=curve.getPoint(t),dir=curve.getTangent(t);
   const radial=o.clone().sub(origin).normalize();
   across.crossVectors(dir,radial).normalize();
   if(k&&across.dot(prev)<0)across.negate();
   prev.copy(across);
   const up=new V().crossVectors(across,dir).normalize();
   if(up.dot(radial)<0)up.negate();
   const scale=Math.pow(Math.max(.0001,Math.sin(Math.PI*t)),.66)*(1.12-.32*t);
   for(let i=0;i<sides;i++){
    const theta=2*Math.PI*i/sides,u=Math.cos(theta),h=Math.sin(theta);
    const ridge=1-.12*Math.exp(-80*(u-.32)**2);
    const p=o.clone().addScaledVector(across,width*scale*u).addScaledVector(up,thick*scale*h*ridge);
    positions.push(p.x/1000,p.y/1000,p.z/1000);
    const tone=shade*(.82+.18*Math.max(0,h))*(1-.12*Math.exp(-42*t*t));
    colors.push(tint.r*tone,tint.g*tone,tint.b*tone);
    if(k){
     const a=start+(k-1)*sides+i,b=start+(k-1)*sides+(i+1)%sides;
     indices.push(a,b,a+sides,b,b+sides,a+sides);
    }
   }
  }
 }
 if(!rain){
  const base=yeh?[0,1547,-3]:[0,1597,-5],R=yeh?[126,125,130]:[113,92,128];
  // Lean the part toward the fringe. Asymmetric arcs meet the ponytail
  // on Yeh and curl away from the forelock on Roen.
  const pole=new V(yeh?-.09:.07,1,yeh?.22:.39).normalize();
  const x=new V().crossVectors(pole,new V(0,0,1)).normalize();
  const z=new V().crossVectors(x,pole).normalize();
  const angles=yeh?[0,29,60,88,118,147,175,201,228,258,285,311,337]:[2,35,66,105,139,171,202,236,266,297,329];
  for(const [i,angle] of angles.entries()){
   const a=angle*Math.PI/180,back=(1-Math.cos(a))/2;
   const length=(yeh?1.27:1.06)+back*(yeh?.38:.55)+.11*Math.sin(i*4.1);
   const points=[];
   for(let k=0;k<=7;k++){
    const t=k/7,phi=length*t;
    const sweep=yeh?.38*Math.cos(a)*t+.22*Math.sin(Math.PI*t):.52*Math.sin(2.8*t)-.32*t+.12*Math.sin(i)*t;
    const direction=pole.clone().multiplyScalar(Math.cos(phi)).addScaledVector(x,Math.sin(phi)*Math.sin(a+sweep)).addScaledVector(z,Math.sin(phi)*Math.cos(a+sweep));
    const lift=(yeh?2:3)+5*Math.sin(Math.PI*t)-6*(1-t)**6-9*t**6;
    points.push(direction.toArray().map((n,j)=>base[j]+n*(R[j]+lift)));
   }
   lock(points,(yeh?28:31)+3*Math.sin(i*5),9,.97+.065*Math.cos(i*1.6),base);
  }
  if(yeh){
   // Blend into the raised fringe and the sideburns below the sailor cap.
   for(const sign of [-1,1]){
    lock([[sign*7,1669,28],[sign*18,1674,68],[sign*34,1659,108],
     [sign*51,1630,131],[sign*65,1600,123]],22,9,1.04,base);
    lock([[sign*22,1664,42],[sign*60,1660,70],[sign*89,1635,93],
     [sign*109,1591,90],[sign*110,1548,67]],22,10,1,base);
    lock([[sign*56,1642,41],[sign*95,1624,67],[sign*121,1584,65],
     [sign*137,1542,40],[sign*130,1503,28]],22,9,1.02,base);
    for(let k=0;k<3;k++){
     lock([[sign*20,1658-k*4,34-k*31],[sign*77,1648-k*7,52-k*34],
      [sign*116,1602-k*6,39-k*34],[sign*126,1554-k*10,15-k*29],
      [sign*115,1517-k*14,-22-k*25]],19,8,.96+k*.04,base);
    }
   }
  }else{
   // A fine light lock continues the two-tone fringe up to the part.
   lock([[5,1674,31],[12,1685,61],[18,1670,90],
    [13,1651,112],[7,1626,123]],23,9,1.01,base);
   const gold=find('Lock068_1')?.material.color;
   if(gold){
    lock([[7,1681,43],[18,1695,64],[26,1681,90],[35,1655,116],[29,1639,122]],7,3,.9,base,gold);
    lock([[11,1682,54],[-20,1680,73],[-51,1667,95],[-75,1644,104],[-103,1626,91]],3,1.6,.9,base,gold);
   }
   for(const sign of [-1,1]){
    lock([[sign*10,1676,3],[sign*48,1687,-29],[sign*84,1662,-64],
     [sign*98,1630,-87],[sign*106,1623,-103]],21,8,1.01,base);
   }
  }
 }else{
  // Gather the temple sections under the knot and bridge the exposed
  // spherical core between the rear coils.
  for(const side of [-1,1]){
   for(let i=0;i<2;i++){
    lock([[side*8,1666,48-i*12],[side*(41+i*12),1683-i*14,31-i*4],
     [side*(58+i*17),1687-i*13,-18],[side*(45+i*18),1682-i*14,-68],
     [side*25,1669,-107]],21,6,1.03-.035*i,[0,1572,-25]);
   }
  }
  for(const sign of [-1,1]){
   lock([[sign*64,1652,32],[sign*96,1649,-1],[sign*109,1628,-42],
    [sign*92,1622,-89],[sign*51,1653,-114]],21,7,.97,[0,1572,-25]);
  }
  const knot=[-19,1672,-104];
  lock([[-82,1684,-103],[-72,1728,-99],[-31,1747,-80],
   [12,1731,-71],[39,1693,-83]],21,8,1.03,knot);
  lock([[-69,1690,-80],[-48,1725,-64],[-7,1723,-49],
   [32,1700,-54],[48,1661,-88]],18,7,.97,knot);
  lock([[-37,1682,-44],[-4,1695,-33],[34,1684,-44],
   [54,1659,-85],[45,1633,-112]],16,6,.98,knot);
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 geo.setIndex(indices);geo.computeVertexNormals();
 const mat=brown.clone();mat.color.setRGB(1,1,1);mat.vertexColors=true;
 mat.skinning=false;mat.morphTargets=false;mat.morphNormals=false;mat.side=T.DoubleSide;mat.map=null;
 group.add(new T.Mesh(geo,mat));
 const band=yeh?find('Cap band'):null;
 const hair=geo.attributes.position;
 let tucked=false;
 return {
  update(){
   if(band&&band.visible!==tucked){
    tucked=band.visible;
    for(let i=0;i<hair.count;i++){
     const x=positions[3*i],y=positions[3*i+1],z=positions[3*i+2];
     const t=tucked?T.MathUtils.smoothstep(y,1.575,1.642):0;
     hair.setXYZ(i,x*(1-.135*t),y-.023*t,z*(1-.25*t));
    }
    hair.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
   }
   group.matrix.copy(cap.matrixWorld).invert().multiply(skin.bones[j].matrixWorld).multiply(skin.boneInverses[j]);
   group.updateMatrixWorld(true);
  },
  dispose(){cap.remove(group);geo.dispose();mat.dispose()}
 };
}

// Reuse the exact triangles withheld from the skirt opening, on the same
// skeleton. Never derive this layer from a compacted draw index.
function underSkirt28(y){return y>.79&&y<.998}
function lining28(mesh,g,all,active){
 let lining=mesh.lining28;
 if(!lining&&active){
  const geo=new THREE.BufferGeometry(),ids=[],p=(g.kneeSource||g).attributes.position;
  for(let i=0;i<all.length;i+=3){
   const a=all[i],b=all[i+1],c=all[i+2];
   const y=(p.getY(a)+p.getY(b)+p.getY(c))/3;
   if(underSkirt28(y))ids.push(a,b,c);
  }
  if(!ids.length)throw Error('Missing skirt lining');
  for(const key of ['position','normal','skinIndex','skinWeight'])geo.setAttribute(key,g.attributes[key].clone());
  geo.setIndex(ids);
  const mat=new THREE.MeshStandardMaterial({color:0x211633,roughness:1,metalness:0,side:THREE.DoubleSide});
  mat.skinning=true;
  lining=mesh.lining28=new THREE.SkinnedMesh(geo,mat);
  lining.bind(mesh.skeleton,mesh.bindMatrix);lining.frustumCulled=false;
  mesh.add(lining);
 }
 if(lining)lining.visible=!!active;
}
function dispose28(view){
 view.crown28?.dispose();
 for(const {mesh} of view.meshes){
  const obj=mesh.lining28;
  if(obj){mesh.remove(obj);obj.geometry.dispose();obj.material.dispose();delete mesh.lining28}
 }
}

