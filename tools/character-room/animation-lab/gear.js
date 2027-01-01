const agLoader=()=>new THREE.GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const agCache=new Map();
function agMount(mesh,k,id){
 let type=({blade:id.includes('sword_2h')?'Greatsword':null,shield:'Shield',sword:id.includes('sword_2h')?'Greatsword':'Sword',axe:'Axe',hammer:'GreataxeHammer',spear:'Spear',dagger:'Dagger',staff:'MagicStaff',wand:'Wand',scythe:'Scythe',sickle:'Sickle',banner:'WarBanner',boomerang:'Boomerang',card:'CaptureCard',bead:'CaptureBead',cube:'CaptureCube',trap:'FieldTrap'})[k];
 if(['left','right'].includes(k)&&id.includes('dual'))type='Dagger';
 if(!type)return;
 const path=/Capture|Field/.test(type)?'/shared/tryon_action_'+type+'.glb':'/ag03/'+type+'.glb';
 if(!agCache.has(type))agCache.set(type,agLoader().loadAsync(path));
 agCache.get(type).then(({scene})=>{
 const item=scene.clone(true),box=new THREE.Box3(),size=new THREE.Vector3(),center=new THREE.Vector3();
 mesh.geometry.computeBoundingBox();
 const target=mesh.geometry.boundingBox,extent=target.getSize(new THREE.Vector3());
 const axes=v=>['x','y','z'].sort((a,b)=>v[b]-v[a]);
 const source=axes(box.setFromObject(item).getSize(size)),dest=axes(extent);
 const unit=a=>new THREE.Vector3(...['x','y','z'].map(b=>Number(a===b)));
 const basis=a=>new THREE.Matrix4().makeBasis(unit(a[0]),unit(a[1]),unit(a[0]).cross(unit(a[1])));
 item.quaternion.setFromRotationMatrix(basis(dest).multiply(basis(source).transpose()));
 item.scale.multiplyScalar(extent[dest[0]]/size[source[0]]);
 item.position.add(target.getCenter(center).sub(box.setFromObject(item).getCenter(new THREE.Vector3())));
 mesh.material.visible=false;mesh.add(item);mesh.userData.ag03=type;
 document.title='雨森 C150 · AG-03';
 }).catch(console.error)
}

