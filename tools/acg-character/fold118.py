"""Generate separate folded-cuff trials. Keep the solved wrist and live load."""

from pathlib import Path

# Directional recovery, pressure reach, depth of the root transition,
# and orientation of the lining on the returned section.
plans = {
    118: (0.86, 0.145, 14, 1.0),
    119: (0.65, 0.16, 19, 0.35),
    120: (0.94, 0.18, 16, 0.7),
    121: (0.78, 0.13, 12, 0.0),
}


def solver(version):
    gain, reach, end, lining = plans[version]
    text = Path(__file__).with_name("finish117.js").read_text(encoding="utf8")
    before = "  const shift=skirt?skirt.pressure(panels):new V();"
    after = """  // A short wrist-to-tip chord can return the panel through itself.
  // Reconstruct its hanging direction from the common support and load.
  // Use the measured free span and retain lateral motion of the tip.
  let returned=0;
  if(skirt){
   const [l,h]=panels.map(q=>q.p);
   const [x,y]=panels.map(q=>q.base);
   const pull=cloth.drop(new V()).normalize();
   const root=new V(),tip=new V(),target=new V(),tangent=new V();
   const chord=tip.lerpVectors(x[2332],y[2332],.5).distanceTo(root.lerpVectors(x[622],y[622],.5));
   returned=1-S(.11,.255,chord);
   for(let c=15;c<W;c++){
    const i=10*W+c,j=40*W+c;
    root.lerpVectors(l[i],h[i],.5);
    tip.lerpVectors(l[j],h[j],.5);
    tangent.subVectors(tip,root);
    const length=.5*(data[0].depth[c]+data[1].depth[c]);
    const loaded=tangent.dot(pull);
    tangent.addScaledVector(pull,-loaded);
    // Keep the dynamic sideways travel while recovering the lost drop.
    const drop=Math.sqrt(Math.max(0,length*length-tangent.lengthSq()));
    tip.addScaledVector(pull,Math.max(0,drop-loaded));
    const blend=GAIN*returned*S(14,31,c);
    for(let r=11;r<=40;r++){
     const t=(r-10)/30;
     for(const face of [l,h]){
      target.lerpVectors(face[i],tip,t);
      face[r*W+c].lerp(target,blend*S(10,END,r));
     }
    }
   }
  }
  const shift=skirt?skirt.pressure(panels):new V();"""
    assert text.count(before) == 1
    if version>=119:
        # Avoid carrying the entire panel sideways as it leaves the skirt.
        # Only compressed openings require extra directional recovery.
        ratio={119:.48,120:.68,121:.32}[version]
        after+=f"\n  shift.multiplyScalar({ratio}+(1-{ratio})*returned);"
        text=text.replace("release[c]=slack*S(14,36,c);","release[c]=slack*S(14,36,c)*(1-S(.12,.28,a.length()));")
    return (
        text.replace(before, after.replace("GAIN", str(gain)).replace("END", str(end)))
        .replace(".145*Math.tanh(push/.145)", f"{reach}*Math.tanh(push/{reach})")
        .replace(
            "b.lerp(normal,S(14,21,c)",
            "b.lerp(normal,(1-returned*" + str(1 - lining) + ")*S(14,21,c)",
        )
    )
