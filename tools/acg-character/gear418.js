 // Calibrate the trajectory once on the mounted copy, before the mixer samples it.
 const rollClips417=new WeakSet();
 function alignRoll417(c){
  if(!c||rollClips417.has(c)||!/^chr_(?:crouch_roll|roll_dodge(?:_left|_right|_backward)?)$/.test(c.name))return;
  const a=c.tracks.find(t=>t.name==='Root.position')?.values;
  if(!a)throw Error('Missing roll root '+c.name);
  const heading=c.name.endsWith('_left')?Math.PI/2:c.name.endsWith('_right')?-Math.PI/2:c.name.endsWith('_backward')?Math.PI:0;
  const angle=heading-Math.atan2(a[a.length-3]-a[0],a[a.length-1]-a[2]);
  for(let i=3;i<a.length;i+=3){
   const x=a[i]-a[0],z=a[i+2]-a[2];
   a[i]=a[0]+x*Math.cos(angle)+z*Math.sin(angle);
   a[i+2]=a[2]-x*Math.sin(angle)+z*Math.cos(angle);
  }
  rollClips417.add(c);
 }
 // Additional equipment in the same fitting room. Positive Z is the game facing direction.
 const gearPose417=(()=>{
  const V=THREE.Vector3,Q=THREE.Quaternion,up=new V(0,1,0);
  const events=EVENTS417,media=MEDIA417,profiles=HANDS417;
  // Handle diameter in mm, then right and optional left stations in m.
  const sizes={Sword:[38,-.1],Greatsword:[38,-.095,-.243],Dagger:[38,-.082],Wand:[34,-.055],
   Axe:[42,-.08],GreataxeHammer:[44,.121,-.11],Scythe:[36,-.23,.17],Spear:[36,-.29,.14],
   MagicStaff:[34,-.21,.12],WarBanner:[36,.164,.272],Shield:[34,0],Pickaxe:[36,.105,-.162],
   ForgeHammer:[38,0],ForgeTongs:[40,.084],FishingRod:[34,-.066],Ladle:[24,-.019],
   ForageSickle:[34,-.012],Longbow:[36,0],HeavyCrossbow:[36,0,.164],HarpoonGun:[36,0,.169],
   Blowgun:[44,0],Sickle:[36,-.104],Sling:[24,0],Boomerang:[30,0]};
  const models=new Map();
  function kit(id){
   if(/unarmed/.test(id))return;
   if(/sword_shield|^(crouch_block|block|block_hit|perfect_block|guard_break)$/.test(id))return ['Sword','Shield'];
   if(/^(atk_melee_(front|sweep)|atk_dash|atk_ranged_.*)_[rl]$/.test(id)){
    const kind=id.includes('ranged')?'Wand':'Sword';
    return [kind,kind];
   }
   if(/sword_2h/.test(id))return ['Greatsword'];
   if(/sword_1h|^weapon_|^atk_melee_(front|sweep)$|^atk_dash$/.test(id))return ['Sword'];
   if(/axe_hammer/.test(id))return ['GreataxeHammer'];
   if(/axe_1h/.test(id))return ['Axe'];
   if(/dagger_wand/.test(id))return [id.endsWith('ranged')?'Wand':'Dagger'];
   if(/staff_2h|^atk_ranged_|^atk_burst_target/.test(id))return ['MagicStaff'];
   if(/spear_2h/.test(id))return ['Spear'];
   if(/_bow_/.test(id))return [null,'Longbow'];
   if(/cannon/.test(id))return ['HeavyCrossbow'];
   if(/boomerang/.test(id))return ['Boomerang'];
   if(/blowgun/.test(id))return ['Blowgun'];
   if(/^fish_/.test(id))return ['FishingRod'];
   return {atk_scythe_reap:['Scythe'],sup_war_banner_plant:['WarBanner'],atk_harpoon_reel:['HarpoonGun'],
    atk_sickle_chain_throw:['Sickle'],atk_sling_whirl:['Sling'],mine_pick:['Pickaxe'],
    gather_forage:['ForageSickle'],craft_forge:['ForgeHammer','ForgeTongs'],cook_camp:['Ladle']}[id];
  }
  const names={Sword:'單手劍',Shield:'盾',Greatsword:'大劍',Axe:'單手斧',Dagger:'匕首',Wand:'魔杖',
   Spear:'長槍',MagicStaff:'法杖',Scythe:'大鐮',WarBanner:'軍旗',Boomerang:'回力鏢',Pickaxe:'十字鎬',
   FishingRod:'釣竿',ForgeHammer:'鍛造錘',ForgeTongs:'鍛鉗',ForageSickle:'採集鐮',Ladle:'湯杓',
   GreataxeHammer:'雙手斧',Longbow:'長弓',HeavyCrossbow:'重弩',HarpoonGun:'魚叉槍',Blowgun:'吹箭筒',Sickle:'鎖鐮',Sling:'投石索'};
  // Edit only the fitting copy of the Drive mesh. Each section is a triangle
  // soup. Keep original colours and materials on the retained faces.
  function dress(type,mesh){
   const g=mesh.geometry=mesh.geometry.clone(),p=g.attributes.position;
   const kept=[];
   for(let i=0;i<p.count;i+=3){
    const tri=[0,1,2].map(j=>new V().fromBufferAttribute(p,i+j));
    const low=k=>Math.min(...tri.map(v=>v[k])),high=k=>Math.max(...tri.map(v=>v[k]));
    const ornament=Math.max(Math.abs(low('y')),Math.abs(high('y')))<.06;
    if(type==='Longbow'&&high('y')-low('y')>1)continue;
    const stock=low('y')<-.10,oldGrip=low('y')<-.14;
    for(const [j,v] of tri.entries()){
     if(type==='Longbow'){
      // The old ornament occupied the fist. Shift it above the arrow rest.
      if(ornament)v.y+=.16;
      v.x*=.47;
     }
     if(type==='Dagger'&&v.y<-.06)v.y-=.085;
     if(type==='ForgeTongs'&&v.y<.15)v.x*=.49;
     if(type==='Ladle'&&v.y<.2)v.z-=(v.y+.1)*.113;
     if(type==='HeavyCrossbow'||type==='HarpoonGun'){
      // Replace the slanted solid block by a cylindrical pistol grip.
      if(oldGrip)break;
      if(type==='HarpoonGun'&&stock)v.y*=.46;
     }
     if(type==='Boomerang'&&Math.abs(v.y)>.048&&v.y<0){
      // Straighten the last 11 cm of the lower limb under its binding.
      v.x=-.065+(v.x+.065)*Math.max(.08,1-(-v.y-.048)/.06);
      v.z*=.78;
     }
     p.setXYZ(i+j,v.x,v.y,v.z);
     kept.push(i+j);
    }
   }
   if(kept.length!==p.count)g.setIndex(kept);
   g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  }
  function load(type){
   if(models.has(type))return models.get(type).clone(true);
   const root=new THREE.Group();
   new THREE.GLTFLoader().parse(Uint8Array.from(atob(media[type]),c=>c.charCodeAt(0)).buffer,'',
    g=>{g.scene.traverse(o=>{if(o.isMesh)dress(type,o)});root.add(g.scene);models.set(type,root)},e=>{throw e});
   return root;
  }
  function bar(group,a,b,r,color,name,end=r){
   const d=b.clone().sub(a);
   const m=new THREE.Mesh(new THREE.CylinderGeometry(end,r,d.length(),24),
    new THREE.MeshStandardMaterial({color,metalness:.19,roughness:.56}));
   m.name=name;m.position.copy(a).lerp(b,.5);m.quaternion.setFromUnitVectors(up,d.normalize());group.add(m);return m;
  }
  function make(type){
   const o=new THREE.Group();o.name=type;
   const model=load(type);model.name='Drive';o.add(model);
   if(type==='CookingPot')return o;
   const leather=0x572f31,gold=0xc08d47,steel=0x55627a,cord=0xd9c9a1;
   // Allow for the fitted hand's draw-space separation from the bare bind skin.
   const r=sizes[type][0]/2000+(sizes[type][0]===24?0:type==='Boomerang'?.00021:.00073);
   function grip(a,b,z=0){
    bar(o,new V(0,a,z),new V(0,b,z),r,leather,'binding');
    for(const y of [a,b])bar(o,new V(0,y-.003,z),new V(0,y+.003,z),r+.001,gold,'collar');
   }
   if(type==='Shield'){
    model.position.z=.094;
    grip(-.077,.077);
    for(const y of [-.077,.077])bar(o,new V(0,y,0),new V(0,y,.09),.013,steel,'brace');
   }else if(type==='Longbow'){
    model.rotation.y=-Math.PI/2;
    grip(-.074,.074);
    for(const s of [-1,1])bar(o,new V(0,.625*s,-.17),new V(0,0,-.17),.0016,cord,'string');
    const arrow=new THREE.Group();o.add(arrow);arrow.name='arrow';
    bar(arrow,new V(),new V(0,0,.70),.0046,0xb28054,'shaft');
    bar(arrow,new V(0,0,.694),new V(0,0,.744),.016,steel,'tip',.0002);
    bar(arrow,new V(0,0,.021),new V(0,0,.097),.011,cord,'fletching',.005);
   }else if(/Gun|Crossbow/.test(type)){
    model.position.set(0,.122,.028);
    grip(-.067,.068);grip(-.06,.069,sizes[type][2]);
    for(const z of [0,sizes[type][2]])bar(o,new V(0,.067,z),new V(0,.12,z),.015,steel,'mount');
    bar(o,new V(0,.118,-.16),new V(0,.118,.015),.026,leather,'stock');
   }else if(type==='Blowgun'){
    model.rotation.x=-Math.PI/2;
    model.position.y=-.115;grip(-.069,.069);
   }else if(type==='Sling'){
    model.position.y=.096;grip(-.059,.075);
    bar(o,new V(0,.535,0),new V(0,.569,0),.023,steel,'stone');
   }else if(type==='Boomerang'){
    model.position.set(.065,.146,0);grip(-.063,.064);
   }else if(type==='Sickle'){
    grip(-.18,-.023);
    bar(o,new V(0,-.215,0),new V(.1,-.215,0),.0045,steel,'chain');
    bar(o,new V(),new V(0,.047,0),.022,gold,'weight');
   }else{
    const range={Sword:[-.174,-.03],Greatsword:[-.299,-.033],Dagger:[-.148,-.019],
     Wand:[-.127,.017],Axe:[-.157,-.01],GreataxeHammer:[-.17,.224],
     Scythe:[-.755,.26],Spear:[-.84,.26],MagicStaff:[-.505,.204],
     WarBanner:[.087,.326],Pickaxe:[-.229,.19],ForgeHammer:[-.086,.085],
     ForgeTongs:[.01,.151],FishingRod:[-.133,.006],ForageSickle:[-.084,.062],Ladle:[-.09,.056]}[type];
    grip(...range);
   }
   return o;
  }
  const point=b=>b.getWorldPosition(new V()),rot=b=>b.getWorldQuaternion(new Q());
  function turn(b,q){
   b.quaternion.copy(rot(b.parent).invert().multiply(q)).normalize();
   b.updateMatrixWorld(true);
  }
  function aim(b,end,to){
   const a=point(b);
   turn(b,new Q().setFromUnitVectors(point(end).sub(a).normalize(),to.clone().sub(a).normalize()).multiply(rot(b)));
  }
  // The forearm rings are siblings, not children of the lower arm.
  function solve(v,h,save){
   const {a,b,c,s,side,p,w,q}=h;
   const fore=b.quaternion.clone(),hand=c.quaternion.clone();
   const u=point(b).distanceTo(p),l=point(b).distanceTo(point(c));
   const dir=w.clone().sub(p),d=THREE.MathUtils.clamp(dir.length(),.065,u+l-.002);
   dir.normalize();
   const along=(u*u-l*l+d*d)/(2*d);
   const pole=h.pole||new V(s*.78,-1,-.46);
   pole.addScaledVector(dir,-dir.dot(pole)).normalize();
   const e=p.clone().addScaledVector(dir,along).addScaledVector(pole,Math.sqrt(Math.max(0,u*u-along*along)));
   save(a);save(b);save(c);
   aim(a,b,e);aim(b,c,p.clone().addScaledVector(dir,d));
   const delta=q.clone().multiply(rot(c).invert()),axis=point(c).sub(point(b)).normalize();
   const roll=2*Math.atan2(axis.dot(new V(delta.x,delta.y,delta.z)),delta.w);
   turn(b,new Q().setFromAxisAngle(axis,.52*Math.atan2(Math.sin(roll),Math.cos(roll))).multiply(rot(b)));
   turn(c,q);
   const f=b.quaternion.clone().multiply(fore.invert());
   const wrist=c.position.clone().applyQuaternion(b.quaternion).add(b.position);
   const bend=b.quaternion.clone().multiply(c.quaternion).multiply(hand.invert()).multiply(b.quaternion.clone().invert());
   for(let i=158;i<179;i++){
    const bone=v.bones.get(side+'ArmSection'+(i+(s<0?57:0)));
    if(!bone)continue;
    save(bone);
    for(const [pivot,dq,weight] of [[b.position,f,(i-157)/7],[wrist,bend,(i-169)/6]]){
     if(weight<=0)continue;
     const mix=new Q().slerp(dq,Math.min(1,weight));
     bone.position.sub(pivot).applyQuaternion(mix).add(pivot);bone.quaternion.premultiply(mix);
    }
   }
   a.updateMatrixWorld(true);
  }
  function mount(v,id,types){
   if(v.gear417?.id===id&&types)return v.gear417;
   if(v.gear417){
    v.scene.remove(v.gear417.group);v.gear417=null;
   }
   if(!types)return;
   const group=new THREE.Group(),items=types.filter(Boolean).map(make);
   group.add(...items);v.scene.add(group);
   if(id==='cook_camp')group.add(make('CookingPot'));
   const label=items.map(m=>names[m.name]).join(' ＋ ');
   return v.gear417={id,group,items,label};
  }
  function profile(side,type){
   const g=profiles[side][sizes[type][0]];
   return {center:new V().fromArray(g.position),axis:up.clone().applyQuaternion(new Q().fromArray(g.quaternion)),bones:g.bones};
  }
  // Restore the source before manual equipment or a remount. Small offsets
  // at the knuckle caps follow the original finger weights and mesh normals.
  const gloves=new WeakMap();
  function fitGloves(v,gear){
   if(!v.meshes)return;
   for(const {mesh} of v.meshes){
    if(!/^(Knuckle|Thumb_?gusset)/i.test(mesh.name))continue;
    let pair=gloves.get(mesh);
    if(pair&&mesh.geometry!==pair.base&&mesh.geometry!==pair.worn){
     pair.worn.dispose();gloves.delete(mesh);pair=null;
    }
    const worn=gear&&gear.contacts.some(h=>mesh.userData.studyPart?.startsWith(h.side));
    if(!worn){if(pair)mesh.geometry=pair.base;continue}
    if(!pair){
     const base=mesh.geometry,copy=base.clone(),{position,normal}=copy.attributes;
     const amount=mesh.name.startsWith('Knuckle')?.00165:.00138;
     for(let i=0;i<position.count;i++){
      const p=new V().fromBufferAttribute(position,i),n=new V().fromBufferAttribute(normal,i);
      p.addScaledVector(n,amount);position.setXYZ(i,p.x,p.y,p.z);
     }
     pair={base,worn:copy};gloves.set(mesh,pair);
    }
    mesh.geometry=pair.worn;
   }
  }
  // SUPPORT418
  return function(v,t,save){
   const id=v.clip?.name?.slice(4)||'';
   const types=prop.value==='auto'&&['body','dressed'].includes(state.layer)&&kit(id);
   const gear=mount(v,id,types);
   accessories(v,id,save);
   if(id!=='backpack_open'&&v.travelPack418){
    for(const m of v.travelPack418)m.travel417.identity();
    v.travelPack418=null;
   }
   if(id==='backpack_open'&&v.meshes){
    // Move the entire equipped assembly in draw space. Retain the original
    // simulation coordinates, strap weights and per-slot visibility.
    const u=rawTime(v,t)/v.clip.duration;
    const lift=smooth((u-.055)/.29)-smooth((u-.66)/.29);
    const center=point(v.bones.get('Chest'));
    const angle=-Math.PI*lift;
    const side=Math.sin(Math.PI*lift);
    const transform=new THREE.Matrix4().makeTranslation(center.x+.255*side,center.y-.20*lift+.035*side,center.z+.125*lift)
     .multiply(new THREE.Matrix4().makeRotationY(angle))
     .multiply(new THREE.Matrix4().makeTranslation(-center.x,-center.y,-center.z));
    v.travelPack418=[];
    for(const e of v.meshes){
     const m=e.mesh;
     if(m.userData.wardrobeSlot!=='pack'&&e.slot!=='pack')continue;
     if(!m.travel417){
      const before=m.onBeforeRender,after=m.onAfterRender,saved=new THREE.Matrix4();
      m.onBeforeRender=function(...args){
       before.apply(this,args);saved.copy(this.matrixWorld);this.matrixWorld.premultiply(this.travel417);
      };
      m.onAfterRender=function(...args){this.matrixWorld.copy(saved);after.apply(this,args)};
     }
     v.travelPack418.push(m);m.travel417=transform;
    }
   }
   if(!gear){
    fitGloves(v,null);
    if(/unarmed_fist/.test(id)&&['body','dressed'].includes(state.layer)&&prop.value==='auto'){
     for(const side of ['Right','Left']){
      for(const [key,q] of Object.entries(profiles[side]['24'].bones)){
       const b=v.bones.get(key);save(b);b.quaternion.fromArray(q);
      }
     }
     v.clone.updateMatrixWorld(true);
    }
    return;
   }
   const f=30*rawTime(v,t),n=v.clip.duration*30,hit=events[id]??n*.5;
   const phase=f/n,loop=Math.sin(phase*2*Math.PI);
   const swing=id.endsWith('_idle')||id==='fish_wait'?0:smooth((f-hit+10)/11)-smooth((f-hit-3)/Math.max(4,n-hit-3));
   const lift=id.endsWith('_idle')?0:smooth(f/Math.max(2,hit-8))*(1-smooth((f-hit+8)/8));
   const cut=smooth((f-hit+8)/15),reset=smooth((f-hit-6)/Math.max(3,n-hit-6));
   const sweep=/sweep|reap/.test(id),block=/block|guard|perfect/.test(id),idle=id.endsWith('_idle');
   const arms=['Right','Left'].map((side,i)=>{
    const bone=k=>v.bones.get(side+k),a=bone('UpperArm'),b=bone('LowerArm'),c=bone('Hand');
    const p=point(a);
    return {side,s:i?1:-1,a,b,c,p,reach:p.distanceTo(point(b))+point(b).distanceTo(point(c))-.004};
   });
   const mid=arms[0].p.clone().lerp(arms[1].p,.5);
   const at=(x,y,z)=>mid.clone().add(new V(x,y,z));
   const head=point(v.bones.get('Head'));
   const shared=types[0]&&sizes[types[0]].length===3;
   const bow=types[1]==='Longbow';
   const ranged=/ranged|line|cone|arc|staff|cannon|harpoon|bow|blowgun|burst/.test(id);
   const high=/_arc(?:_[lr])?$/.test(id);
   gear.gaps=[];gear.contacts=[];
   for(const obj of gear.items){
    const type=obj.name,i=types[0]===type&&gear.items.indexOf(obj)===0?0:1;
    const {s,p,c}=arms[i],both=!!shared,gun=/Crossbow|Gun/.test(type);
    const active=!/_[lr]$/.test(id)||id.endsWith(i?'_l':'_r');
    const drive=active?swing:0;
    let center=p.clone().add(new V(.085*s,-.21,.22)).lerp(point(c),.23);
    let axis=new V(.36*s,.67,.73),station=sizes[type][1],span=both?sizes[type][2]-station:0;
    const hold=(x,y,z,dx,dy,dz)=>{center=at(x,y,z);axis.set(dx,dy,dz)};
    const guard=block||id==='perfect_block';
    if(type==='Shield'){
     const raised=id.includes('guard_')||id==='block_hit'?1:Math.sin(Math.PI*phase)**.5;
     hold(.245-.105*raised+(id.includes('guard_')?.09:0),-.23+.19*raised,.21+.135*raised,0,1,0);
    }else if(type==='Pickaxe'){
     hold(-.10,-.14+.29*lift-.12*drive,.265+.033*drive,-.44, .66+.65*lift-1.13*drive,.71-.55*lift);
    }else if(type==='ForgeHammer'){
     hold(-.195,-.205+.23*lift-.07*drive,.26,-.05,.83+.44*lift-1.16*drive,.72-.48*lift);
    }else if(type==='ForgeTongs'){
     hold(.19,-.26,.255,-.41,-.32,1);
    }else if(type==='Ladle'){
     hold(-.105+.068*loop,-.215,.255+.048*Math.cos(6.283*phase),-.08,-.94,.24);
     gear.group.children.at(-1).position.copy(at(-.06,-.67,.43));
    }else if(type==='ForageSickle'){
     center.copy(point(c)).lerp(at(-.235,-.32,.29),.66);axis.set(.42,-.44,.78);
    }else if(type==='FishingRod'){
     const cast=id==='fish_cast',pull=id==='fish_reel';
     hold(-.11,-.196+(cast?.19*lift:pull?.14*drive:.014*loop),.29,-.24,
      cast?1.1+lift-.91*drive:.43+.08*loop+(pull?.68*drive:0),cast?.64-1.18*lift+.46*drive:1);
    }else if(bow){
     hold(.022,.048+(high?.115:0),.414,0,1,high?-.38:.01);
    }else if(type==='Blowgun'){
     center=head.clone().add(new V(-.015,.015,.427));axis.set(0,.015,1);
     if(idle)hold(-.21,-.18,.265,-.19,.4,1);
    }else if(type==='WarBanner'){
     const plant=smooth((f-hit+9)/9);
     hold(-.076,-.18,.29,-.21*(1-plant),1,.2*(1-plant));
     center.y=1.152-.108*plant+.071*lift;
     center.x+=(0-center.x)*plant;
     center.z+=(.286-center.z)*plant;
    }else if(type==='Boomerang'||type==='Sickle'||type==='Sling'){

     hold(-.26,-.16+.14*drive,.185+.16*drive,-.5,1,.44);
     if(type==='Sickle')hold(-.26,-.09+.17*lift,.20+.17*drive,-.48,.87-1.0*drive,.25+.89*drive);
     if(type==='Sling')hold(-.22,.29+.018*loop,.105+.13*drive,0,1,.05);
    }else if(ranged){

     hold(s*(both||gun?.115:.167),-.15+.095*drive+(high?.13:0),both||gun?.185:.31,
      s*(id.includes('cone')?.54-.95*cut:.09),high?.95:gun?0:.63*(1-drive),1);
     if(type==='MagicStaff'){axis.y+=high?.5:.1;station=-.43;span=.24;axis.x+=.37;center.z=.147+mid.z;}
     if(type==='Spear'){axis.x=.44;span=.29;}
     if(!active){axis.set(s*.46,.65,.41);center=at(s*.245,-.17,.19)}
     if(id==='atk_harpoon_reel')center.z+=.09-.145*drive;
     if(gun){
      center=at(-.097,-.126+(high?.05:0),.196-.032*Math.sin(Math.PI*smooth((f-hit)/5)));
      axis.set(id.includes('cone')?.1+.34*(cut-.5):.11,high?.47:.022,1);
     }
    }else if(!active){
     hold(.26*s,-.19,.17,.61*s,.62,.49);
    }else if(block&&!id.includes('guard_')&&!both){
     const raise=id==='guard_break'?1-smooth(phase*1.6):Math.sin(Math.PI*phase);
     hold(-.235,-.19+.14*raise,.23+.076*raise,.75*raise-.3,.89,.41);
    }else if(sweep&&active){
     // Sweep with the rear hand near the butt. Otherwise the long
     // counterweight has to change sides through the trunk at mid-cut.
     if(type==='Spear'){station=-.786}
     if(type==='Scythe'){station=-.705}
     if(type==='GreataxeHammer'){station=.066;span=-.176}
     const x=(-1+2*smooth((f-hit+10)/20))*(1-reset);
     hold(s*(.08-.19*x),-.105,.285+.044*drive,-s*x*1.55,.23,1-.41*Math.abs(x));
     if(span>0){
      span=.107;center=at(.034-.095*x,-.128,.257);axis.y=.17;

     }
     if(id.includes('guard_')){center.x=mid.x-.194;center.y+=.19;axis.y=.52}
     }else if(type==='Spear'&&guard){
     hold(-.18,-.105,.268,1,.12,.08);
    }else if(type==='Spear'){
     hold(-.115,-.16+.08*drive,.135+.095*drive,.42,idle?.65:guard?.22:.23-.24*drive,guard?.4:1);
     if(!guard&&!idle){station=-.52;span=.298;}
    }else if(both){
     hold(-.066,-.125+.29*lift-.06*drive,.29,-.31,guard?.21:.95+.44*lift-1.17*drive,guard?.52:.52-.53*lift+.42*drive);
     if(guard)axis.set(-1,.27,.08);
    }else if(/^weapon_/.test(id)){
     const progress=id==='weapon_draw'?phase:1-phase;
     const pull=smooth(progress/.59),turn=smooth((progress-.59)/.41);
     const tilt=-2.37+turn*2.91;
     hold(-.247,-.297+.409*pull-.273*turn,-.015+.39*pull-.118*turn,
          -.06-.26*turn-.82*Math.sin(Math.PI*turn),Math.cos(tilt),Math.sin(tilt));
    }else if(!idle&&active){
     const thrust=/dash|guard|dagger/.test(id)&&type!=='Axe';
     hold(-.228+.071*drive,-.137+(thrust?.08:.235)*lift+.048*drive,.22+(thrust?.155:.114)*drive,-.38+.42*drive,
       .87+.26*lift-(thrust?.88:1.12)*drive,.54-.43*lift+.53*drive);
    }
    axis.normalize();
    const across=new V(1,0,0);
    const edge=/^(Sword|Axe|GreataxeHammer|Dagger|Scythe|Greatsword)$/.test(type);
    if(edge&&!/^weapon_/.test(id)){
     if(sweep&&active)across.set(-s,0,0);
     else across.set(.12,-axis.z,axis.y);
    }
    if(type==='Sickle')across.set(.12,-axis.z,axis.y);
    if(type==='Boomerang')across.set(1,.6,0);
    across.addScaledVector(axis,-across.dot(axis)).normalize();
    const normal=across.clone().cross(axis);
    const hands=(span?[0,1]:[i]).map(j=>{
     const h=arms[j],g=profile(h.side,type);
     const dir=gun?normal.clone().negate():axis.clone().multiplyScalar(j&&span>0?-1:1);
     const align=new Q().setFromUnitVectors(g.axis,dir);
     const tangent=x=>x.addScaledVector(dir,-x.dot(dir)).normalize();
     const from=tangent(up.clone().applyQuaternion(align));
     const to=tangent(gun?new V(-h.s*.43,.15,.92):new V(-h.s*.27,-axis.z*.57,.82+axis.y*.35));
     const twist=Math.atan2(dir.dot(from.clone().cross(to)),from.dot(to));
     const q=new Q().setFromAxisAngle(dir,twist).multiply(align);
     const offset=axis.clone().multiplyScalar(j?span:0).sub(g.center.clone().applyQuaternion(q));
     return {...h,g,q,offset,dir,seed:q.clone(),angle:0,delta:axis.clone().multiplyScalar(j?span:0)};
    });
    // Keep the rear of a long implement outside the trunk, including
    // when both grips are in front of the character but the butt is not.
    const tail={Greatsword:-.35,GreataxeHammer:-.18,MagicStaff:-.61,Spear:-.84,
                Scythe:-.76,WarBanner:-.88,HeavyCrossbow:-.16,HarpoonGun:-.182}[type];
    const probes=tail?['Hips','Spine','Chest','UpperChest','Neck','Head'].map((key,i)=>[
     point(v.bones.get(key)),[.154,.15,.156,.158,.108,.141][i]+(/Gun|Crossbow/.test(type)?.021:0)
    ]):[];
    // Project the common shaft onto the intersection of the two reachable volumes.
    for(let pass=0;pass<32;pass++){
     if(pass===0||pass===3||pass===7)for(const h of hands){
      const target=center.clone().add(h.delta);
      const elbow=point(h.b),u=h.p.distanceTo(elbow),l=elbow.distanceTo(point(h.c));
      const rest=new V(h.s*.68,-1,-.32).normalize();
      function trial(angle,commit=false){
       const q=new Q().setFromAxisAngle(h.dir,angle).multiply(h.seed);
       const palm=h.g.center.clone().applyQuaternion(q);
       const fore=up.clone().applyQuaternion(q);
       const d=target.clone().sub(palm).sub(h.p),dist=d.length();
       const line=d.clone().normalize();
       const along=(u*u-l*l+dist*dist)/(2*Math.max(dist,.05));
       const height=Math.sqrt(Math.max(.001,u*u-along*along));
       const natural=rest.clone().addScaledVector(line,-rest.dot(line)).normalize();
       const desired=d.clone().addScaledVector(fore,-l).addScaledVector(line,-along);
       const pole=desired.clone().addScaledVector(natural,.053);
       pole.addScaledVector(line,-line.dot(pole)).normalize();
       const residual=desired.addScaledVector(pole,-height).lengthSq();
       if(commit){
        h.q=q;h.angle=angle;h.pole=pole;
        h.offset=h.delta.clone().sub(palm);
       }
       return residual+.007*(1-pole.dot(natural))+.0014*angle*angle+4*Math.max(0,dist-h.reach)**2;
      }
      let sum=0,total=0;
      for(let n=-10;n<=10;n++){
       const angle=n*.20;
       const w=Math.exp(-trial(angle)/.006);
       total+=w;sum+=w*angle;
      }
      trial(sum/total,true);
     }
     for(const [p,r] of probes){
      const offset=center.clone().sub(p);
      offset.addScaledVector(axis,Math.max(tail-station,-offset.dot(axis)));
      const d=offset.length();
      if(d<r){
       if(sweep&&span>0){center.z+=r-d;}
       else center.addScaledVector(offset,r/Math.max(d,.0001)-1);
      }
     }
     for(const h of hands){
     const d=center.clone().add(h.offset).sub(h.p),length=d.length();
     if(length<.067)center.addScaledVector(d,.067/Math.max(.00001,length)-1);
     if(length>h.reach)center.addScaledVector(d,h.reach/length-1);
     }
    }
    for(const h of hands){
     h.w=center.clone().add(h.offset);
     solve(v,h,save);
     const weight=type==='Boomerang'?id.endsWith('throw')?1-smooth((f-hit+1)/3):smooth((f-hit+3)/4):1;
     for(const [key,q] of Object.entries(h.g.bones)){
      const b=v.bones.get(key);save(b);b.quaternion.slerp(new Q().fromArray(q),weight);
     }
     const station418=station+(h.s>0?span:0);
     const target=center.clone().addScaledVector(axis,station418-station);
     gear.gaps.push(h.c.localToWorld(h.g.center.clone()).distanceTo(target));
     if(weight>.999)gear.contacts.push({obj,side:h.side,station:station418,gun,target,diameter:obj.children.find(m=>m.name==='binding').geometry.parameters.radiusTop*2000});
    }
    obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(across,axis,normal));
    obj.position.copy(center).addScaledVector(axis,-station);
    if(gun)obj.rotateX(-Math.PI/2);
    if(/^weapon_/.test(id)){
     const sheath=v.aux418.getObjectByName('WeaponScabbard');
     const pull=smooth((id==='weapon_draw'?phase:1-phase)/.59);
     const tilt=-2.37;
     const down=new V(-.06,Math.cos(tilt),Math.sin(tilt)).normalize();
     const mouth=at(-.247,-.297,-.015).addScaledVector(down,.139+.285*pull);
     sheath.position.copy(mouth).addScaledVector(down,.382);
     sheath.quaternion.setFromUnitVectors(up,down.negate());
     sheath.scale.set(1.62,1,1.31);
    }
    function stretch(m,a,b,length){
     const delta=b.clone().sub(a);
     m.position.copy(a).lerp(b,.5);m.scale.y=delta.length()/length;
     m.quaternion.setFromUnitVectors(up,delta.normalize());
    }
    if(type==='Sling'){
     // Only the sling and pouch rotate around the anchored wrist.
     const angle=(Math.min(f,hit)-hit)*Math.PI/6-Math.PI/2;
     const dir=new V(Math.sin(angle),.072,Math.cos(angle)).normalize();
     const body=obj.getObjectByName('Drive'),stone=obj.getObjectByName('stone');
     body.quaternion.setFromUnitVectors(up,dir);body.position.copy(dir).multiplyScalar(.073).addScaledVector(up,.074);
     stone.position.copy(body.position).addScaledVector(dir,.456);
     stone.position.z+=Math.max(0,f-hit)*.19;
     stone.visible=f<hit+9;
    }
    if(type==='Boomerang'){
     const out=id.endsWith('throw'),age=(f-hit)/30;
     const flight=out?Math.max(0,age):Math.max(0,-age);
     obj.rotateZ((out?1:-1)*flight*16);
     obj.position.z+=flight*4;obj.position.y+=flight*.7;
    }
    if(type==='Sickle'){
     const weight=obj.getObjectByName('weight');
     const start=new V(0,-.215,0);
     const dest=new V(-.4+.7*cut,.1+.12*lift,.18+1.13*drive).applyQuaternion(obj.quaternion.clone().invert());
     weight.position.copy(start).add(dest);
     stretch(obj.getObjectByName('chain'),start,weight.position,.1);
     const h=arms[1];
     h.w=at(.235,-.17,.18);
     h.q=new Q().setFromUnitVectors(up,new V(.22,-.4,.89).normalize());
     solve(v,h,save);
    }
    if(bow){
     const h=arms[0],rel=idle?0:smooth((f-hit)/2);
     const draw=idle?.8:smooth((f-1)/Math.max(2,hit-3));
     const aim=normal.clone(),anchor=point(v.bones.get('Head')).add(new V(-.095,.032,.091));
     const anchorPoint=center.clone().addScaledVector(axis,.082).addScaledVector(across,-.024).addScaledVector(aim,-.17);
     const nock=anchorPoint.clone().lerp(anchor,draw);
     if(!high)nock.y=anchorPoint.y;
     else nock.y=anchorPoint.y-.082*draw;
     const grip=profiles.Right['24'];
     const dir=axis.clone();
     const align=new Q().setFromUnitVectors(up.clone().applyQuaternion(new Q().fromArray(grip.quaternion)),dir);
     const tangent=up.clone().applyQuaternion(align).addScaledVector(dir,-up.clone().applyQuaternion(align).dot(dir)).normalize();
     const q=new Q().setFromAxisAngle(dir,Math.atan2(dir.dot(tangent.clone().cross(aim)),tangent.dot(aim))).multiply(align);
     h.q=q;h.w=nock.clone().sub(new V().fromArray(grip.position).applyQuaternion(q));
     h.w.addScaledVector(across,-.054*rel).addScaledVector(aim,-.055*rel);
     solve(v,h,save);
     for(const [key,angle] of Object.entries(grip.bones)){
      const b=v.bones.get(key);save(b);
      // Let the index and middle fingers hold the string. Open the hook at release.
      const hook=/Index|Middle/.test(key),weight=hook?1-rel:.68*(1-.72*rel);
      b.quaternion.slerp(new Q().fromArray(angle),weight);
     }
     obj.updateMatrixWorld(true);
     const held=h.c.localToWorld(new V().fromArray(grip.position).add(new V(-.016,.009,-.008)));
     const drawn=obj.worldToLocal(held.lerp(anchorPoint,rel));
     let sign=-1;
     for(const m of obj.children)if(m.name==='string'){
      stretch(m,new V(0,.625*sign,-.17),drawn,.625);sign*=-1;
     }
     const arrow=obj.getObjectByName('arrow');
     arrow.position.copy(drawn);
     arrow.quaternion.setFromUnitVectors(new V(0,0,1),new V(-.024,.082,0).sub(drawn).normalize());
     arrow.translateZ(.294*Math.max(0,f-hit));
     arrow.visible=idle||f<hit+7;
    }
   }
   fitGloves(v,gear);
   v.clone.updateMatrixWorld(true);
  };
 })();
