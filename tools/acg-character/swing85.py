"""Build a separate room from the verified Body 84 player."""
from pathlib import Path
import shutil
import json
from hashlib import sha256
import body83
from stage_strap76 import BASE, ROLES

here = Path(__file__).parent
src = body83.target
dst = BASE / 'rain82swing85'
s = body83.build()
if s != (src / 'studio.js').read_text(encoding='utf8'):
    raise ValueError('Body 84 drift')
dst.mkdir(exist_ok=True)
for role in ROLES:
    f = role + '.glb'
    if not (dst / f).exists():
        shutil.copyfile(src / f, dst / f)
    if (dst / f).read_bytes() != (src / f).read_bytes():
        raise ValueError(f)
if sha256((dst / body83.model).read_bytes()).hexdigest() != '0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1':
    raise ValueError('Unverified rig')
s = s.replace(src.name, dst.name)
def edit(key, replacement):
    global s
    if s.count(key) != 1:
        raise ValueError(key)
    s = s.replace(key, replacement)

edit("    selectLayer('dressed');", """    for(const slot of ['pack','middle','bottoms','hat','footwear','hands','ear'])asset.outfit.set(slot,'original');
    selectLayer('dressed');""")
edit(" return {parts,streams,tailor:tailor27(view,role,parts,streams)};", """ const tailor=tailor27(view,role,parts,streams);
 // The fitted shoulders intentionally replace their sleeve inputs.
 for(const part of parts)part.mounted=role==='amemori_sumiha'?part.mesh.geometry:part.geo;
 return {parts,streams,tailor};""")
edit('parts.some(p=>p.mesh.geometry!==p.geo)','parts.some(p=>p.mesh.geometry!==p.mounted)')
edit('function update26(view,time,role){', (here / 'swing85.js').read_text(encoding='utf8') + '\nfunction update26(view,time,role){')
edit(' pendants31(meshes,role,updates,cleanup);', " if(role!=='amemori_sumiha')pendants31(meshes,role,updates,cleanup);")
edit(' state.tailor.step(elapsed);', """ if(role==='amemori_sumiha'){
  state.swing85??=mount85(view,state);
  state.swing85.advance(elapsed);
 }
 state.tailor.step(elapsed);""")
edit('swing29(v,s.local,weights[i],role,delta);','swing29(v,state.swing85?.hair(v)??s.local,weights[i],role,delta);')
edit(' state.tailor.finish();',' state.tailor.finish();\n state.swing85?.draw();')
edit(' view.fabric26?.tailor.dispose();',' view.fabric26?.swing85?.dispose();\n view.fabric26?.tailor.dispose();')
edit('   fit(view,time);','   view.fabric26?.swing85?.restore();\n   fit(view,time);')
(dst/'studio.js').write_text(s,encoding='utf8',newline='\n')
(dst/'stage.json').write_text(json.dumps(dict(port=18885)),encoding='utf8')
runner=(here/'check_body84.cjs').read_text(encoding='utf8')
runner=runner[:runner.index(" const src=fs.readFileSync('studio.js'")].replace('18843','18885').replace('rain82body83',dst.name).replace("path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/rain82swing85')","__dirname")
runner+=""" const result=await ev(fs.readFileSync(process.env.CATALOG==='1'?'catalog.js':'probe.js','utf8'));
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 console.log(JSON.stringify(result.summary));
 }
 }finally{ws.close();await fetch(api+"close/"+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1})
"""
(dst/'verify.cjs').write_text(runner,encoding='utf8')
shutil.copyfile(here/'probe_swing85.js',dst/'probe.js')
shutil.copyfile(here/'catalog_swing85.js',dst/'catalog.js')
