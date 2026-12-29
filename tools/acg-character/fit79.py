"""Port verified harness only, preserving the reviewed 78f front and collar."""
from stage_strap76 import BASE, ROLES, room, check_archive, study
from check_collar77 import check
import shutil, json, sys
from pathlib import Path

name, port=sys.argv[1:3]
if not name.startswith('fit79') or not name.isalnum():
    raise ValueError(name)
target=BASE/name
if '--serve' in sys.argv:
    server=room(target)
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()
    sys.exit()
check_archive()
check('fit78f','review')
source=BASE/'fit78f'
def read(root,n):
    return (root/n).read_text(encoding='utf8')
player=read(source,'studio.js')
donor=read(study,'studio.js')
def part(s,a,b):
    if s.count(a)!=1 or s.count(b)!=1:
        raise ValueError((a,b))
    return s[s.index(a):s.index(b)]
a=' harness36(view,role,meshes,parts,cleanup,updates);'
b=' band63?.();'
assert part(player,a,b).strip()==a.strip()
bounds=('function harness36(', 'function front63(')
assert part(player,*bounds)==part(read(BASE/'rain73','studio.js'),*bounds)
player=player.replace(part(player,*bounds),part(donor,*bounds))
addon=part(donor,a,b)
if name!='fit79base':
    from fit79_cut import revise, cover
    addon=revise(addon); player=cover(player)
    player=player.replace('navy?.020:.018+.004','navy?.023:.018+.004')
player=player.replace(part(player,a,b),addon).replace('fit78f',name)
player=player.replace("asset.outfit.set('pack','off');\n   unloaded77.add","asset.outfit.set('pack','original');\n   unloaded77.add")
runner=read(source,'verify.cjs').replace(':18806/',':'+port+'/').replace("!=='off')throw Error('Pack enabled at mount')","!=='original')throw Error('Pack absent at mount')")
runner=runner.replace('[92,94]','[92,120]')
scan=read(study,'audit.js').split('(()=>{')[0].replace('Kosode|Lapel|Shoulder$','Kosode|Lapel|Lacquer braid|Collar return|Shoulder(\\.001)?$')
scan=scan.replace("m.userData.name||m.name||'sailor'","m.userData.name||m.name||('sailor'+p.count)")
# Use an enclosing box to exclude triangles that cannot meet a strap.
scan=scan.split(' const tr=new T.Triangle(),cloth=[];')[0]+' return {results,contact};\n}\n'
scan=scan.replace('const root=g.root??=tree(g.faces.slice());','''const bounds=new T.Box3().setFromPoints(s.ps);
  if(!bounds.intersectsBox(box))continue;
  const nearby=g.faces.filter(f=>bounds.intersectsBox(f.box));
  if(!nearby.length)continue;
  const root=tree79(nearby);''')
scan=scan.replace(' function cuts(a,b){',''' function tree79(faces){
  const box=new T.Box3();for(const f of faces)box.union(f.box);
  if(faces.length<=12)return {box,faces};
  const axis=box.getSize(new V()),k=axis.x>axis.y&&axis.x>axis.z?'x':axis.y>axis.z?'y':'z';
  faces.sort((a,b)=>a.box.min[k]-b.box.min[k]);const m=faces.length>>1;
  return {box,l:tree79(faces.slice(0,m)),r:tree79(faces.slice(m))};
 }
 function cuts(a,b){''')
audit=read(source,'audit.js').split('  const modes=')[0]
audit=scan+audit+read(Path(__file__).parent,'fit79_audit.js')
runner=runner.replace('[...order,94,122]', '[92,122,120,94,137]')
target.mkdir()
for r in ROLES:
    shutil.copyfile(source/(r+'.glb'),target/(r+'.glb'))
for f,data in [('stage.json',json.dumps(dict(port=int(port)))),('studio.js',player),('audit.js',audit),('verify.cjs',runner)]:
    (target/f).write_text(data,encoding='utf8',newline='\n')
