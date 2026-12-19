from pathlib import Path
import hashlib,json,sys
room=Path(__file__).resolve().parents[1]/'character-room'
dest=Path(sys.argv[1]).resolve()
src=dest.parent/'review29'
assert dest.name=='review30'
for name,digest in json.loads((src/'served.json').read_bytes()).items():
    assert hashlib.sha256((src/name.replace('-astra_fit','')).read_bytes()).hexdigest()==digest
s=(src/'studio.js').read_text(encoding='utf8')
def patch(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
patch('function shape29(geo,role){',(room/'flow30.js').read_text(encoding='utf8')+'\nfunction shape29(geo,role){')
patch(' comb29(geo,role);',' wrap30(p,role);\n comb29(geo,role);')
patch('^(Silk lock|Lock|Silk glint','^(Topknot|Silk lock|Lock|Silk glint')
patch('parts.push({source,geo,mesh,key,weights,shaped,','parts.push({source,geo,mesh,key,weights,shaped,releaseLight:hair?light30(mesh,role):null,')
patch('for(const {mesh,geo,source} of view.fabric26?.parts||[]){','for(const {mesh,geo,source,releaseLight} of view.fabric26?.parts||[]){\n  releaseLight?.();')
i=s.index('     if(tuck){')
s=s[:i]+'''     finish30(v,role,asset.outfit.get('hat')||'off');
'''+s[s.index('    }\n    else v.addScaledVector',i):]
patch(',tuck=role==="roen"&&["original","alternate"].includes(asset.outfit.get("hat"))','')
patch('band?band.visible:!rain&&','band?band.visible:rain?asset.outfit.get("hat")==="alternate":')
patch('  const card=role===', '''  const ribbon=role==='amemori_sumiha'&&e.wardrobeSlot==='hat'&&['Brocade.003','Gold thread','Ribbon binding.003'].includes(name);
  const card=role===''' )
patch('!(hair||strap||pack||e.drapeSide)','!(hair||strap||pack||ribbon||e.drapeSide)')
patch('  const shaped=hair?', '''  if(ribbon){
   for(let i=0;i<p.count;i++){
    const f=1-smooth26(1.55,1.612,p.getY(i));
    p.setX(i,p.getX(i)-.049*f);
   }
   geo.computeVertexNormals();geo.computeBoundingSphere();
   parts.push({source,geo,mesh,key:'pack',weights});
   continue;
  }
  const shaped=hair?''')
patch('  if(!pack&&!streams.has(key))','  if(!pack&&!ribbon&&!streams.has(key))')
patch('   if(pack){','   if(pack&&!ribbon){')
patch('^(Topknot|Silk lock','^(Crown|Topknot|Silk lock')
patch('const shaped=hair?shape29(geo,role):null;', '''const shaped=hair?(base==='Crown'?p.clone():shape29(geo,role)):null;
  if(base==='Crown')weights.fill(0);''')
patch('     hair.setXYZ(i,x*(1-.135*t),y-.023*t,z*(1-.25*t));', '''     if(yeh&&tucked){
      const q=finish30(new V(x,y,z),role,'original');
      hair.setXYZ(i,q.x,q.y,q.z);
     }else hair.setXYZ(i,x*(1-.135*t),y-.023*t,z*(1-.25*t));''')
patch('連續髮流 29','髮流與配戴 30')
patch('function finish30(v,role,hat){','window.finish30=finish30;\nfunction finish30(v,role,hat){')
(dest/'studio.js').write_text(s,encoding='utf8')

runner=(src/'run.cjs').read_text(encoding='utf8').replace('18359','18360').replace('const {hair,still','const {capData,hair,still')
runner=runner.replace('   console.log(r,style,clip,row.travel);', '''   fs.writeFileSync(r+'-'+style+'-'+clip+'.cap',JSON.stringify(capData));
   console.log(r,style,clip,row.travel);''')
(dest/'run.cjs').write_text(runner,encoding='utf8')
(dest/'probe.js').write_bytes((room/'probe30.js').read_bytes())
(dest/'capture-crown28.js').write_bytes((src/'capture-crown28.js').read_bytes())
