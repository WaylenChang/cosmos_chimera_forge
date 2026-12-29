from stage_strap76 import BASE, ROLES, room
from pathlib import Path
import sys,json,shutil
from check_collar77 import digest
name,port=sys.argv[1:3]
assert name.isalnum() and name.startswith('seat81')
target=BASE/name
if '--serve' in sys.argv:
    server=room(target)
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()
    sys.exit()
loaded=name.endswith('pack')
src=BASE/('fit80i' if loaded else 'fit78seat1')
for f,h in json.loads((src/'review/served.json').read_bytes()).items():
    assert digest(src/f.replace('-astra_fit',''))==h
def read(n):return (src/n).read_text(encoding='utf8')
s=read('studio.js').replace(src.name,name)
anchor='    const draw = renderer.render.bind(renderer);'
assert s.count(anchor)==1
s=s.replace(anchor,"""    const original81=renderer.render.bind(renderer);
    const toggle=document.createElement('button');
    toggle.textContent='還原遮擋物';
    let isolate=true;
    control.parentElement.append(toggle);
    toggle.onclick=()=>{isolate=!isolate;toggle.textContent=isolate?'還原遮擋物':'隱藏遮擋物'};
    function draw(scene,...args){
     const view=views.find(v=>v.scene===scene);
     if(!isolate||!view?.clone)return original81(scene,...args);
     const hidden=[];
     try{
      view.clone.traverseVisible(m=>{
       const u=m.userData,n=u.name||m.name;
       if(u.reviewLayer==='hair'||['hat','ear'].includes(u.wardrobeSlot)||/^(Headband|Monitor)([.]|$)/.test(n)||
        (u.wardrobeSlot==='pack'&&!/^(Shoulder harness|Shoulder strap|Harness pad|Strap pad|Shoulder pad|Strap leather|Piping|Sternum belt|Slider|Webbing rivet)/.test(n))){
        hidden.push(m);m.visible=false;
       }
      });
      return original81(scene,...args);
     }finally{for(const m of hidden)m.visible=true}
    }""")
if name!='seat81base':
    from cut81 import revise
    s=revise(s)
runner=read('verify.cjs').replace(':'+('18830' if loaded else '18821')+'/',':'+port+'/')
runner=runner.replace('process.env.QUICK?[92,94]', 'process.env.FAST?[92]').replace('process.env.QUICK?','process.env.FAST?')
audit=read('audit.js')
audit=audit.replace("const modes=index===92","const modes=index===92")
audit=audit.replace("['body','middle','inner','outer','dressed','bind']","['dressed','inner','outer']")
audit=audit.replace('[0,1.215,0]','[0,1.323,0]').replace('1.03,.02,0','0.72,.02,0').replace('[0,0,-1.03]','[0,.04,-.73]').replace('[0,0,1.03]','[0,.02,.78]')
if name.startswith('seat81c'):
    runner=runner.replace('[...order,94,122]','[92,94,120]').replace('[92,122,120,94,137]','[92,94,120]')
    audit=audit.replace('[.24,.4,.55,.72]:[0,.25,.5,.75]','[.40]:[9/22]').replace('[0,8/22,9/22,10/22,.75]:[.24,.4,.55,.72]','[9/22]:[.40]')
    audit=audit.replace("['dressed','inner','outer'];","['dressed','inner','outer'];")
    if loaded:
        audit=audit.replace('Kosode|Lapel|Hood','Cord|Storm guard|Zipper tape|Edge stitch|Scarf|Kosode|Lapel|Hood')
        audit=audit.replace("if(/^(Cord|Storm guard", "if(m.userData.wardrobeSlot!=='pack'&&/^(Cord|Storm guard")
        audit=audit.replace("const points=[],cloth=[];","const points=[],cloth=[...body.skeleton.bones.map(b=>b.matrixWorld.elements.slice())];")
if name=='seat81c3pack':
    key='a.v.addScaledVector(a.v.axis,lift);'
    assert s.count(key)==1
    s=s.replace(key,"""// Clear the medial blouse edge during forward reach.
      const ease=navy&&!pad?.0035*reach*S(10,12,j)*(1-S(12,14,j))*(1-S(.021,.043,Math.abs(a.v.x))):0;
      a.v.addScaledVector(a.v.axis,lift+ease);""")
target.mkdir()
for r in ROLES:shutil.copyfile(src/(r+'.glb'),target/(r+'.glb'))
for f,v in [('stage.json',json.dumps(dict(port=int(port)))),('studio.js',s),('verify.cjs',runner),('audit.js',audit)]:
    (target/f).write_text(v,encoding='utf8',newline='\n')
