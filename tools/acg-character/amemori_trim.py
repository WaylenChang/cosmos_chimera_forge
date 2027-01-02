"""Fit Amemori's hanging accessories on the mounted lab rig only."""


def fit_trim(player, lab):
    def edit(old, new):
        nonlocal player
        if player.count(old) != 1:
            raise ValueError(f"Unexpected hanging trim hook: {old[:70]}")
        player = player.replace(old, new)

    edit(
        "const ear152 =",
        """const trim153 = hair151 && !['c151','c152'].includes(new URLSearchParams(location.search).get('trim')) && new URLSearchParams(location.search).get('ear')!=='c151';
const ear152 =""",
    )
    # The embroidered tail and its edge need a common hinge with the upper ribbon.
    edit(
        "p.setX(i,p.getX(i)-.049*f);",
        """if(trim153){
     const free=1-smooth26(1.445,1.513,p.getY(i));
     p.setX(i,p.getX(i)-(.010+.036*free)*f);
     p.setY(i,p.getY(i)-.009*(1-free));
     p.setZ(i,p.getZ(i)-.003*(1-free));
    }else p.setX(i,p.getX(i)-.049*f);""",
    )
    edit(
        "   add(m,'bow'+j,base==='Ribbon binding',j===3?.128:.076,25,.022,.059);",
        """   if(trim153)add(m,'bow2',n==='Ribbon binding.002',.142,19,.035,.059);
   else add(m,'bow'+j,base==='Ribbon binding',j===3?.128:.076,25,.022,.059);""",
    )
    # Shape the sewn top before the existing waist solver captures its rest rows.
    edit(
        "   if(slot==='bottoms'&&['Hip pocket','Pocket binding','Pocket flap'].includes(base))",
        """   if(trim153 && slot==='bottoms' && n==='Pennant'){
    place61(m,v=>{
     const pin=S(.933,1.018,v.y);
     v.x-=.046*pin;v.y+=.038*pin;v.z+=.011*pin;
    });
   }
   if(slot==='bottoms'&&['Hip pocket','Pocket binding','Pocket flap'].includes(base))""",
    )
    edit(
        "function mount85(view,state){",
        (lab / "hanging-trim.js").read_text(encoding="utf8")
        + "\nfunction mount85(view,state){",
    )
    edit(
        " const head=state.streams.get('hair');",
        """ const head=state.streams.get('hair');
 const trim=trim153?mountTrim153(view,bob85,skin):null;""",
    )
    edit(
        "  if(['middle','pack'].includes(slot)&&['Tassel tie'",
        """  if(trim?.owns(m))continue;
  if(['middle','pack'].includes(slot)&&['Tassel tie'""",
    )
    edit(
        "   const frame=head.matrix(),inverse=",
        """   trim?.advance(dt,changed?-1:dt);
   const frame=head.matrix(),inverse=""",
    )
    edit(
        " return {groups,pieces,hairNodes:hair,restore,",
        """ return {groups,pieces,hairNodes:hair,restore,trim,""",
    )
    edit(
        "  if(!drawn)return;\n  for(const {g,p,rest,normal} of pieces)",
        """  trim?.restore();
  if(!drawn)return;
  for(const {g,p,rest,normal} of pieces)""",
    )
    edit(
        "   for(const {m,g,source} of pieces){if(g!==source)",
        """   trim?.dispose();
   for(const {m,g,source} of pieces){if(g!==source)""",
    )
    edit(
        "   lower();\n   window.phase105('skirt415');",
        """   lower();
   view.fabric26.swing85.trim?.draw();
   window.phase105('skirt415');""",
    )
    return player
