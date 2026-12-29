"""Stage a separate climb room from the verified 86 player."""
from stage_strap76 import BASE, ROLES
import json, shutil
from pathlib import Path
from hashlib import sha256

here=Path(__file__).parent
src,dst=BASE/'rain82cloth86',BASE/'rain82climb87'
pins=json.loads((src/'test152811/served.json').read_bytes())
if pins['studio.js']!='df070775503cebee1bc7f5145257d669b13d693e5ec09ff37d2df95ec245e877':
    raise ValueError('Unexpected player')
for k,v in pins.items():
    if sha256((src/k.replace('-astra_fit','')).read_bytes()).hexdigest()!=v:
        raise ValueError(k)
dst.mkdir(exist_ok=True)
for role in ROLES:
    n=role+'.glb'
    if not (dst/n).exists():
        shutil.copyfile(src/n,dst/n)
    if (dst/n).read_bytes()!=(src/n).read_bytes():
        raise ValueError(n)
def read(name):
    return (src/name).read_text(encoding='utf8')
def write(name,s):
    (dst/name).write_text(s,encoding='utf8',newline='\n')
s=read('studio.js').replace(src.name,dst.name)
def edit(k,v):
    global s
    if s.count(k)!=1:
        raise ValueError(k)
    s=s.replace(k,v)
key='  function turnEdge(x,y,z,d,out,column){'
edit(key,(here/'climb87.js').read_text(encoding='utf8')+'\n'+key+'\n   if(climbing)return climbingEdge(x,y,z,d,out,column);')
edit('   drape(dt);','   drape(dt);\n   prepareClimb();')
edit("  if(['idle','walk','run'].includes(startup)){","""  const climbStart=['climb_idle','climb_move'].includes(startup);
  if(climbStart||['idle','walk','run'].includes(startup)){""")
edit("   selectMotion(startup);","""   const initial=climbStart?[...asset.actualClips].find(([,c])=>c.name==='chr_'+startup)?.[0]:startup;
   if(!initial)throw Error('Missing climb clip');
   selectMotion(initial);""")
write('studio.js',s)
write('stage.json',json.dumps(dict(port=18887)))
runner=read('verify.cjs').replace('18886','18887').replace('18885','18886').replace('../rain82swing85','../rain82cloth86').replace("process.env.CONTACT==='85'","process.env.BASE86==='1'")
runner=runner.replace("process.env.CATALOG==='1'?'catalog.js':'probe.js'","'probe.js'")
write('verify.cjs',runner)
probe=read('probe.js')
write('probe.js',probe[:probe.index(' const clips=')]+(here/'probe_climb87.js').read_text(encoding='utf8'))
write('contact.js',read('contact.js').replace("'chr_run','chr_walk','chr_mine_pick'","'chr_climb_idle','chr_climb_move'").replace('j<=6','j<=12').replace('j/12','j/16').replace('j===3||j===6','j%4===0'))
runner=(dst/'verify.cjs').read_text(encoding='utf8')
runner=runner.replace("r+':astra_fit'});", "r+':astra_fit'+(process.env.DENSE?'&gait=climb_move':'')});")
runner=runner.replace("const result=await ev(fs.readFileSync(process.env.CONTACT?'contact.js':'probe.js','utf8'));", """if(process.env.DENSE&&await ev("views[0].clip?.name")!=='chr_climb_move')throw Error('Climb startup');
 const result=await ev(fs.readFileSync(process.env.CONTACT?'contact.js':'probe.js','utf8').replace('c.duration*12',process.env.DENSE?'c.duration*30':'c.duration*12'));""")
write('verify.cjs',runner)
