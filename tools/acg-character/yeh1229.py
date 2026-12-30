"""Scoped Yeh corrections for the 81c3pack viewer. Keep the GLB and motion unchanged."""
from free_motion1229 import replace_once


def revise(s: str) -> str:
    if 'function freeMotion1229(' not in s:
        raise ValueError('Install freeMotion1229 before the Yeh revision')
    # Only the short original cut opens between the two leg panels. Lower
    # its inside seam towards the longer variant, leaving both cuffs intact.
    marker = ' pendants31(meshes,role,updates,cleanup);'
    s = replace_once(s, marker, """ if(role==='yeh_chengxi'){
  const shorts=find('Shorts'),src=shorts.geometry;
  const p=src.attributes.position;
  if(p.count!==1216||shorts.userData.wardrobeSlot!=='bottoms')throw Error('Unexpected Yeh shorts');
  const gusset=src.clone(),q=gusset.attributes.position;
  for(let i=0;i<p.count;i++){
   const width=1-smooth26(.021,.073,Math.abs(p.getX(i)));
   const low=1-smooth26(.817,.863,p.getY(i));
   q.setY(i,p.getY(i)-.012*width*low);
  }
  gusset.setAttribute('seamRest1229',p.clone());
  gusset.computeVertexNormals();gusset.computeBoundingBox();gusset.computeBoundingSphere();
  updates.push(()=>{
   // A style switch can reassign the geometry before the tailor is released.
   if(shorts.geometry!==src&&shorts.geometry!==gusset)return;
   const active=freeMotion1229(view)&&asset.outfit.get('bottoms')!=='alternate';
   shorts.geometry=active?gusset:src;
  });
  cleanup.push(()=>{if(shorts.geometry===gusset)shorts.geometry=src;gusset.dispose()});
 }
""" + marker)
    # Both paint and plain preview derive the stripes from bind coordinates.
    # Carry that original reference through the recut to avoid a new stripe tip.
    s = replace_once(s, 'function variant(source, mode) {',
                     'function variant(source, mode, recut = false) {')
    s = replace_once(s, '    if (!variants.has(mode)) {',
                     '''    const variantKey=recut?mode+'-seam1229':mode;
    if (!variants.has(variantKey)) {''')
    s = replace_once(s, "'paint-preview-'+mode", "'paint-preview-'+variantKey")
    s = replace_once(s, 'variants.set(mode,mat)', 'variants.set(variantKey,mat)')
    s = replace_once(s, 'return variants.get(mode)', 'return variants.get(variantKey)')
    s = replace_once(s, '        shader.vertexShader = varying+', r"""        const rest=recut?'attribute vec3 seamRest1229;\n':'';
        shader.vertexShader = rest+varying+""")
    s = replace_once(s, 'brushPosition = position;',
                     "brushPosition = '+(recut?'seamRest1229':'position')+';")
    s = replace_once(s, 'src.map(s=>variant(s,mode)) : variant(src,mode)',
                     'src.map(s=>variant(s,mode,!!m.geometry.attributes.seamRest1229)) : variant(src,mode,!!m.geometry.attributes.seamRest1229)')
    # Use the placed blouse as support. The inner face interpolates across
    # the shoulder crest and rib bend between the two adjacent section rings.
    s = replace_once(s, '    const nodes=[];', """    const yehWebbing=navy&&!pad&&freeMotion1229(view)&&
     view.clip.name==='chr_run'&&asset.outfit.get('outer')==='alternate';
    const nodes=[];""")
    marker = '       const need=height+(leather?.007:pad?.0036:.0019)'
    return replace_once(s, marker, marker + """
        +(yehWebbing?(r.c.x>0&&j===5?.0025:r.c.x<0&&j===16?.001:0):0)""")
