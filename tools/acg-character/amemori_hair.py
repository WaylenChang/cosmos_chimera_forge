"""Amemori C151 fitting study. Preserve the pinned C150 model and player."""

import json

# Linear RGB. Keep the orange accent on its original material.
PALETTE = {
    "Chignon base": [0.0648033, 0.0343398, 0.0781874],
    "Topknot": [0.0648033, 0.0343398, 0.0781874],
    "Silk lock": {
        "Aubergine": [0.0595112, 0.0295568, 0.0742136],
        "Blackcurrant": [0.0802198, 0.0409152, 0.0865005],
        "Heather silk": [0.0886556, 0.0481718, 0.0998987],
        "Damson": [0.0722719, 0.0368895, 0.0865005],
        "Mauve": [0.0886556, 0.0466651, 0.0998987],
        "Mulberry": [0.0802198, 0.0409152, 0.0886556],
    },
    "Fiber light": [0.184475, 0.0953075, 0.1651322],
    "Ink separation": [0.0331048, 0.0159963, 0.0466651],
    "Ribbon of light": [0.4072402, 0.1878208, 0.3094689],
}


def refine(s):
    """Stage C151 on the lab copy only. Use ?hair=c150 for a same-origin control."""
    header = """
const hair151 = new URLSearchParams(location.search).get('hair') !== 'c150';
const hairTones151 = %s;
function tint151(mesh, material) {
 const name = (mesh.userData.name || mesh.name).split('.')[0];
 const tone = hairTones151[name];
 const rgb = Array.isArray(tone) ? tone : tone?.[material.name];
 if (!rgb) throw Error('Unexpected Amemori hair: '+name+' / '+material.name);
 material.color.fromArray(rgb);
 material.emissive.setRGB(0,0,0);
}
""" % json.dumps(PALETTE)

    def edit(a, b):
        nonlocal s
        if s.count(a) != 1:
            raise ValueError(a)
        s = s.replace(a, b)

    # Reuse the player's per-lock material copies. The cap shares its source with the eyes.
    edit(
        "const base=prior.color.toArray();",
        """if(hair151 && role==='amemori_sumiha' && prior.name!=='Persimmon') tint151(mesh,mat);
 const base=mat.color.toArray();""",
    )
    edit(
        "cap.add(group);",
        """cap.add(group);
 const originalCap=cap.material;
 if(rain && hair151){
  cap.material=originalCap.clone();
  tint151(cap,cap.material);
  group.userData.reviewLayer='hair';
 }""",
    )
    edit(
        "dispose(){cap.remove(group);geo.dispose();mat.dispose()}",
        """dispose(){
   if(rain && hair151){cap.material.dispose();cap.material=originalCap}
   cap.remove(group);geo.dispose();mat.dispose()
  }""",
    )
    edit(":[.078,.034,.078];", ":hair151?[.087,.044,.101]:[.078,.034,.078];")
    edit("rain?[112,116,112]", "rain?(hair151?[101,107,100]:[112,116,112])")
    edit(
        "const lift=(rain?9:yeh?10-6*back:11)*fade",
        "const lift=(rain?(hair151?5:9):yeh?10-6*back:11)*fade-(rain&&hair151?17*S(.44,.83,t)+14*S(-.18,.38,d.z):0)",
    )
    # Continue the part into the tie with staggered roots buried under the fringe.
    start = s.index("  // Gather the temple sections")
    end = s.index(" }\n const geo=new T.BufferGeometry();", start)
    edit(
        s[start:end],
        """  if(hair151){
  for(const side of [-1,1]){
   const stagger=side*4;
   lock([[side*4,1612,60],[side*22,1641+stagger,48],[side*41,1660,17],
    [side*46,1669,-31],[side*32,1667,-71],[side*18,1656,-99]],24,8,1.01,[0,1555,-24]);
   lock([[side*16,1610,63],[side*49,1637,44],[side*71,1650+stagger,6],
    [side*72,1647,-41],[side*52,1658,-83],[side*22,1654,-103]],20,7,.96,[0,1555,-24]);
   lock([[side*51,1602,48],[side*82,1621,17],[side*95,1610,-38],
    [side*80,1612,-83],[side*51,1653,-114]],18,7,.91,[0,1572,-25]);
  }
  }else{
"""
        + s[start:end]
        + "  }\n",
    )
    edit(
        "const w=S(1.555,1.666,v.y);",
        "const w=hair151?S(1.534,1.624,v.y):S(1.555,1.666,v.y);",
    )
    edit(
        "v.x*=1-.29*w;v.z*=1-.56*w;",
        "v.x*=1-(hair151 ? .41 : .29)*w;v.z*=1-(hair151 ? .60 : .56)*w;",
    )
    edit(
        "if(mode==='PORCELAIN'&&asset",
        """if(hair151&&mode==='LOCKS'&&asset.model.userData.rainProfile==='amemori_sumiha'&&m.material.name!=='Persimmon')mode='AMEMORI_HAIR';
          if(mode==='PORCELAIN'&&asset""",
    )
    edit(
        "+'#define '+mode+",
        "+(mode==='AMEMORI_HAIR'?'#define LOCKS\\n':'')+'#define '+mode+",
    )
    edit(
        "paint *= 1.-.24*smoothstep(.77,1.,edge);",
        """paint *= 1.-.24*smoothstep(.77,1.,edge);
      #ifdef AMEMORI_HAIR
        float light = .38*smoothstep(-.68,.86,d)+.62*smoothstep(-.14,.14,d+.022*mark);
        float ribbon = 1.-smoothstep(.019,.066,abs(dot(Np,normalize(Lp+Vp))-.80+.019*mark));
        paint = pigment * mix(vec3(.66,.65,.71),vec3(1.10,1.062,1.082),light);
        paint += vec3(.020,.019,.025)+.008*mark;
        paint += vec3(.076,.060,.066)*(.42+.58*light)*ribbon*(.83+.28*mark);
        paint += vec3(.063,.055,.075)*smoothstep(.46,.9,edge)*smoothstep(.03,.82,d);
        paint *= 1.-.33*smoothstep(.71,.98,edge);
      #endif""",
    )
    return header + s
