"""Build isolated collar rooms from the verified 77v player."""
import json
from pathlib import Path
import sys
import shutil
from check_collar77 import BASE, ROLES, check
from stage_strap76 import room

name, port = sys.argv[1:3]
if not name.startswith('fit78') or not name.isalnum():
    raise ValueError(name)
target = BASE / name
source = BASE / 'collar77v'
if '--serve' in sys.argv:
    server=room(target)
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()
    sys.exit()
check('collar77v','review')
def change(s, old, new):
    if s.count(old)!=1:
        raise ValueError(old)
    return s.replace(old,new)

def read(n):
    return (source/n).read_text(encoding='utf8')

s=read('studio.js').replace('collar77v', name)
if name!='fit78base':
    from fit78_cut import revise
    s=revise(s,change)

runner=read('verify.cjs').replace(':18791/',':'+port+'/')
runner=change(runner,'for(const index of order.slice(0,Number(process.env.LIMIT||158)))for(const style of [\'original\',\'alternate\'])',"""for(const index of (process.env.QUICK?[92,94]:[...order,94,122]))for(const style of (process.env.QUICK?['original']:['original','alternate']))""")
audit=read('audit.js')
audit=change(audit,"const modes=index===92?", "const modes=index===92&&location.hash!=='#quick'?")
audit=change(audit,"const shots=index===92?[0]:[0,.25,.5,.75];","const shots=index===92?[0]:[94,122].includes(index)?[.24,.4,.55,.72]:[0,.25,.5,.75];")
audit=change(audit,"['Hips',[0,1.365,0],[.49,.14,.33]]","['UpperChest',[0,1.357,0],[.49,.14,.33]]")
audit=change(audit,"['Hips',[0,1.365,0],[-.49,.12,-.35]]","['UpperChest',[0,1.357,0],[-.49,.12,-.35]]")
audit=change(audit,"['angle'])tex.push", "['angle','neck77','nape77'])tex.push")
audit=change(audit,"    fit.push({parts",Path(__file__).with_name('fit78_measure.js').read_text(encoding='utf8')+"\n    fit.push({measure,parts")
runner=change(runner," await ev(fs.readFileSync('audit.js','utf8'));"," if(process.env.QUICK)await ev(\"location.hash='quick'\");\n await ev(fs.readFileSync('audit.js','utf8'));")
target.mkdir()
for r in ROLES:
    shutil.copyfile(source/(r+'.glb'),target/(r+'.glb'))
for f,data in [('stage.json',json.dumps(dict(port=int(port)))),('studio.js',s),('audit.js',audit),('verify.cjs',runner)]:
    (target/f).write_text(data,encoding='utf8',newline='\n')
