"""Replay every walk frame against the actual pocket mount, both styles."""
import json,subprocess,os,sys
from walk66 import BASE,edit

tag=sys.argv[1]
if tag not in ('66b','66c'):raise ValueError(tag)
root=BASE/('hang61walk'+tag)
folder=root/'support'
if len(sys.argv)==2:
    runner=(root/'audit.cjs').read_text(encoding='utf8')
    audit=(root/'audit.js').read_text(encoding='utf8')
    # Restrict only the diagnostics, not the dressed playback or its visibility.
    audit=edit(audit,'const id=slot+',"""if(!['Hip pocket','Utility strap'].includes(n))return;
  const id=slot+""")
    audit=edit(audit,'if([0,Math.round(steps*.25),Math.round(steps*.5),Math.round(steps*.75)].includes(i)){','{')
    audit=edit(audit,"if(i===0&&mode==='on')","if([0,8,17,25].includes(i)&&mode==='on')")
    audit=edit(audit,"['face','back','profile','hip','front','leg']","['leg']")
    runner=edit(runner,"fs.readFileSync('audit.js'","fs.readFileSync('mount.js'")
    (root/'mount.cjs').write_text(runner,encoding='utf8')
    (root/'mount.js').write_text(audit,encoding='utf8')
    subprocess.run(['node','mount.cjs','detail','amemori_sumiha'],cwd=root,check=True,
                   env=dict(os.environ,OUT='support'))
data=[json.loads(l) for l in (folder/'rows.jsonl').read_bytes().splitlines()]
assert {r['style'] for r in data}=={'original','alternate'} and len(data)==2
assert (folder/'served.json').read_bytes()==(root/'amemori_sumiha/served.json').read_bytes()
for r in data:
    counts=[t['hits'].get('bottoms/Hip pocket|bottoms/Utility strap',0) for t in r['fit']]
    print(r['style'],len(counts),min(counts),max(counts),'misses',counts.count(0))
    assert len(counts)==68 and min(counts)>0
