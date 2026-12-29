"""Only the mixer owns continuity. No filler clips or extra gait cycles."""

from motion807_stage import once


def controls(ui):
    ui = once(
        ui,
        "    guard:symbols.block,idle:symbols.long,",
        """    guard:symbols.block,idle:symbols.long,crouch:'M1 10H11M2 3L6 7L10 3M6 7V1',""",
    )
    ui = once(
        ui,
        " const presets={",
        """ const presets={
  '重錘起步與煞停':'adv_axe_hammer_2h_idle adv_axe_hammer_2h_walk adv_axe_hammer_2h_run adv_axe_hammer_2h_idle',
  '大劍起跳與蹲起':'adv_sword_2h_idle adv_sword_2h_jump adv_sword_2h_idle adv_sword_2h_crouch adv_sword_2h_idle',
  '雙持閃避與衝刺':'adv_dual_idle adv_dual_roll adv_dual_idle atk_dash_r atk_dash_l adv_dual_idle',
  '劍盾進退':'adv_sword_shield_guard_idle adv_sword_shield_guard_run adv_sword_shield_guard_idle adv_sword_shield_guard_roll adv_sword_shield_guard_idle',
  '步槍轉位':'adv_ranged_line_idle adv_ranged_line_walk adv_ranged_line_crouch adv_ranged_line_idle def_ranged_line_block adv_ranged_line_idle',
  '長槍重心轉換':'adv_spear_2h_idle adv_spear_2h_run atk_spear_2h_dash adv_spear_2h_idle def_spear_2h_block',""",
    )
    # Preserve direct selection through normal UI, including saved variants.
    return once(
        ui,
        "  return originalSelectMotion(id);",
        """  const here=views[0],dest=asset?.actualClips.get(id);
  const from=weaponAction(here?.clip?.name),to=weaponAction(dest?.name);
  if(!selectingStep&&!window.choosingGear&&!window.trial&&!window.freeze&&
     from&&to&&from.stem===to.stem&&here.clip!==dest&&
     (from.adventure||to.adventure)&&fixed?.launch810?.(id))return;
  return originalSelectMotion(id);""",
    )


def mixer(js):
    js = once(
        js,
        "if(k==='hammer')g.translate(0,-0.198,0);",
        "if(k==='hammer'&&key!=='chr_wpn_axe_hammer_2h_idle')g.translate(0,-0.198,0);",
    )
    # A stride leaving locomotion decelerates from the *current* phase. The
    # previous code restarted at phase zero even midway through a step.
    js = once(
        js,
        "  const span=Math.min(stride ? .27 : .20,next.duration*.35);",
        """  const settle=/^chr_adv_.*_(idle|crouch)(?:_short)?$/.test(next.name)||
    /^chr_adv_.*_(idle|crouch)(?:_short)?$/.test(prev.name);
  const span=Math.min(settle ? .34 : stride ? .27 : .20,next.duration*.35);""",
    )
    js = once(
        js,
        "  origin808(v,prev,next,mix);",
        """  mix.from812=old.time;
  mix.exit812=stride&&!/^chr_adv_.*_(walk|run)(?:_short)?$/.test(next.name);
  origin808(v,prev,next,mix);""",
    )
    js = once(
        js,
        " if(mix.stride)mix.old.time=local%oldClip.duration;",
        """ if(mix.stride){
  const step=mix.exit812?local*(1-u+u*u/3):local;
  mix.old.time=(mix.from812+step)%oldClip.duration;
 }""",
    )
    js = once(
        js,
        " const weight=smoothMotion(u);\n const oldClip",
        " const weight=blend812(u);\n const oldClip",
    )
    js = once(
        js,
        "function origin808(v,prev,next,mix){",
        """function blend812(u){return u*u*u*(10+u*(6*u-15))}
function origin808(v,prev,next,mix){""",
    )
    js = once(
        js,
        "  const alpha=u>=1-1e-6?1:smoothMotion(u);",
        "  const alpha=u>=1-1e-6?1:blend812(u);",
    )
    js = once(
        js,
        " const dz=to.values[2]-from.values[from.values.length-1];\n if(!Number.isFinite(dz)||Math.abs(dz)<=.35)return;",
        """ const p=v.bones.get('Hips').position;
 const dz=to.values[2]-p.z,dx=to.values[0]-p.x;
 if(!Number.isFinite(dz+dx)||Math.hypot(dx,dz)<=.35)return;""",
    )
    js = once(
        js,
        "mix.origin808=new THREE.Vector3(0,0,dz)",
        "mix.origin808=new THREE.Vector3(dx,0,dz)",
    )
    # Extend framing only for long weapons, lateral travel and airborne arcs.
    # Keep user zoom and orbit. The correction inherits both animation weights.
    js = once(
        js,
        " function sample(v,t){\n  commit799();",
        """ function frame812(v,aspect){
  frameCamera(v,aspect);
  if(state.part!=='full'||v.garmentMeshes.length||alignedCamera)return;
  const mix=v.sequenceMix,w=mix?.old.getEffectiveWeight()||0;
  let scale=0,lift=0,track=0;
  function add(c,s){
   const a=window.armed803?.menu[c.name];
   if(!a||!s)return;
   const jump=a.mode==='jump',roll=a.mode==='roll';
   const guard=a.family==='heavy'&&['guard','block','parry'].includes(a.mode);
   const wheel=c.name.startsWith('chr_atk_dual_flurry');
   scale+=s*(wheel?.72:guard?.42:jump||roll?.34:0);
   lift+=s*(wheel?.62:guard?.34:jump?.23:0);
   track+=s*(roll?1:0);
  }
  add(v.clip,1-w);
  if(w)add(mix.old.getClip(),w);
  if(scale)v.camera.translateZ(scale*v.camera.position.distanceTo(asset.center));
  v.camera.position.y+=lift;
  if(track)v.camera.position.x+=track*v.bones.get('Hips').position.x;
 }
 function sample(v,t){
  commit799();""",
    )
    assert js.count("frameCamera(v,rect.width/rect.height);") == 2
    return js.replace(
        "frameCamera(v,rect.width/rect.height);", "frame812(v,rect.width/rect.height);"
    )
