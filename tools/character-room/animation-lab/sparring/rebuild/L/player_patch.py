"""Pin a new comparison menu above the archived K controls."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
root=here.parents[5]
before=root/'.local/rebuild40/poles/L/before'
room=here.parent
changes={}
def load(f):return (before/f).read_text(encoding='utf8')
def prepare(f,s,target=None):
    target=target or room/f
    prior=before.parent/'prototype'/f
    allowed=[(before/f).read_bytes(),s.encode()]
    if prior.exists():allowed.append(prior.read_bytes())
    if target.read_bytes() not in allowed:raise ValueError(f)
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","const poleViews={sourceL:['PF','PL'],linkL:['PK','PL'],")
s=s.replace("for(const [id,title] of [['sourceK'", "for(const [id,title] of [['sourceL','長兵器 F × L · 影片與輸入骨架'],['linkL','雙手近戰 K × L · 同步連招'],['sourceK'")
s=s.replace(" const pole=['PK'", " const pole=['PL','PK'").replace("pole?({PK:24","pole?({PL:25,PK:24")
s=s.replace("pole?({PK:'K", "pole?({PL:'L · 發力與彈反',PK:'K")
s=s.replace("[21,22,23,24].includes(revision)", "[21,22,23,24,25].includes(revision)")
s=s.replace("'linkJ','linkK']","'linkJ','linkK','linkL']").replace("S.polish=['linkK'","S.polish=['linkL','linkK'")
s=s.replace("S.projectRevision===24?'PK'", "S.projectRevision===25?'PL':S.projectRevision===24?'PK'").replace("S.projectRevision===24?'K'","S.projectRevision===25?'L':S.projectRevision===24?'K'")
s=s.replace("'sourceK','sourceJ'","'sourceL','sourceK','sourceJ'")
prepare('compare.js',s)
s=load('versions.js')
s=s.replace("['PK','PJ'", "['PL','PK','PJ'").replace("if(version==='PK'||","if(version==='PL'||version==='PK'||")
s=s.replace('[21,22,23,24].includes(row.revision)','[21,22,23,24,25].includes(row.revision)').replace("items.push(['PK'", "items.push(['PL','雙手近戰 L · 發力與彈反'],['PK'")
anchor=" if(state.banks.A.rows.some(r=>r.stem===q.get('opponent')))$('two').value=q.get('opponent');\n await load();"
assert anchor in s
s=s.replace(anchor,anchor.split('\n')[0]+"""
 for(const id of ['policy','gap','offset']){
  if(q.has(id)&&Array.from($(id).options).some(o=>o.value===q.get(id)))$(id).value=q.get(id);
 }
 await load();
 if(q.get('at')==='contact'&&state.mode==='duel'&&state.sim?.turns.length){
  state.play(false);
  state.seek(state.sim.turns[0].wall);
 }""")
s=s.replace(' const loadAsset=actor;', (here/'clash.js').read_text(encoding='utf-8-sig')+'\n const loadAsset=actor;')
prepare('versions.js',s)
pins={f.name:hashlib.sha256(z).hexdigest() for f,z in changes.items()}
s=load('check_poles_handoff.py').replace('K_PLAYER = {','L_PLAYER = '+json.dumps(pins,indent=4)+'\nK_PLAYER = {')
s=s.replace('                    if file in K_PLAYER', '''                    if file in L_PLAYER and digest(current.read_bytes()) == L_PLAYER[file]:
                        current = DATA / "poles/L/before" / file
                        require(digest(current.read_bytes()) == K_PLAYER[file], f"Changed K control {file}")
                    if file in K_PLAYER''')
prepare('check_poles_handoff.py',s,root/'tools/acg-character/check_poles_handoff.py')
s=load('check_g.py').replace('J_PLAYER,K_PLAYER,DATA','J_PLAYER,K_PLAYER,L_PLAYER,DATA')
s=s.replace('        if file in K_PLAYER and digest(current.read_bytes())==K_PLAYER[file]:', '''        if file in L_PLAYER and digest(current.read_bytes())==L_PLAYER[file]:
            current=DATA/'poles/L/before'/file
            require(digest(current.read_bytes())==K_PLAYER[file],file)
        if file in K_PLAYER and digest(current.read_bytes())==K_PLAYER[file]:''')
prepare('check_g.py',s,room/'G/check_g.py')
if __name__=='__main__':
    for f,v in changes.items():
        if f.read_bytes()!=v:f.write_bytes(v)

