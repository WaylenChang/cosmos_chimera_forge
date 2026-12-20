"""Stage the local Review33 cloth experiment over the pinned Review32 room."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

dest = Path(sys.argv[1]).resolve()
if dest.name != 'review33':
    raise ValueError(dest)
src = dest.parent / 'review32'
room = Path(__file__).resolve().parents[1] / 'character-room'
dest.mkdir(exist_ok=True)
for name,digest in json.loads((src/'served.json').read_bytes()).items():
    path = src/name.replace('-astra_fit','')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    if path.suffix=='.glb':
        target=dest/path.name
        if not target.exists():
            shutil.copyfile(path,target)
        elif target.read_bytes()!=path.read_bytes():
            raise ValueError(target)
s=(src/'studio.js').read_text(encoding='utf8')
def patch(a,b):
    global s
    if s.count(a)!=1:
        raise ValueError(a)
    s=s.replace(a,b)
def section(a,b,replacement):
    start=s.index(a)
    patch(s[start:s.index(b,start)],replacement)
helpers='\n'.join((room/file).read_text(encoding='utf8') for file in ['sleeve33.js','hood33.js'])
patch('function fit32(',helpers+'\nfunction fit32(')
patch(' function reshape(m,edit){',""" const shapes=role==='roen'?hood33(meshes):new Map();
 function reshape(m,edit){""")
patch('const v=new V().fromBufferAttribute(p,i);\n   edit(v,','const v=new V().fromBufferAttribute(shapes.get(m)||p,i);\n   edit(v,')
section('  let fall32=0;', '  const v=new V(),u=new V(),delta=', '''  const cloth=sleeve33(side,liner.mesh.skeleton);
''')
section('   // With the arm down,','   inv.copy(arm)','')
section('   for(const {x,cloth,delta} of ribs)', '  for(const q of pieces)', '''   cloth.step(dt,arm,s.frame,at);
  });
''')
section('      const f=Math.min(2,Math.max(0,(Math.abs(x)-.245)', '     p.setXYZ(i,v.x,v.y,v.z);', '''       cloth.sample(x,y,z,d,at,v);
      }
''')
patch('肩帶與衣領 32','垂袖與薄布帽 33')
(dest/'studio.js').write_text(s,encoding='utf8')
(dest/'stage.json').write_text('{"port":18363}',encoding='utf8')
runner=(room/'check32.cjs').read_text(encoding='utf8').replace('18362','18363')
probe=(room/'probe32.js').read_text(encoding='utf8')
probe=probe.replace('    sleeves:', "    lift:['Chest',[0,1.166,0],[.46,.04,2.28]],\n    sleeves:")
probe=probe.replace('  return {samples,shots','  window.idle33=pose;window.shot33=shot;\n  return {samples,shots')
(dest/'probe32.js').write_text(probe+(room/'lift33.js').read_text(encoding='utf8'),encoding='utf8')
extra=""" if(r==='amemori_sumiha'){
 await ev("sample32('original','idle')");
 for(const fps of [30,60]){
  const {shots,ledger}=await ev('lift33('+fps+','+(fps===30)+')');
  fs.writeFileSync('lift'+fps+'.json',JSON.stringify(ledger));
  shots.forEach((url,i)=>fs.writeFileSync('frame'+i+'.jpg',Buffer.from(url.split(',')[1],'base64')));
 }
 }
"""
(dest/'verify.cjs').write_text(runner.replace(' }\n if(failure)',extra+' }\n if(failure)'),encoding='utf8')
