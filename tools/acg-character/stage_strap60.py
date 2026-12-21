"""Build a local strap study from the verified 59f room."""
import json, shutil, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[2] / 'Art/_incoming/astraArt18/fitting'
src = root / 'strap59f'
dest = root / sys.argv[1]
port = int(sys.argv[2])
if dest.parent != root or not dest.name.startswith('strap60') or not 1024 <= port <= 65535:
    raise ValueError('Expected a fresh strap60 directory and a local port')
def edit(s,a,b):
    if s.count(a)!=1:
        raise ValueError(a)
    return s.replace(a,b)
studio=(src/'studio.js').read_text(encoding='utf8')
js=Path(__file__).with_name('strap60.js').read_text(encoding='utf8')
studio=edit(studio,' const result={};view.fit35=result;',js+'\n const result={};view.fit35=result;')
studio=edit(studio,'  const loaded=objects.some','  resetSeat();\n  const loaded=objects.some')
studio=edit(studio,'  result.high=high;', '  press();\n  result.high=high;')
dest.mkdir()
(dest/'studio.js').write_text(studio,encoding='utf8',newline='\n')
subprocess.run(['node','--check',dest/'studio.js'],check=True)
for file in ('roen.glb','yeh_chengxi.glb','amemori_sumiha.glb','audit.js'):
    shutil.copyfile(src/file,dest/file)
for file in ('audit.cjs','verify.cjs'):
    (dest/file).write_text(edit((src/file).read_text(encoding='utf8'),':18564/',f':{port}/'),encoding='utf8')
(dest/'stage.json').write_text(json.dumps(dict(port=port)))
audit=(dest/'audit.js').read_text(encoding='utf8')
audit=edit(audit,"['body','off','on']","['body','off','on','off','on']")
audit=edit(audit,"if(c.name==='chr_walk')shots.push", """let mounted=0;
   v.clone.traverseVisible(m=>{
    if(/^(Shoulder harness|Shoulder strap)/.test(m.userData.name||m.name))mounted++;
   });
   if(mounted!==(mode==='on'?2:0))throw Error('Strap mount mismatch '+mounted);
   if(c.name==='chr_walk'&&shots.length<3)shots.push""")
(dest/'audit.js').write_text(audit,encoding='utf8')
