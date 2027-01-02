"""Register K as a sibling. Keep all earlier controls and check their layer pins."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
root=here.parents[5]
before=root/'.local/rebuild40/poles/K/before'
room=here.parent
changes={}
def load(f):return (before/f).read_text(encoding='utf8')
def prepare(f,s,target=None):
    target=target or room/f
    if target.read_bytes() not in ((before/f).read_bytes(),s.encode()):raise ValueError(f)
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","const poleViews={sourceK:['PF','PK'],linkK:['PJ','PK'],")
s=s.replace("for(const [id,title] of [['sourceJ'", "for(const [id,title] of [['sourceK','長兵器 F × K · 影片與輸入骨架'],['linkK','雙手近戰 J × K · 同步連招'],['sourceJ'")
s=s.replace(" const pole=['PJ'", " const pole=['PK','PJ'").replace("pole?({PJ:23","pole?({PK:24,PJ:23")
s=s.replace("pole?({PJ:'J", "pole?({PK:'K · 收招與換腳',PJ:'J")
s=s.replace("[21,22,23].includes(revision)", "[21,22,23,24].includes(revision)")
s=s.replace("['linkH','linkI','linkJ']","['linkH','linkI','linkJ','linkK']").replace("S.polish=['linkJ'","S.polish=['linkK','linkJ'")
s=s.replace("S.projectRevision===23?'PJ'", "S.projectRevision===24?'PK':S.projectRevision===23?'PJ'").replace("S.projectRevision===23?'J'","S.projectRevision===24?'K':S.projectRevision===23?'J'")
s=s.replace("'sourceJ','sourceI'","'sourceK','sourceJ','sourceI'")
prepare('compare.js',s)
s=load('versions.js')
s=s.replace("['PJ','PI'", "['PK','PJ','PI'").replace("if(version==='PJ'||","if(version==='PK'||version==='PJ'||")
s=s.replace('[21,22,23].includes(row.revision)','[21,22,23,24].includes(row.revision)').replace("items.push(['PJ'", "items.push(['PK','雙手近戰 K · 收招與換腳'],['PJ'")
prepare('versions.js',s)
pins={f.name:hashlib.sha256(z).hexdigest() for f,z in changes.items()}
s=load('check_poles_handoff.py').replace('J_PLAYER = {','K_PLAYER = '+json.dumps(pins,indent=4)+'\nJ_PLAYER = {')
s=s.replace('                    if file in J_PLAYER', '''                    if file in K_PLAYER and digest(current.read_bytes()) == K_PLAYER[file]:
                        current = DATA / "poles/K/before" / file
                        require(digest(current.read_bytes()) == J_PLAYER[file], f"Changed J control {file}")
                    if file in J_PLAYER''')
prepare('check_poles_handoff.py',s,root/'tools/acg-character/check_poles_handoff.py')
s=load('check_g.py').replace('G_PLAYER,H_PLAYER,I_PLAYER,J_PLAYER,','G_PLAYER,H_PLAYER,I_PLAYER,J_PLAYER,K_PLAYER,')
s=s.replace('        if file in J_PLAYER and digest(current.read_bytes())==J_PLAYER[file]:', '''        if file in K_PLAYER and digest(current.read_bytes())==K_PLAYER[file]:
            current=DATA/'poles/K/before'/file
            require(digest(current.read_bytes())==J_PLAYER[file],file)
        if file in J_PLAYER and digest(current.read_bytes())==J_PLAYER[file]:''')
prepare('check_g.py',s,room/'G/check_g.py')
if __name__=='__main__':
    for f,v in changes.items():
        if f.read_bytes()!=v:f.write_bytes(v)
