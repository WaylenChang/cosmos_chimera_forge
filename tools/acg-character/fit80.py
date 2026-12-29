"""Independent unloaded and strap-only rooms."""
from stage_strap76 import BASE, ROLES, room
from pathlib import Path
import sys,json,shutil
from check_collar77 import digest
name,port=sys.argv[1:3]
assert name.isalnum() and name.startswith(('fit78seat','fit80'))
target=BASE/name
if '--serve' in sys.argv:
    server=room(target)
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()
    sys.exit()
loaded=name.startswith('fit80')
src=BASE/('fit79h' if loaded else 'fit78f')
receipt=json.loads((src/'review/served.json').read_bytes())
for f,h in receipt.items():
    assert digest(src/f.replace('-astra_fit',''))==h
def read(n):return (src/n).read_text(encoding='utf8')
s=read('studio.js').replace(src.name,name)
def edit(a,b):
    global s
    if s.count(a)!=1:raise ValueError(a)
    s=s.replace(a,b)
# Seat the folded edge and opening independently of equipment.
edit('p.y+=.009*wide*(1-back)*t;', 'p.y-=.002*wide*(1-back)*t;')
edit('foot.y+.081*t+.011','foot.y+.075*t+.010')
edit('const lift=.004*(1-(j-1)/19)**3;', 'const lift=.0008*(1-(j-1)/19)**3;')
edit('const bulge=.007*Math.sin(t*Math.PI)+lift;', 'const bulge=.004*Math.sin(t*Math.PI)+lift;')
edit('v.y-=.004*edge*shoulder;', 'v.y-=.006*edge*shoulder;')
edit("  const src=coat.geometry.attributes;", """  for(const m of meshes)if(/^(Lapel|Lacquer braid)([.]|$)/.test(m.userData.name||m.name)){
   reshape(m,v=>{
    const neck=S(1.29,1.36,v.y);
    const side=S(.02,.063,Math.abs(v.z));
    v.z-=Math.sign(v.z)*side*(.002+.0015*neck);
    v.x*=1-.035*neck;
   });
  }
  const src=coat.geometry.attributes;""")
# Both states use the same uncompressed support and fold allowance.
i=s.index('    const loft=loaded?')
j=s.index('    const e=r-base;',i)
s=s[:i]+'    const base=h+.0016;\n'+s[j:]
edit('base+.32*(e+Math.hypot(e,.008))','base+.26*(e+Math.hypot(e,.005))')
runner=read('verify.cjs').replace(':'+('18818' if loaded else '18806')+'/',':'+port+'/')
audit=read('audit.js')
if loaded:
    from fit80_band import build
    s,audit=build(s,audit)
    runner=runner.replace('[92,120]', '[92,94,120]')
target.mkdir()
if loaded:
    walk=(BASE/'strap76/motion.js').read_text(encoding='utf8')
    walk=audit[:audit.index('(()=>{')]+walk[walk.index('(()=>{'):]
    walk=walk.replace('results:sample.results,tracks','results:sample.results,contact:sample.contact,tracks')
    walk=walk.replace('   pose(time);','   pose(time);\n   console.log("step80",role,style,index,frame,steps);')
    gait=runner.replace("readFileSync('audit.js'", "readFileSync('motion.js'").replace('[92,122,120,94,137]','[120,137]')
    gait=gait.replace('ws.onmessage=e=>{const v=JSON.parse(e.data);',"""ws.onmessage=e=>{const v=JSON.parse(e.data);
 if(v.method==='Runtime.consoleAPICalled'&&v.params.args[0]?.value==='step80')console.log(...v.params.args.map(a=>a.value));""")
    for f,data in [('motion.js',walk),('continuous.cjs',gait)]:
        (target/f).write_text(data,encoding='utf8',newline='\n')
for r in ROLES:shutil.copyfile(src/(r+'.glb'),target/(r+'.glb'))
for f,v in [('stage.json',json.dumps(dict(port=int(port)))),('studio.js',s),('verify.cjs',runner),('audit.js',audit)]:
    (target/f).write_text(v,encoding='utf8',newline='\n')
