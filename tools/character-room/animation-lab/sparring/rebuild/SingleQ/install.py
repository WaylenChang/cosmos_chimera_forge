"""Install additive room controls only against the exact retained predecessor."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
room=here.parent
root=here.parents[5]
d=root/'.local/rebuild40/SingleQ'
before=d/'before'
changes={}
def load(n):return (before/n).read_text(encoding='utf8')
def prepare(n,s,target=None):
    target=target or room/n
    old=target.read_bytes()
    valid=[(before/n).read_bytes(),s.encode()]
    for p in d.glob('menu*/'+n):valid.append(p.read_bytes())
    assert old in valid,n
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","""const singleStems=new Set(['dual','sword_1h','sword_shield_guard','axe_1h','dagger_wand_1h']);
const singles={sourceV:['Q0','QV'],craftV:['QD','QV'],linkV:['Q0','QV'],sourceU:['Q0','QU'],craftU:['QD','QU'],linkU:['Q0','QU'],sourceT:['Q0','QT'],craftT:['QQ','QT'],linkT:['Q0','QT'],draftQ:['Q0','QD'],sourceQ:['Q0','QQ'],craftQ:['QD','QQ'],linkQ:['Q0','QQ']};
for(const [id,title] of Object.entries({sourceV:'單手 · 828C 原版 × V',craftV:'單手 · 雛型 × V',linkV:'單手 · 原版 × V 連招',sourceU:'單手 · 828C 原版 × U',craftU:'單手 · 雛型 × U',linkU:'單手 · 原版 × U 連招',sourceT:'單手 · 828C 原版 × T',craftT:'單手 · Q × T 持握',linkT:'單手 · 原版 × T 連招',draftQ:'單手 · 原版 × 雛型',sourceQ:'單手 · 828C 原版 × Q',craftQ:'單手 · 雛型 × Q',linkQ:'單手 · 原版 × Q 連招'}))$('old').add(new Option(title,id));
const poleViews={...singles,""")
s=s.replace("const pole=['PL'","const single=choice.startsWith('Q');const pole=single||['PL'").replace("const revision=pole?", "const revision=single?({Q0:26,QD:27,QQ:28,QT:29,QU:30,QV:31})[choice]:pole?")
s=s.replace("stem+(pole?", "stem+(single?'_sq'+choice[1]:pole?").replace("textContent=pole?","textContent=single?({Q0:'828C · 原版轉移',QD:'D · 換握雛型',QQ:'Q · 單手近戰',QT:'T · 握持與盾位',QU:'U · 單手近戰',QV:'V · 單手近戰'})[choice]:pole?")
s=s.replace("if(['linkH','linkI'", "if(option.value in singles)option.disabled=option.hidden=!singleStems.has(stem);\n  else if(['linkH','linkI'")
s=s.replace(" if(picker.value in poleViews&&!poleStems.has(stem)", """ if(picker.value in singles&&!singleStems.has(stem))picker.value='project';
 if(!(picker.value in singles)&&picker.value in poleViews&&!poleStems.has(stem)""")
s=s.replace("S.poles=picker.value in poleViews","S.single=picker.value in singles;S.poles=picker.value in poleViews").replace("S.inertia=['linkH'","S.inertia=['linkV','linkU','linkT','linkQ','linkH'")
s=s.replace("  if(S.inertia){\n   $('back')", """  if(S.single){
   const c=S.views[1].c;
   $('back').href='/?weapon='+$('weapon').value+'&version='+choicesQ();
   $('back').textContent='單手攻防 ↗';
   $('source').textContent=c.id+' · 828C 0–'+c.inputFrames[1]+'f';
   $('change').textContent=c.mounted.join(' / ')+' · '+(c.grip==='reverse'?'鬆指、樞轉、反手刺、回握':c.grip==='forward'?'正手直刺':'原動作與握點對照');
   if(S.flow)showQueue();
  }else if(S.inertia){
   $('back')""")
s=s.replace('function planFlow(){',"""function choicesQ(){return singles[$('old').value][1]}
"""+(here/'queue.js').read_text(encoding='utf8')+'\nfunction planFlow(){')
s=s.replace(" const stages=meta.transitions", " if(S.single&&flow.pending.length)singleJoin(v,S.role,next);\n const stages=meta.transitions")
s=s.replace("&&current.event.at&&clips[next].event.at","&&(S.single?!!meta.combinations[S.role]?.[next]:current.event.at&&clips[next].event.at)")
s=s.replace("if(S.poles){\n    v.root.getObjectByName", "if(S.poles&&!S.single){\n    v.root.getObjectByName")
s=s.replace("S.poles?'雙手近戰全部動作'", "S.single?'單手近戰全部動作':S.poles?'雙手近戰全部動作'")
s=s.replace("const toolOf=v=>", """const toolOf=v=>v.row.revision>=26?v.root.children.find(o=>o.name.endsWith((v.row.clips[v.bound]?.event?.key||v.row.clips[v.bound]?.working||'').split('-')[0])&&o.name.startsWith('Tool'))||v.root.children.find(o=>o.name.startsWith('Tool54_')):""")
s=s.replace("   const clip=T.AnimationClip.findByName(v.pack.animations,item.id);","""   const clip=T.AnimationClip.findByName(v.pack.animations,item.id);
   const sword=S.single?toolOf({...v,bound:item.id}):toolOf(v);""")
s=s.replace("if(S.single&&flow.pending.length)","if(S.single&&(flow.pending.length||repeatChain()))")
s=s.replace("c.mounted.join(' / ')","c.mounted.filter(x=>!(x.includes('shield')&&vHidden())).join(' / ')").replace("vHidden()","S.views[1].row.stem==='sword_1h'&&!c.id.startsWith('chr_wpn_')")
s=s.replace("const h=feetView?", "const h=S.single&&!close&&!feetView?Math.max(2.70,3.35/ar)*zoom:feetView?")

prepare('compare.js',s)
s=load('versions.js').replace("  const pole=!!row.pole;", """  if(['Q0','QD','QQ','QT','QU','QV'].includes(version)){
   if(!singleSet.has(row.stem))return loadAsset(row,'B',side);
   const stem=row.stem+'_sq'+version[1],url='/B/'+stem+'.glb';
   const head=await fetch(url,{headers:{Range:'bytes=0-19'}});
   if(!head.ok)throw Error(url);
   const len=new DataView(await head.arrayBuffer()).getUint32(12,true);
   const data=await fetch(url,{headers:{Range:'bytes=20-'+(19+len)}}).then(r=>r.json());
   if(data.asset.extras.control!==row.sha256||data.asset.extras.stage!=='SQ'+version[1])throw Error('單手版本不符');
   const clips=Object.fromEntries(data.animations.map(x=>[x.name,x.extras]));
   const a=await loadAsset({...row,stem},'B',side);
   a.row={...row,clips};
   if(!side&&state.mode==='single')setOptions('take',Object.entries(clips).map(([k,c])=>[k,c.label]),$('take').value);
   return a;
  }
  const pole=!!row.pole;""")
s=s.replace(" const items=[['priorA'", """ const singleSet=new Set(['dual','sword_1h','sword_shield_guard','axe_1h','dagger_wand_1h']);
 for(const id of ['Q0','QD','QQ','QT','QU','QV'])state.banks[id]=state.banks.priorB;
 const items=[['priorA'""")
s=s.replace(" setOptions('ver',items,", """ items.push(['Q0','單手 · 828C 轉移'],['QD','單手 · D 雛型'],['QQ','單手 · Q 精修'],['QT','單手 · T 握持與盾位'],['QU','單手 · U 支撐與反擊'],['QV','單手 · V 連招與反擊']);
 setOptions('ver',items,""")
s=s.replace("  location.href='/compare?weapon='", """  if(singleSet.has($('one').value)&&$('ver').value.startsWith('Q')){
   location.href='/compare?weapon='+$('one').value+'&role='+s+'&view='+($('ver').value==='QD'?'draftQ':$('ver').value==='QT'?'linkT':$('ver').value==='QU'?'linkU':$('ver').value==='QV'?'linkV':'linkQ');return;
  }
  location.href='/compare?weapon='""")
prepare('versions.js',s)
pins={p.name:hashlib.sha256(v).hexdigest() for p,v in changes.items()}
for n in ['check_poles_handoff.py','check_g.py']:
    x=load(n)
    if n=='check_g.py':x=x.replace('L_PLAYER,DATA','L_PLAYER,Q_PLAYER,DATA')
    else:x=x.replace('L_PLAYER =','Q_PLAYER = '+repr(pins)+'\nL_PLAYER =')
    i=x.index('if file in L_PLAYER')
    space=' '*(i-x.rfind('\n',0,i)-1)
    x=x[:i]+('if file in Q_PLAYER and digest(current.read_bytes()) == Q_PLAYER[file]:\n'+space+'    current=DATA/"SingleQ/before"/file\n'+space+'    require(digest(current.read_bytes())==L_PLAYER[file],file)\n'+space)+x[i:]
    prepare(n,x,room/'G'/n if n=='check_g.py' else root/'tools/acg-character'/n)
x=load('check_melee_handoff.py')
i=x.index('    if live:\n        check(ROOM / "L/check_l.py")')
j=x.index('    banks(poses)',i)
x=x[:i]+'''    sys.path.insert(0, str(ROOM / "L"))
    try:
        from check_l import check_archive
        for stage, successor in zip("HIJKL", ("I", "J", "K", "L", "../SingleQ")):
            check_archive(stage, POLES / stage / f"{stage}-review.zip", successor)
        if live:
            from check_l import verify as verify_l, read, D
            require(verify_l()[0] == read(D/"summary.json"), "L summary changed")
    finally:
        sys.path.pop(0)
'''+x[j:]
prepare('check_melee_handoff.py',x,root/'tools/acg-character/check_melee_handoff.py')
snap=d/('menu-'+pins['compare.js'][:12]+'-'+pins['versions.js'][:12])
snap.mkdir(exist_ok=True)
for p,v in changes.items():
    f=snap/p.name
    if f.exists():assert f.read_bytes()==v
    else:f.write_bytes(v)
    if p.read_bytes()!=v:p.write_bytes(v)
print(pins)
