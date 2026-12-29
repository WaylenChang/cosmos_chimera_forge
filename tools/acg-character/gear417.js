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
  const sizes={...SIZES417,Pickaxe:[35,.105,-.185],GreataxeHammer:[35,-.21,.025],
   Longbow:[30,0],HeavyCrossbow:[35,0],HarpoonGun:[35,0],Blowgun:[24,0],
   Sickle:[31,-.01],Sling:[24,0],Shield:[30,0]};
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
  function load(type){
   if(models.has(type))return models.get(type).clone(true);
   const root=new THREE.Group();

   new THREE.GLTFLoader().parse(Uint8Array.from(atob(media[type]),c=>c.charCodeAt(0)).buffer,'',
    g=>{root.add(g.scene);models.set(type,root)},e=>{throw e});
   return root;
  }
  // Runtime-only families have no matching GLB in the fitting archive.
  function make(type){
   const group=new THREE.Group();
   group.name=type;
   const gold=0xf3b257,steel=0x63719a,wood=0x803c2d,cord=0xf7e6c6;
   function part(a,b,r,color,end=r){
    const d=b.clone().sub(a);
    const m=new THREE.Mesh(new THREE.CylinderGeometry(end,r,d.length(),12),new THREE.MeshStandardMaterial({color,metalness:color===gold?.5:.15,roughness:.48}));
    m.position.copy(a).lerp(b,.5);m.quaternion.setFromUnitVectors(up,d.normalize());group.add(m);return m;
   }
   function shaft(a,b,r,c){part(new V(0,a,0),new V(0,b,0),r,c)}
   if(media[type])group.add(load(type));
   else if(type==='GreataxeHammer'){
    const model=load('Axe');model.position.y=.21;model.scale.setScalar(1.32);group.add(model);
    shaft(-.36,.35,.018,wood);shaft(-.38,-.345,.027,gold);
   }else if(type==='Longbow'){
    shaft(-.1,.1,.015,wood);
    for(const s of [-1,1]){
     const a=new V(0,.1*s,0),b=new V(0,.39*s,.06),c=new V(0,.68*s,-.14);
     part(a,b,.023,gold,.016);part(b,c,.016,steel,.009);
     part(c,new V(0,0,-.14),.002,cord).name='string';
    }
   }else if(type==='Blowgun'){
    shaft(-.17,.52,.012,steel);for(const h of [-.17,.08,.48])shaft(h,h+.035,.015,gold);
   }else if(type==='Sickle'||type==='Sling'){
    if(type==='Sickle')group.add(load('ForageSickle'));
    else shaft(-.06,.06,.012,wood);
    for(const s of [-1,1])part(new V(0,.04,0),new V(s*.022,.51,0),.004,cord);
    shaft(.49,.56,.035,steel);
   }else{
    shaft(-.22,.48,.04,wood);shaft(-.065,.065,.018,wood);shaft(.38,.52,.052,gold);
    if(type==='HeavyCrossbow')for(const s of [-1,1]){
     part(new V(0,.35,0),new V(.36*s,.2,0),.027,steel,.012);
     part(new V(.36*s,.2,0),new V(0,-.07,0),.003,cord);
    }
    part(new V(0,.45,0),new V(0,.7,0),.024,steel,.001);
   }
   return group;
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
   const pole=new V(s*.78,-1,-.46);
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
   const label=items.map(m=>names[m.name]+(media[m.name]?'':'（示意）')).join(' ＋ ');
   return v.gear417={id,group,items,label};
  }
  function profile(side,type){
   const mm=sizes[type][0],key=[24,30,35,40].reduce((a,b)=>Math.abs(a-mm)<Math.abs(b-mm)?a:b);
   const g=profiles[side][key];
   return {center:new V().fromArray(g.position),axis:up.clone().applyQuaternion(new Q().fromArray(g.quaternion)),bones:g.bones};
  }
  return function(v,t,save){
   const id=v.clip?.name?.slice(4)||'';
   const types=prop.value==='auto'&&['body','dressed'].includes(state.layer)&&kit(id);
   const gear=mount(v,id,types);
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
     m.travel417=transform;
    }
   }
   if(!gear){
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
   const high=id.endsWith('arc');
   gear.gaps=[];
   for(const obj of gear.items){
    const type=obj.name,i=types[0]===type&&gear.items.indexOf(obj)===0?0:1;
    const {s,p,c}=arms[i],both=!!shared;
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
     hold(-.105+.07*loop,-.255,.24+.048*Math.cos(6.283*phase),.14,-.85,.60);
     gear.group.children.at(-1).position.copy(at(-.06,-.67,.43));
    }else if(type==='ForageSickle'){
     center.copy(point(c)).add(new V(-.035,-.025,.04));axis.set(.12,-.71,.83);
    }else if(type==='FishingRod'){
     const cast=id==='fish_cast',pull=id==='fish_reel';
     hold(-.11,-.196+(cast?.19*lift:pull?.14*drive:.014*loop),.29,-.24,
      cast?1.1+lift-.91*drive:.43+.08*loop+(pull?.68*drive:0),cast?.64-1.18*lift+.46*drive:1);
    }else if(bow){
     hold(.095,-.005+(high?.12:0),.394,.09,1,high?-.34:0);
    }else if(type==='Blowgun'){
     center=head.clone().add(new V(-.028,.015,.268));axis.set(0,.04,1);
    }else if(type==='WarBanner'){
     hold(-.12,-.08-.23*drive,.29,-.26*(1-drive),1,.28*(1-drive));
     center.y=Math.max(.88,center.y);
    }else if(type==='Boomerang'||type==='Sickle'||type==='Sling'){
     const spin=f*Math.PI/5;
     hold(-.26,-.16+.14*drive,.185+.16*drive,-.5,1,.44);
     if(type==='Sickle')hold(-.26,-.09+.17*lift,.20+.17*drive,-.48,.87-1.0*drive,.25+.89*drive);
     if(type==='Sling')hold(-.23,.26,.09,Math.cos(spin),.2,Math.sin(spin));
    }else if(ranged){
     const gun=/Crossbow|Gun/.test(type);
     hold(s*(both||gun?.115:.167),-.15+.095*drive+(high?.13:0),both||gun?.185:.31,
      s*(id.includes('cone')?.54-.95*cut:.09),high?.95:gun?0:.63*(1-drive),1);
     if(type==='MagicStaff')axis.y+=.50;
     if(type==='Spear'){axis.x=.44;span=.35;}
     if(!active){axis.set(s*.46,.65,.41);center=at(s*.245,-.17,.19)}
     if(id==='atk_harpoon_reel')center.z+=.09-.145*drive;
     if(gun){
      span=.18;
      axis.x=id.includes('cone')?.12+.32*(cut-.5):.12;
     }
    }else if(!active){
     hold(.26*s,-.19,.17,.61*s,.62,.49);
    }else if(block&&!id.includes('guard_')&&!both){
     const raise=id==='guard_break'?1-smooth(phase*1.6):Math.sin(Math.PI*phase);
     hold(-.235,-.19+.14*raise,.23+.076*raise,.75*raise-.3,.89,.41);
    }else if(sweep&&active){
     // Sweep with the rear hand near the butt. Otherwise the long
     // counterweight has to change sides through the trunk at mid-cut.
     if(type==='Spear'){station=-.782}
     if(type==='Scythe'){station=-.702}
     if(type==='GreataxeHammer'){station=-.32}
     const x=(-1+2*cut)*(1-reset);
     hold(s*(.08-.19*x),-.105,.285+.044*drive,-s*x*1.55,.23,1-.41*Math.abs(x));
     if(span>0){
      span=.117;center=at(-.065*x,-.105,.275);axis.y=-.045;
      if(type==='GreataxeHammer'){station=-.183;span=-.137;center.x-=.065;}
     }
     if(id.includes('guard_')){center.x=mid.x-.194;center.y+=.19;axis.y=.52}
    }else if(type==='Spear'){
     hold(-.115,-.16+.08*drive,.135+.095*drive,.42,idle?.65:guard?.22:.23-.24*drive,guard?.4:1);
     if(!guard&&!idle)span=.355;
    }else if(both){
     hold(-.066,-.125+.29*lift-.06*drive,.29,-.31,guard?.21:.95+.44*lift-1.17*drive,guard?.52:.52-.53*lift+.42*drive);
     if(guard)axis.x=-1;
    }else if(/^weapon_/.test(id)){
     const a=smooth((id==='weapon_draw'?phase:1-phase)*1.35);
     hold(-.245,-.32+.19*a,.06+.19*a,-.38,-1+1.79*a,.15+.72*a);
    }else if(!idle&&active){
     const thrust=/dash|guard|dagger/.test(id);
     hold(-.228+.071*drive,-.137+(thrust?.08:.235)*lift+.048*drive,.22+.155*drive,-.38+.42*drive,
       .87+.26*lift-(thrust?.88:1.12)*drive,.54-.43*lift+.53*drive);
    }
    axis.normalize();
    const hands=(span?[0,1]:[i]).map(j=>{
     const h=arms[j],g=profile(h.side,type);
     const dir=axis.clone().multiplyScalar(j&&span>0?-1:1);
     const align=new Q().setFromUnitVectors(g.axis,dir);
     const tangent=x=>x.addScaledVector(dir,-x.dot(dir)).normalize();
     const from=tangent(up.clone().applyQuaternion(align));
     const to=tangent(new V(-h.s*.18,-axis.z*.65,.82+axis.y*.35));
     const twist=Math.atan2(dir.dot(from.clone().cross(to)),from.dot(to));
     const q=new Q().setFromAxisAngle(dir,twist).multiply(align);
     const offset=axis.clone().multiplyScalar(j?span:0).sub(g.center.clone().applyQuaternion(q));
     return {...h,g,q,offset};
    });
    // Keep the rear of a long implement outside the trunk, including
    // when both grips are in front of the character but the butt is not.
    const tail={Greatsword:-.35,GreataxeHammer:-.38,MagicStaff:-.61,Spear:-.84,
                Scythe:-.76,WarBanner:-.88,HeavyCrossbow:-.22,HarpoonGun:-.22}[type];
    const probes=tail?['Hips','Spine','Chest','UpperChest','Neck','Head'].map((key,i)=>[
     point(v.bones.get(key)),[.154,.15,.156,.158,.108,.141][i]+(/Gun|Crossbow/.test(type)?.021:0)
    ]):[];
    // Project the common shaft onto the intersection of the two reachable volumes.
    for(let pass=0;pass<24;pass++){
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
     gear.gaps.push(h.c.localToWorld(h.g.center.clone()).distanceTo(center.clone().addScaledVector(axis,h.s>0?span:0)));
    }
    const x=new V(1,0,0);
    if(type==='Axe'||type==='GreataxeHammer'||type==='Scythe')x.set(.27,-axis.z,axis.y);
    x.addScaledVector(axis,-x.dot(axis)).normalize();
    obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,axis,x.clone().cross(axis)));
    obj.position.copy(center).addScaledVector(axis,-station);
    if(type==='Shield')obj.position.z+=.047;
    if(type==='Boomerang'){
     const age=(f-hit)/30;
     const flight=id.endsWith('throw')?Math.max(0,age):Math.max(0,-age);
     obj.rotateY(flight*16);obj.position.addScaledVector(x,-.22);
     obj.position.z+=flight*4;obj.position.y+=flight*.7;
    }
    if(type==='Sickle'){
     const h=arms[1];
     h.w=at(.235,-.17,.18);
     h.q=new Q().setFromUnitVectors(up,new V(.22,-.4,.89).normalize());
     solve(v,h,save);
    }
    if(bow){
     const h=arms[0],rel=idle?0:smooth((f-hit)/4);
     h.w=at(-.115,-.01,.14+.095*rel);h.q=rot(h.c);
     solve(v,h,save);obj.updateMatrixWorld(true);
     const draw=obj.worldToLocal(point(h.c).add(new V(.036,0,.04))).lerp(new V(0,0,-.14),rel);
     let sign=-1;
     for(const m of obj.children)if(m.name==='string'){
      const end=new V(0,.68*sign,-.14),delta=draw.clone().sub(end);
      m.position.copy(end).lerp(draw,.5);m.scale.y=delta.length()/.68;
      m.quaternion.setFromUnitVectors(up,delta.normalize());sign*=-1;
     }
    }
   }
   v.clone.updateMatrixWorld(true);
  };
 })();
