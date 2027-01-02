"""Version I menu additions against exact saved H player bytes."""
from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
root=here.parents[5]
before=root/'.local/rebuild40/poles/I/before'
room=here.parent
changes={}
def load(f):return (before/f).read_text(encoding='utf8')
def prepare(f,s,target=None):
    target=target or room/f
    if target.read_bytes() not in ((before/f).read_bytes(),s.encode()):raise ValueError(f)
    changes[target]=s.encode()
s=load('compare.js')
s=s.replace("const poleViews={","const poleViews={sourceI:['PF','PI'],linkI:['PH','PI'],")
s=s.replace("for(const [id,title] of [['linkH'", "for(const [id,title] of [['sourceI','長兵器 F × I · 影片與輸入骨架'],['linkI','雙手近戰 H × I · 同步連招'],['linkH'")
s=s.replace(" const pole=['PH'", " const pole=['PI','PH'").replace("pole?({PH:21","pole?({PI:22,PH:21")
s=s.replace("pole?({PH:'H", "pole?({PI:'I · 控距與重擊',PH:'H")
s=s.replace("revision===21?", "[21,22].includes(revision)?")
s=s.replace("option.value==='linkH'","['linkH','linkI'].includes(option.value)").replace("picker.value==='linkH'","['linkH','linkI'].includes(picker.value)")
s=s.replace("S.polish=['polish'","S.polish=['linkI','polish'")
s=s.replace("+'&version=PH';","+'&version='+(S.polish?'PI':'PH');").replace("textContent='H 版雙人","textContent=(S.polish?'I':'H')+' 版雙人")
s=s.replace("S.projectRevision===20?'PG'", "S.projectRevision===22?'PI':S.projectRevision===20?'PG'")
s=s.replace("'draftG','sourceG','craftG'].includes(params", "'sourceI','draftG','sourceG','craftG'].includes(params")
prepare('compare.js',s)
s=load('versions.js')
s=s.replace("['PH','PA'", "['PI','PH','PA'").replace("version==='PH'&&r.stem", "['PI','PH'].includes(version)&&r.stem")
s=s.replace("label:'大劍 · H',pole:'PH'", "label:'大劍 · '+version[1],pole:version").replace("if(version==='PH'||", "if(version==='PI'||version==='PH'||")
s=s.replace('row.revision===21?','[21,22].includes(row.revision)?').replace("items.push(['PH'", "items.push(['PI','雙手近戰 I · 控距與重擊'],['PH'")
s=s.replace("($('ver').value==='PH'&&", "(['PI','PH'].includes($('ver').value)&&").replace("?'&view=linkH':","?'&view=link'+$('ver').value[1]:")
prepare('versions.js',s)
pins={f.name:hashlib.sha256(z).hexdigest() for f,z in changes.items()}
s=load('check_poles_handoff.py').replace('H_PLAYER = {','I_PLAYER = '+json.dumps(pins,indent=4)+'\nH_PLAYER = {')
s=s.replace('                    if file in H_PLAYER', '''                    if file in I_PLAYER and digest(current.read_bytes()) == I_PLAYER[file]:
                        current = DATA / "poles/I/before" / file
                        require(digest(current.read_bytes()) == H_PLAYER[file], f"Changed H control {file}")
                    if file in H_PLAYER''')
prepare('check_poles_handoff.py',s,root/'tools/acg-character/check_poles_handoff.py')
s=load('check_g.py').replace('G_PLAYER,H_PLAYER,','G_PLAYER,H_PLAYER,I_PLAYER,')
s=s.replace('        if file in H_PLAYER and digest(actual.read_bytes())==H_PLAYER[file]:', '''        current=actual
        if file in I_PLAYER and digest(current.read_bytes())==I_PLAYER[file]:
            current=DATA/'poles/I/before'/file
            require(digest(current.read_bytes())==H_PLAYER[file],file)
        if file in H_PLAYER and digest(current.read_bytes())==H_PLAYER[file]:''')
prepare('check_g.py',s,room/'G/check_g.py')
for f,v in changes.items():
    if f.read_bytes()!=v:f.write_bytes(v)

