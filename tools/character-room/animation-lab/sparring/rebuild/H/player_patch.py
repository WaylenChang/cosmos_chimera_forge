"""Apply the H menu against the retained, exact G player. Stop on other edits."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
root=here.parents[5]
before=root/'.local/rebuild40/poles/H/before'
room=here.parent
changes={}
def load(f):return (before/f).read_text(encoding='utf8')
def prepare(f,s):
    target=room/f
    if not (target.read_bytes()==(before/f).read_bytes() or target.read_bytes()==s.encode()):raise ValueError(f)
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","const poleViews={linkH:['baseH','PH'],")
s=s.replace("for(const [id,title] of [['proto'", "for(const [id,title] of [['linkH','雙手近戰 H · 單招與順勢連段'],['proto'")
s=s.replace("async function open(choice,stem){","""async function open(choice,stem){
 const controlH=choice==='baseH';
 if(controlH)choice=stem==='sword_2h'?'R10':reachStems.has(stem)?'PG':'PC';""")
s=s.replace(" const pole=['P0'", " const pole=['PH','P0'").replace("pole?({P0:0","pole?({PH:21,P0:0")
s=s.replace("pole?({P0:'828C","pole?({PH:'H · 順勢連段',P0:'828C")
s=s.replace(" scene.add(root,bones,grid);",""" if(controlH)el.querySelector('h3').textContent=choice.replace(/^P/,'')+' · 單招完整收勢';
 scene.add(root,bones,grid);""")
s=s.replace("poleElements(T,root,row)","poleElements(T,root,revision===21?{...row,revision:20}:row)")
s=s.replace("if(option.value in poleViews)", "if(option.value==='linkH')option.disabled=option.hidden=!sword&&!poleStems.has(stem);\n  else if(option.value in poleViews)")
s=s.replace("if(picker.value in poleViews&&!poleStems.has(stem))", "if(picker.value in poleViews&&!poleStems.has(stem)&&!(sword&&picker.value==='linkH'))")
s=s.replace("S.chain=picker.value==='chain'||S.polish;", "S.inertia=picker.value==='linkH';S.chain=S.inertia||picker.value==='chain'||S.polish;")
s=s.replace("if(S.projectRevision>=15){\n   const c=S.views", """if(S.inertia){
   $('back').href='/?weapon='+encodeURIComponent($('weapon').value)+'&version=PH';
   $('back').textContent='H 版雙人攻防 ↗';
   $('source').textContent=S.views[1].c.id;
   showQueue();
  }else if(S.projectRevision>=15){
   const c=S.views""")
s=s.replace("  for(const id of stages)append(id);","""  // In one-shot playback the end stance is the destination. Returning to
  // the selected clip's start would re-arm a completed finisher.
  if(S.inertia&&!flow.pending.length&&!$('repeat').classList.contains('on')){
   if(current.end==='spin')append(findRole('atk_whirlwind_finish'));
  }else for(const id of stages)append(id);""")
s=s.replace("  for(const id of routes[clips[S.role].start][clips[r].start])","""  const port=S.inertia?flow.parts.at(-1).clip.end:clips[S.role].start;
  for(const id of routes[port][clips[r].start])""")
s=s.replace(" if(S.flow)planFlow();", """ if(S.flow)planFlow();""")
s=s.replace("if(!flow.pending.length&&!flow.lock&&flow.played.length&&lo===0", "if(!flow.pending.length&&!flow.lock&&(S.inertia||flow.played.length)&&lo===0")
s=s.replace("  if(c.event.at&&tags.every", """  if(S.inertia&&c.phases){
   for(const [i,p] of c.phases.entries()){
    const z=(p[1]-flow.resume)/120/S.duration;
    if(z>=0&&z<.98)tags.push([z,['起勢','循環 1','循環 2','終擊'][i]]);
   }
  }
  if(c.event.at&&tags.every""")
s=s.replace(" if(S.flow&&lo===0", " if(S.flow&&lo===0")
s=s.replace(" if(advance)flow.ref.offset.copy(origin);"," if(advance)flow.ref.offset.copy(origin);")
s=s.replace("const txt=names.length?", "const txt=names.length?")
s=s.replace(" $('change').textContent=txt;",""" $('change').textContent=S.inertia&&!names.length?'未接招會完整收勢。播放時選下一招可順勢銜接。':txt;""")
s=s.replace("if(S.drive&&params.get('repeat')==='0'&&", "if(S.drive&&(params.get('repeat')==='0'||(S.inertia&&!params.has('repeat')))&&")
assert 'if(S.inertia){' in s and 'PH:21' in s and 'const port=S.inertia?' in s
prepare('compare.js',s)
s=load('versions.js')
s=s.replace("for(const version of ['PA'", "for(const version of ['PH','PA'")
s=s.replace("if(!poles.has(r.stem))return r;", """if(version==='PH'&&r.stem==='sword_2h'){
    const base=state.banks.priorB.rows.find(v=>v.stem===r.stem);
    return {...base,label:'大劍 · H',pole:'PH'};
   }
   if(!poles.has(r.stem))return r;""")
s=s.replace("if(version==='PA'||", "if(version==='PH'||version==='PA'||")
s=s.replace("poleElements(THREE,a.root,row)","poleElements(THREE,a.root,row.revision===21?{...row,revision:20}:row)")
s=s.replace("items.push(['PA'", "items.push(['PH','雙手近戰 H · 順勢連段與終擊'],['PA'")
s=s.replace("+(poles.has($('one').value)&&$('ver').value==='PG'?", "+($('ver').value==='PH'&&(poles.has($('one').value)||$('one').value==='sword_2h')?'&view=linkH':poles.has($('one').value)&&$('ver').value==='PG'?")
s=s.replace("if(!['PA','PB'","if(!['PH','PA','PB'")
prepare('versions.js',s)
for file,b in changes.items():file.write_bytes(b)
print('Pinned H comparison and duel')


