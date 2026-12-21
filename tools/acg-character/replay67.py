"""Dense focused replay in the same existing browser. Never modifies the room."""
import json,sys,os,subprocess,re
from collections import Counter
from walk67 import BASE,edit

tag=sys.argv[1]
if tag not in ('66c','67a','67b','67c','67d'):raise ValueError(tag)
root=BASE/('hang61walk'+tag)
out=root/'dense'
roles=['yeh_chengxi','amemori_sumiha']
if len(sys.argv)==2:
    runner=(root/'audit.cjs').read_text(encoding='utf8')
    audit=(root/'audit.js').read_text(encoding='utf8')
    audit=edit(audit,'const id=slot+',"""const rain=role==='amemori_sumiha';
  if(!(rain?/^(Waist sling|Knife pleat|Fingerless glove|Knuckle|Thumb gusset|Hip pocket|Utility strap)/:/^(Crystal|Refraction|Satchel|Netting)/).test(n))return;
  const id=slot+""")
    audit=edit(audit,"targets[role].test(n)", "(rain?/^(Waist sling|Hip pocket)/:/^(Crystal|Refraction)/).test(n)")
    audit=edit(audit,"if(a===b||", "if(b.target||a===b||")
    audit=edit(audit,'if([0,Math.round(steps*.25),Math.round(steps*.5),Math.round(steps*.75)].includes(i)){',"""if(role==='amemori_sumiha'||mode==='on'){""")
    audit=edit(audit,"if(i===0&&mode==='on')","if([0,8,17,25].includes(i)&&mode==='on')")
    start=audit.index("['face','back','profile','hip','front','leg'")
    audit=audit[:start]+"(role==='amemori_sumiha'?['leg','hip']:['hip'])"+audit[audit.index(']',start)+1:]
    runner=edit(runner,"fs.readFileSync('audit.js'","fs.readFileSync('dense.js'")
    (root/'dense.cjs').write_text(runner,encoding='utf8')
    (root/'dense.js').write_text(audit,encoding='utf8')
    subprocess.run(['node','dense.cjs','detail',*roles],cwd=root,check=True,env=dict(os.environ,OUT='dense'))
rows=[json.loads(l) for l in (out/'rows.jsonl').read_bytes().splitlines()]
assert len(rows)==4
for r in rows:
    role=r['role']
    pins=json.loads((root/role/'served.json').read_bytes())
    receipt=json.loads((out/'served.json').read_bytes())
    assert all(receipt[k]==v for k,v in pins.items())
    assert r['peaks']==next(json.loads(l)['peaks'] for l in (BASE/'hang61walk66c'/role/'rows.jsonl').read_bytes().splitlines() if json.loads(l)['style']==r['style'])
    assert len(r['fit'])==(68 if role==roles[1] else 34)
    cuts=Counter();poses=Counter()
    for f in r['fit']:
        phase=set()
        for key,n in f['hits'].items():
            pair=re.sub(r'\.\d+','','|'.join(t.split('/')[-1] for t in key.split('|')))
            cuts[pair]+=n;phase.add(pair)
        poses.update(phase)
        if role==roles[1]:assert 'Hip pocket|Utility strap' in phase
        else:assert sum(k.startswith('pack/Crystal') for k in f['info'] if '|' not in k)==3
    print(role,r['style'],dict(cuts),dict(poses))
