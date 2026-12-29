"""Connect matching traversal and attack in the existing mixer, on the same physical actor."""

from motion807_stage import once, dumps


def connect(js, ui, routes):
    start = js.index(" const rollPairs802=new Map();")
    end = js.index(" action794.onchange=()=>", start)
    js = (
        js[:start]
        + """ const rollPairs802=new Map();
 for(const [key,row] of Object.entries(combat794)){
   if(row.mode!=='roll')continue;
   if(!['left','right','forward','backward'].includes(row.direction))throw Error('Missing roll direction '+key);
   const id=key.slice(8)+':'+row.direction+':'+Number(!row.adventure);
   if(rollPairs802.has(id))throw Error('Duplicate roll branch '+key);
   rollPairs802.set(id,key);
 }
 function rollChoice802(id,dir,attack){return rollPairs802.get(id+':'+dir+':'+Number(attack))}
"""
        + js[end:]
    )
    js = once(
        js,
        "function beginStep804(v,key,t){",
        """const routes815="""
        + dumps(routes)
        + """;
function continue815(v,next){
 const r=routes815[next.name];
 if(!r||r.from!==v.clip.name||v.sequenceMix||v.exchange805)return null;
 const now=v.mixer.existingAction(v.clip).time*30+1-r.offset;
 if(now<-.001||now>r.tick+.001)return null;
 return Math.max(0,now)/30;
}
function beginStep804(v,key,t){""",
    )
    js = once(
        js,
        " const joined=authored&&",
        """ const matched=continue815(v,next);
 const joined=matched!==null||authored&&""",
    )
    js = once(
        js,
        " v.sequenceStart=t;\n v.clip=next;",
        """ v.sequenceStart=t-(matched??0);
 if(matched!==null){
  const stats=window.playback96.stats;
  stats.links815=(stats.links815||0)+1;
  stats.last815={from:prev.name,to:next.name,local:matched*30};
 }
 v.clip=next;""",
    )
    js = once(
        js,
        "window.playback96={stats,stop,pump,",
        "window.playback96={stats,stop,pump,routes815,",
    )
    # A manual input past the common takeoff waits for the landing. Never
    # rewind into a second jump or inversion while airborne.
    js = once(
        js,
        "  if(!from?.adventure||from.stem!==to?.stem||!['idle','crouch'].includes(to.mode))return false;",
        """  if(!from?.adventure||from.stem!==to?.stem)return false;
  if(continue815(v,target)!==null)return false;
  if(!['idle','crouch'].includes(to?.mode)&&routes815[target.name]?.from!==v.clip.name)return false;""",
    )
    js = once(
        js,
        "   track+=s*(roll?1:0);",
        """   track+=s*(roll?1:0);
   if(a.direction&&jump){
    const hip=v.bones.get('Hips').position;
    v.camera.position.x+=s*hip.x*.72;
    v.camera.position.z+=s*hip.z*.72;
   }
   if(roll||a.mode==='sweep_l'||a.mode==='sweep_r'||a.mode==='rise'){
    scale+=s*(a.family==='heavy'?(a.stem==='banner_2h'?.82:.54):.18);
   }""",
    )
    ui = once(
        ui,
        " const presets={",
        """ const presets={
  '大劍蹲姿與潛行上撈':'adv_sword_2h_crouch atk_sword_2h_rise adv_sword_2h_sneak atk_sword_2h_sneak_rise adv_sword_2h_idle',
  '重錘前翻接擊':'adv_axe_hammer_2h_roll_forward atk_axe_hammer_2h_roll adv_axe_hammer_2h_idle',
  '雙持左右翻滾橫掃':'adv_dual_roll atk_dual_roll_left adv_dual_idle adv_dual_roll_right atk_dual_roll_right adv_dual_idle',
  '劍盾左右跳斬':'adv_sword_shield_guard_jump_left atk_sword_shield_guard_jump_left adv_sword_shield_guard_jump_right atk_sword_shield_guard_jump_right adv_sword_shield_guard_idle',
  '步槍後跳與後滾':'adv_ranged_line_jump_backward atk_ranged_line_jump_backward adv_ranged_line_roll_backward atk_ranged_line_roll_backward adv_ranged_line_idle',
  '大劍奔跑接擊':'adv_sword_2h_run atk_sword_2h_dash adv_sword_2h_idle atk_sword_2h_front',
  '長槍左右橫掃':'adv_spear_2h_idle atk_spear_2h_sweep_l adv_spear_2h_idle atk_spear_2h_sweep_r',""",
    )
    ui = once(
        ui,
        "  const duration=view.exchange805?.duration??view.clip.duration;",
        """  let duration=view.exchange805?.duration??view.clip.duration;
  if(!view.exchange805&&hasNextStep()){
   const e=sequenceEntry((sequenceIndex+1)%queue.length);
   const next=asset.actualClips.get(e?.key),r=fixed.routes815?.[next?.name];
   if(r?.from===view.clip.name){
    // Switch at the final identical knot. Give idle-to-strike its normal
    // breathing cycle, and sneak through the first low support step.
    if(weaponAction(view.clip.name)?.mode!=='idle'){
     duration=(r.offset+r.tick)/30;
     if(view.sequenceMix)return;
    }
   }
  }""",
    )
    from motion815_stage import TAG

    if TAG != "815":
        ui = once(
            ui,
            "from&&to&&from.stem===to.stem&&here.clip!==dest&&",
            "from&&to&&here.clip!==dest&&",
        )
        js = once(
            js,
            "if(kind!=='sheathe')delete current.launch810;",
            "if(kind!=='sheathe'&&kind!=='draw')delete current.launch810;",
        )
        js = once(
            js,
            "   v.launch810=key;",
            """   if(!this.queued806&&this.route805(v,target.name)){
    this.queued806=[v.clip,target];v.direct815=true;
   }
   v.launch810=key;""",
        )
        js = once(
            js,
            "   if(v)delete v.launch810;",
            "   if(v){delete v.launch810;delete v.direct815}",
        )
        js = once(
            js,
            "    if(kind!=='sheathe'&&kind!=='draw')delete current.launch810;",
            """    if(kind!=='sheathe'&&kind!=='draw'){
     delete current.launch810;
     if(current.direct815){
      window.playback96.queued806=null;delete current.direct815;
     }
    }""",
        )
        ui = once(
            ui,
            "    walk:'M3 10V2",
            """    rise:'M2 10Q10 10 10 1M6 4L10 1L12 5',
    sneak:'M1 10H11M2 5L6 8L10 5M6 7V2',
    left:'M11 6H1M5 2L1 6L5 10',right:'M1 6H11M7 2L11 6L7 10',
    forward:'M6 11V1M2 5L6 1L10 5',backward:'M6 1V11M2 7L6 11L10 7',
    walk:'M3 10V2""",
        )
        ui = once(
            ui,
            "   else weaponDetail=directions[phase]||directions[mark];",
            """   else weaponDetail=directions[phase]||directions[mark];
   const meta=weaponAction('chr_'+id);
   if(meta?.direction&&directions[meta.direction]){
    weaponDetail=directions[meta.direction];
    if(meta.mode==='jump')shape=icons.jump||shape;
    if(meta.mode==='roll')shape=icons.roll||shape;
   }""",
        )
    if TAG not in ("815", "815b"):
        # Only the current and previous option buckets need to change.
        js = once(
            js,
            "function filter803(stem){",
            """const buckets815=Array.from(action794.querySelectorAll('optgroup'),group=>{
  const rows=new Map();
  for(const option of group.children){
   const key=option.dataset.stem;
   if(!rows.has(key))rows.set(key,[]);
   rows.get(key).push(option);option.hidden=true;
  }
  return {group,rows};
});
function filter803(stem){""",
        )
        js = once(
            js,
            """  weapon803.value=stem;action794.dataset.stem=stem;
  for(const group of action794.children){
    if(group.tagName!=='OPTGROUP')continue;
    let count=0;
    for(const option of group.children){
      option.hidden=option.dataset.stem!==stem;
      if(!option.hidden)count++;
    }
    group.hidden=!count;
  }""",
            """  const prev=action794.dataset.stem;
  weapon803.value=stem;action794.dataset.stem=stem;
  for(const {group,rows} of buckets815){
    for(const option of rows.get(prev)||[])option.hidden=true;
    for(const option of rows.get(stem)||[])option.hidden=false;
    group.hidden=!rows.has(stem);
  }""",
        )
        # Both SVG trees remain laid out. Do not prepare additional weapons
        # or live physics states on a tab click.
        ui = once(
            ui,
            " const panels=mainTabs.map(",
            """ const sheets815=document.createElement('style');
 sheets815.textContent=`
 #rack #roomPanel0[hidden],#rack #roomPanel2[hidden]{
  position:absolute;top:0;left:0;width:100%;height:0;overflow:clip;
  contain:strict;opacity:0;pointer-events:none;
 }
 #rack #roomPanel0[hidden]{display:block!important}
 #rack #roomPanel2[hidden]{display:flex!important;flex-direction:column}
 #rack .weaponGrip>details[open]{content-visibility:auto;contain-intrinsic-block-size:auto 250px}
 `;
 document.head.append(sheets815);
 const panels=mainTabs.map(""",
        )
        ui = once(
            ui,
            "   panel.hidden=i!==index;",
            "   panel.inert=i!==index;panel.hidden=i!==index;",
        )
    if TAG in ("815d", "815e", "815f"):
        js = once(
            js,
            "a.mode==='crouch'?.39:.23",
            "['crouch','sneak'].includes(a.mode)?.54:.23",
        )
        js = once(
            js,
            "   if(a.direction&&jump){",
            """   if(roll&&(a.direction==='forward'||a.direction==='backward'))
    v.camera.position.z+=s*v.bones.get('Hips').position.z;
   if(a.direction&&jump){""",
        )
    if TAG == "815f":
        # Both armatures keep their original palm stations. The flurry rolls
        # the edge about its own longitudinal axis, independent of blade length.
        js = once(
            js,
            "   for(const obj of Object.values(v.kit613)) obj.updateWorldMatrix(true,false);",
            """   const offhand=v.kit613.left;
   if(data.edge815||offhand.userData.turned815){
    offhand.matrix.fromArray(data.left_mount);
    offhand.userData.turned815=!!data.edge815;
    if(data.edge815){
     const tick=v.mixer.existingAction(v.clip).time*30;
     const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*x*(10+x*(-15+6*x))};
     const turn=data.edge815==='finish'?1:smooth((tick-2)/16);
     const recovery=data.edge815==='start'?1:smooth((v.clip.duration*30-tick)/15);
     offhand.matrix.multiply(new THREE.Matrix4().makeRotationY(Math.PI*turn*recovery));
    }
    offhand.matrix.decompose(offhand.position,offhand.quaternion,offhand.scale);
   }
   for(const obj of Object.values(v.kit613)) obj.updateWorldMatrix(true,false);""",
        )
        ui = once(
            ui,
            "   panel.inert=i!==index;panel.hidden=i!==index;",
            "   panel.hidden=i!==index;",
        )
        ui = once(
            ui,
            "  contain:strict;opacity:0;pointer-events:none;",
            "  contain:strict;visibility:hidden;pointer-events:none;",
        )
        ui = once(
            ui,
            " #rack #roomPanel0[hidden]{display:block!important}",
            """ #rack #roomPanel0[hidden]{display:block!important}
 #rack #roomPanel0,#rack #roomPanel2{contain:layout style paint}
 #rack #roomPanel0[hidden] *,#rack #roomPanel2[hidden] *{visibility:hidden!important}""",
        )
    return js, ui
