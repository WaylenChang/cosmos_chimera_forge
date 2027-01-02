"""Add J to the exact I controls without editing accepted motion or reviews."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
root=here.parents[5]
before=root/'.local/rebuild40/poles/J/before'
room=here.parent
changes={}
def load(f):return (before/f).read_text(encoding='utf8')
def prepare(f,s,target=None):
    target=target or room/f
    if target.read_bytes() not in ((before/f).read_bytes(),s.encode()):raise ValueError(f)
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","const poleViews={sourceJ:['PF','PJ'],linkJ:['PI','PJ'],")
s=s.replace("for(const [id,title] of [['sourceI'", "for(const [id,title] of [['sourceJ','長兵器 F × J · 影片與輸入骨架'],['linkJ','雙手近戰 I × J · 同步連招'],['sourceI'")
s=s.replace(" const pole=['PI'", " const pole=['PJ','PI'").replace("pole?({PI:22","pole?({PJ:23,PI:22")
s=s.replace("pole?({PI:'I", "pole?({PJ:'J · 握持與落腳',PI:'I")
s=s.replace("[21,22].includes(revision)", "[21,22,23].includes(revision)")
s=s.replace("['linkH','linkI']","['linkH','linkI','linkJ']").replace("S.polish=['linkI'","S.polish=['linkJ','linkI'")
s=s.replace("S.polish?'PI':'PH'","S.projectRevision===23?'PJ':S.polish?'PI':'PH'").replace("S.polish?'I':'H'","S.projectRevision===23?'J':S.polish?'I':'H'")
s=s.replace("S.projectRevision===22?'PI'", "S.projectRevision===23?'PJ':S.projectRevision===22?'PI'")
s=s.replace("'sourceI','draftG'","'sourceJ','sourceI','draftG'")
prepare('compare.js',s)
s=load('versions.js')
s=s.replace("['PI','PH'", "['PJ','PI','PH'").replace("if(version==='PI'||","if(version==='PJ'||version==='PI'||")
s=s.replace('[21,22].includes(row.revision)','[21,22,23].includes(row.revision)').replace("items.push(['PI'", "items.push(['PJ','雙手近戰 J · 握持與落腳'],['PI'")
prepare('versions.js',s)
pins={f.name:hashlib.sha256(z).hexdigest() for f,z in changes.items()}
s=load('check_poles_handoff.py').replace('I_PLAYER = {','J_PLAYER = '+json.dumps(pins,indent=4)+'\nI_PLAYER = {')
s=s.replace('                    if file in I_PLAYER', '''                    if file in J_PLAYER and digest(current.read_bytes()) == J_PLAYER[file]:
                        current = DATA / "poles/J/before" / file
                        require(digest(current.read_bytes()) == I_PLAYER[file], f"Changed I control {file}")
                    if file in I_PLAYER''')
prepare('check_poles_handoff.py',s,root/'tools/acg-character/check_poles_handoff.py')
s=load('check_g.py').replace('G_PLAYER,H_PLAYER,I_PLAYER,','G_PLAYER,H_PLAYER,I_PLAYER,J_PLAYER,')
s=s.replace('        if file in I_PLAYER and digest(current.read_bytes())==I_PLAYER[file]:', '''        if file in J_PLAYER and digest(current.read_bytes())==J_PLAYER[file]:
            current=DATA/'poles/J/before'/file
            require(digest(current.read_bytes())==I_PLAYER[file],file)
        if file in I_PLAYER and digest(current.read_bytes())==I_PLAYER[file]:''')
prepare('check_g.py',s,room/'G/check_g.py')
if __name__=='__main__':
    for f,v in changes.items():
        if f.read_bytes()!=v:f.write_bytes(v)
