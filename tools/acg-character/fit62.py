"""Local neckline and cropped top study on hang61d."""
import sys,shutil,subprocess,json
from pathlib import Path
from fitting_remount import with_remount
base=Path(__file__).resolve().parents[2]/'Art/_incoming/astraArt18/fitting'
src=base/'hang61d'
dest=base/sys.argv[1]
port=int(sys.argv[2])
if dest.parent!=base or not dest.name.startswith('hang61fit62'):raise ValueError(dest)
def edit(s,a,b):
    if s.count(a)!=1:raise ValueError(a[:100])
    return s.replace(a,b)
def read(n):return (src/n).read_text(encoding='utf8')
s=read('studio.js')
read_fix=Path(__file__).with_name('fit62.js').read_text(encoding='utf8')
s=edit(s," if(role==='amemori_sumiha'){\n  for(const m of meshes){\n   const n=m.userData.name||m.name;\n   if(m.userData.wardrobeSlot!=='pack'",read_fix+"\n if(role==='amemori_sumiha'){\n  for(const m of meshes){\n   const n=m.userData.name||m.name;\n   if(m.userData.wardrobeSlot!=='pack'")
s=edit(s,'yeh?1.032:1.041','yeh?1.105:1.041')
s=edit(s,'y>.898&&y<1.059','y>.898&&y<1.023')
s=edit(s,'    #ifdef PORCELAIN','''    #ifdef YEH_SKIN
      vec2 q62=(brushPosition.xy-vec2(0.,1.069))/vec2(.0038,.009);
      float navel62=(1.-smoothstep(.25,1.22,length(q62)))*step(.04,brushPosition.z);
      pigment*=1.-navel62*vec3(.23,.40,.42);
    #endif
    #if defined(PORCELAIN) || defined(YEH_SKIN)''')
s=edit(s,"          if(mode==='FABRIC'){","          if(mode==='PORCELAIN'&&asset.model.userData.rainProfile==='yeh_chengxi'&&m.userData.fittingOnlyLayer==='body')mode='YEH_SKIN';\n          if(mode==='FABRIC'){")
dest.mkdir()
for f in src.iterdir():
    if f.suffix in ('.bin','.glb') or f.name=='original.json':shutil.copyfile(f,dest/f.name)
a=read('audit.js')
a=a[a.index('(()=>{\n window.freeze'):a.index('  const fit=[],tex=[]')]
a=edit(a,"face:['Hips',[0,.88,0],[.07,0,3.56]]","""face:yeh?['Hips',[0,1.113,.04],[0,0,.80]]:['UpperChest',[0,1.392,.04],[0,.085,.64]],
    detail:yeh?['Hips',[0,1.10,.04],[.42,.10,.56]]:['UpperChest',[0,1.394,.035],[.09,.36,.34]],
    reverse:yeh?['Hips',[0,1.10,0],[0,.02,-.79]]:['UpperChest',[0,1.395,0],[.06,.46,-.36]]""")
a+="""
  const fit=[],tex=[],rain=role==='amemori_sumiha';
  const defaults=new Map(asset.outfit);
  const modes=index===92?['body','middle','inner','outer','dressed','loaded','remount']:['dressed','loaded'];
  for(const mode of modes){
   for(const [slot,x] of defaults)asset.outfit.set(slot,x);
   selectLayer(mode==='body'?'body':'dressed');
   asset.outfit.set('pack',mode==='loaded'?style:'off');
   if(['middle','inner','outer'].includes(mode))for(const slot of ['inner','middle','outer']){
    if(defaults.has(slot))asset.outfit.set(slot,slot===mode?style:'off');
   }
   applyVisibility();
   const shots=index===92?[0]:[0,.25,.5,.75];
   for(const time of shots){
    pose(time*D);
    const seen=[];
    v.clone.traverseVisible(m=>{if(m.isMesh&&m.geometry.drawRange.count)seen.push(m.userData.name||m.name)});
    const start=tex.length;
    const get=n=>v.meshes.map(q=>q.mesh).find(m=>m.visible&&(m.userData.name||m.name)===n);
    const roen=role==='roen',a=get(roen?'Collar':'Underlayer'),b=get(roen?'Jersey':'Elastic');
    let gap=null;
    if(a&&b){
     gap=0;
     const at=(m,i)=>m.boneTransform(i,new V().fromBufferAttribute(m.geometry.attributes.position,i)).applyMatrix4(m.matrixWorld);
     for(let j=0;j<(roen?48:40);j++)gap=Math.max(gap,at(a,(roen?288:480)+j).distanceTo(at(b,(roen?96:0)+j)));
     if(!(gap<1e-5))throw Error('Seam drift '+gap);
    }
    for(const k of index===92?['face','detail','reverse']:['face'])tex.push(shot(k));
    fit.push({mode,time,start,gap,seen,outfit:Object.fromEntries(asset.outfit),skin:body.geometry.drawRange.count});
   }
  }
  return {fit,tex,role,style,index,clip:c.name};
 };
})();
"""
a=with_remount(a)
for f,data in [('studio.js',s),('audit.js',a),('audit.cjs',read('audit.cjs')),('verify.cjs',read('verify.cjs'))]:
    if f.endswith('cjs'):data=edit(data,':18572/',f':{port}/')
    (dest/f).write_text(data,encoding='utf8')
    subprocess.run(['node','--check',dest/f],check=True)
(dest/'stage.json').write_text(json.dumps(dict(port=port)))

