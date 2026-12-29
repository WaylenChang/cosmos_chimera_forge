"""Stage an independent no-pack fitting study in the existing room."""
import sys, json, shutil
from stage_strap76 import check_sources, rain, DEST, BASE, model, room, ROLES
from pathlib import Path

name, port = sys.argv[1], int(sys.argv[2])
assert name.startswith('collar77') and name.isalnum()
target = BASE / name
if '--serve' in sys.argv:
    room(target).serve_forever()
    sys.exit()
check_sources()
target.mkdir()
for r in ROLES:
    f = r + '.glb'
    shutil.copyfile((rain if f == model else DEST) / f, target / f)
def read(root, file):
    return (root / file).read_text(encoding='utf8')
def put(file, s):
    (target / file).write_text(s, encoding='utf8', newline='\n')
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=read(rain,'studio.js')
s=change(change(s,'Release 63c · 手繪柔光',name+' · 手繪柔光'),'本機 Release · 63c','本機試衣 · '+name)
if not name.startswith('collar77base'):
    from collar77_fit import fit
    s=fit(s,change)
put('studio.js',s)
put('stage.json',json.dumps(dict(port=port)))
runner=change(read(DEST,'verify.cjs'),':18581/',f':{port}/')
runner=change(runner,"['chr_walk','chr_run']","['chr_idle','chr_walk','chr_run']")
runner=change(runner,'order.length!==2','order.length!==3')
runner=change(runner,"if(order.length!==3)", "if(order.join(',')!=='92,120,137')")
runner=change(runner,' await ev(fs.readFileSync(',''' if(await ev("asset.outfit.get('pack')")!=='off')throw Error('Pack enabled at mount');
 await ev(fs.readFileSync(''')
put('verify.cjs',runner)
audit=read(BASE/'hang61fit63c','audit.js').split('  const modes=')[0]
audit=change(audit,"face:yeh?", """straight:['Hips',[0,1.215,0],[0,0,1.03]],
    angle:['Hips',[0,1.215,0],[.69,.08,.78]],
    left:['Hips',[0,1.215,0],[-1.03,.02,0]],
    profileR:['Hips',[0,1.215,0],[1.03,.02,0]],
    behind:['Hips',[0,1.215,0],[0,0,-1.03]],
    high:['Hips',[0,1.36,0],[.39,.52,-.46]],
    neck77:['Hips',[0,1.365,0],[.49,.14,.33]],
    nape77:['Hips',[0,1.365,0],[-.49,.12,-.35]],
    face:yeh?""")
put('audit.js',audit+read(Path(__file__).parent,'collar77_audit.js'))
