"""Keep motion pickers laid out and stage common props before live use."""

from motion807_stage import once


def changes(js, ui):
    # The picker contains two copies of each SVG control. Rebuilding both
    # layout trees while weapons change can cost an entire fixed tick.
    ui = once(
        ui,
        " const panels=mainTabs.map(",
        """ const pickerStyle814=document.createElement('style');
 pickerStyle814.textContent=`
 #rack #roomPanel0[hidden],#rack #roomPanel2[hidden]{
  position:absolute;top:0;left:0;width:100%;height:0;overflow:clip;
  contain:strict;opacity:0;pointer-events:none;
 }
 #rack #roomPanel0[hidden]{display:block!important}
 #rack #roomPanel2[hidden]{display:flex!important;flex-direction:column}
 #rack .weaponGrip>details[open]{content-visibility:auto;contain-intrinsic-block-size:auto 250px}
 `;
 document.head.append(pickerStyle814);
 const panels=mainTabs.map(""",
    )
    ui = once(
        ui,
        "   panel.hidden=i!==index;",
        """   panel.inert=i!==index;
   panel.hidden=i!==index;""",
    )
    # No poses are sampled here. Use the normal per-clip prop constructor,
    # including the selected grip variant. Only stage the common bindings.
    js = once(
        js,
        "(sword_2h|axe_hammer_2h|axe_2h|spear_2h|ranged_line)_(idle|crouch|walk|run|front|sweep|block)$",
        "(sword_2h|axe_hammer_2h|axe_2h|spear_2h|ranged_line|banner_2h|dual|sword_1h)_(idle|watch|crouch|walk|run|front|sweep|block|dash|roll|flurry|jump|guard|parry)$",
    )
    # Bind once per weapon stance. The dynamic grip values are still filled
    # by gesture805 on entry and the mixer still starts at the live tick.
    js = once(
        js,
        "     actor.mixer.clipAction(gesture805(actor,'sheathe',tool813));",
        """     const warmed814=new Set();
     for(const clip of actor.readyKits810.keys()){
      const tool=equipment805[clip.name],key=tool.right+'/'+tool.left;
      if(warmed814.has(key))continue;
      warmed814.add(key);
      for(const kind of ['draw','sheathe'])actor.mixer.clipAction(gesture805(actor,kind,tool));
     }
     actor.mixer.clipAction(gesture805(actor,'sheathe',tool813));""",
    )
    return frame(js), ui


def frame(js):
    return once(
        js,
        "jump?.41:roll?.34:carry?.23:0",
        "jump?(carry?.55:.41):roll?.34:carry?(a.mode==='crouch'?.39:.23):0",
    )
