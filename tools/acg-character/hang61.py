"""Stage a separate room with 60d harnesses and 58q gait grids."""
from pathlib import Path
import json,sys,shutil,subprocess
from stage_astra22 import room
base=Path(__file__).resolve().parents[2]/'Art/_incoming/astraArt18/fitting'
src=base/'strap60d'
rain=base/'tailor58q-room'
dest=base/sys.argv[1]
if dest.parent!=base or not dest.name.startswith('hang61'):raise ValueError(dest)
extra=['original.json','original.bin','alternate.bin']
if sys.argv[2]=='serve':
    with room(dest) as server:
        for name in extra:server.room_overrides['/'+name]=base/'tailor53/final'/name
        for file in dest.glob('chr_*.bin'):server.room_overrides['/'+file.name]=file
        server.serve_forever()
    sys.exit()
port=int(sys.argv[2])
read=lambda p:p.read_text(encoding='utf8')
def between(s,a,b):
    return s[s.index(a):s.index(b,s.index(a))]
def change(s,a,b):
    if s.count(a)!=1:raise ValueError(a[:80])
    return s.replace(a,b)
s=read(rain/'studio.js')
h=lambda x:between(x,'function harness36(','function tailor27(')
s=change(s,h(s),h(read(src/'studio.js')))
if len(sys.argv)>3:
    s=change(s,"   inverse.copy(mesh.matrixWorld).invert();\n   widthAxis", """   // Use a separate display path so the adjustment never feeds the next simulation step.
   const seat=pass?cloth.nodes.map((p,j)=>p.clone().addScaledVector(front,.021*smooth26(0,.56,j/count))):cloth.nodes;
   inverse.copy(mesh.matrixWorld).invert();
   widthAxis""")
    s=change(s,'tangent.subVectors(cloth.nodes[Math.min(count,i+1)],cloth.nodes[Math.max(0,i-1)])','tangent.subVectors(seat[Math.min(count,i+1)],seat[Math.max(0,i-1)])')
    s=change(s,'v.copy(cloth.nodes[i]).addScaledVector(widthAxis','v.copy(seat[i]).addScaledVector(widthAxis')
    s=change(s,'cloth.sample(d,offset).applyMatrix4(local)',"""const station=d*count/length,lo=Math.min(count-1,Math.floor(station));
     offset.lerpVectors(seat[lo],seat[lo+1],station-lo).applyMatrix4(local)""")
    fix=read(Path(__file__).with_name('hanging61.js'))
    s=change(s,' pendants31(meshes,role,updates,cleanup);',' pendants31(meshes,role,updates,cleanup);\n'+fix)
js=read(src/'audit.js')
js=read(Path(__file__).with_name('scan61.js'))+'\n'+between(js,'(()=>{\n window.freeze','  const pack=[...asset.outfit]')+"""
  const fit=[],tex=[],steps=Math.ceil(D*30);
  for(const mode of ['off','on']){
   asset.outfit.set('pack',mode==='on'?style:'off');applyVisibility();
   for(let i=0;i<=steps;i++){
    pose(i*D/steps);
    if([0,Math.round(steps*.25),Math.round(steps*.5),Math.round(steps*.75)].includes(i)){
     const {hits,info}=hangingScan(v,role);
     fit.push({mode,i,hits,info:i===0?info:undefined});
     if(i===0&&mode==='on')for(const kind of ['face','back','profile'])tex.push(shot(kind));
    }
   }
  }
  return {fit,tex,role,style,index,clip:c.name};
 };
})();
"""
runner=read(src/'audit.cjs').replace(':18568/',f':{port}/').replace('size===158',"""size===('"+r+"'==='amemori_sumiha'?159:158)""").replace('cat.length!==158',"cat.length!==(r==='amemori_sumiha'?159:158)").replace("['chr_walk','chr_run']","['chr_idle','chr_walk','chr_run']").replace('order.length!==2','order.length!==3')
runner=change(runner,"['studio.js',...roles", "['studio.js','original.json','original.bin','alternate.bin',...['chr_idle','chr_walk','chr_run'].flatMap(c=>['original','alternate'].map(t=>c+'-'+t+'.bin')),...roles")
dest.mkdir()
for name,data in [('studio.js',s),('audit.js',js),('audit.cjs',runner),('verify.cjs',read(src/'verify.cjs').replace(':18568/',f':{port}/')),('stage.json',json.dumps(dict(port=port)))]:
    (dest/name).write_text(data,encoding='utf8')
    if name!='stage.json':subprocess.run(['node','--check',dest/name],check=True)
for f in src.glob('*.glb'):
    if f.name.startswith('amemori') and f.read_bytes()!=(rain/f.name).read_bytes():raise ValueError('Rain model drift')
    shutil.copyfile(f,dest/f.name)
for file in rain.glob('chr_*.bin'):shutil.copyfile(file,dest/file.name)
for name in extra:shutil.copyfile(base/'tailor53/final'/name,dest/name)

