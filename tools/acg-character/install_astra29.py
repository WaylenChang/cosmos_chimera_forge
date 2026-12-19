from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
room=root/'tools/character-room'
dest=Path(sys.argv[1])
src=dest.parent/'review28'
s=(src/'studio.js').read_text(encoding='utf8')
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
patch('function crown28(view,role){',(room/'flow29.js').read_text(encoding='utf8')+'\nfunction crown28(view,role){')
start=s.index('  const pole=new V(yeh?',s.index('function crown28'))
end=s.index('  if(yeh){',start)
s=s[:start]+s[end:]
start=s.index('  const knot=[-19')
s=s[:start]+s[s.index(' }'+chr(10)+' const geo=new T.BufferGeometry();',start):]
patch(' if(!rain){\n  const base=yeh?', ' flow29(role,positions,colors,indices,color);\n if(!rain){\n  const base=yeh?')
patch('  if(pack){geo.computeVertexNormals()', '  const shaped=hair?shape29(geo,role):null;\n  if(pack){geo.computeVertexNormals()')
patch('smooth26(0,.16,1.57-y)*.7+.3*smooth26(.105,.225,Math.abs(x))','smooth26(0,.17,1.565-y)*.62+.38*smooth26(.123,.23,Math.abs(x))')
patch("const hair=e.reviewLayer==='hair' &&", """const parentHair=mesh.parent?.userData.reviewLayer==='hair' && /^Lock(?:[0-9]+)?_[0-9]+$/.test(mesh.name);
  const hair=parentHair || e.reviewLayer==='hair' &&""")
patch("parts.push({source,geo,mesh,key,weights,upper:", "parts.push({source,geo,mesh,key,weights,shaped,upper:")
patch("geo,source,weights,upper} of state.parts","geo,source,weights,upper,shaped} of state.parts")
patch("p=geo.attributes.position,rest=source.attributes.position;", "p=geo.attributes.position,rest=shaped||source.attributes.position;")
patch('    else v.addScaledVector(s.local,weights[i]);','    else if(shaped)swing29(v,s.local,weights[i],role,delta);\n    else v.addScaledVector(s.local,weights[i]);')
patch(' const v=new V(),delta=new V();',' const v=new V(),delta=new V(),tuck=role==="roen"&&["original","alternate"].includes(asset.outfit.get("hat"));')
patch('else if(shaped)swing29(v,s.local,weights[i],role,delta);', '''else if(shaped){
     swing29(v,s.local,weights[i],role,delta);
     if(tuck){
      const w=smooth26(1.598,1.69,v.y);
      v.x*=1-.18*w;v.z*=1-.26*w;
      v.y-=w*(.014+.64*Math.max(0,v.y-1.68));
     }
    }''')
patch('   if(band&&band.visible!==tucked){\n    tucked=band.visible;', '''   const active=band?band.visible:!rain&&["original","alternate"].includes(asset.outfit.get("hat"));
   if(active!==tucked){
    tucked=active;''')
patch('髮頂與內襯 28','連續髮流 29')
(dest/'studio.js').write_text(s,encoding='utf8')
runner=(src/'detail.cjs').read_text(encoding='utf8').replace('18358','18359')
runner=runner[:runner.index('if(process.argv[2]==="detail"){')]+"""
 if(process.argv[2]==='detail'){
  await ev(fs.readFileSync('capture-crown28.js','utf8'));
  const log=[];
  for(const tag of ['front','quarter','side','back','top','high','hat','side','hat','left','rearQuarter']){
   const {jpg,...info}=await ev('shoot('+JSON.stringify(tag)+')');
   log.push(info);
   fs.writeFileSync(r+'-'+tag+'.jpg',Buffer.from(jpg.split(',')[1],'base64'));
  }
  fs.writeFileSync(r+'-shots.json',JSON.stringify(log));
 }else{
  await ev(fs.readFileSync('probe.js','utf8'));
  const result=[];
  for(const style of ['original','alternate'])for(const clip of ['idle','walk','run','getup','trap_place']){
   const {hair,still,skin,clothes,jpg,...row}=await ev("sample29('"+style+"','"+clip+"')");
   console.log(r,style,clip,row.travel);
   fs.writeFileSync(r+'-'+style+'-'+clip+'.mesh',JSON.stringify({hair,still,skin,clothes}));
   if(jpg)fs.writeFileSync(r+'-'+style+'-'+clip+'.jpg',Buffer.from(jpg.split(',')[1],'base64'));
   result.push(row);
  }
  fs.writeFileSync(r+'-probe.json',JSON.stringify(result));
 }
"""+runner[runner.rindex(' }\n if(failure)'):]
(dest/'capture-crown28.js').write_text((room/'capture-crown28.js').read_text(encoding='utf8').replace('front:[0,0,1]', 'front:[0,0,1],left:[-1,0,0],rearQuarter:[-.8,.16,-1]').replace("if(!low&&tag!=='hat')asset.outfit.set('hat','off');","asset.outfit.set('hat',tag==='hat'?'original':'off');"),encoding='utf8')
(dest/'run.cjs').write_text(runner,encoding='utf8')


(dest/'probe.js').write_bytes((room/'probe29.js').read_bytes())



