"""Capture symmetric collar views using the exact two reviewed players."""
from pathlib import Path
import json,os,re,subprocess,sys
from check_collar77 import BASE,ROLES

rooms=['fit78seat1','fit80i']
views=[('正面',0,.02,.62),('左斜前',-.49,.14,.33),('右斜前',.49,.14,.33),
       ('左側',-.59,.03,0),('右側',.59,.03,0),('左斜後',-.49,.12,-.35),
       ('右斜後',.49,.12,-.35),('正後',0,.04,-.62),('前上方',0,.39,.48),
       ('後上方',0,.39,-.48),('左下仰視',-.42,-.18,.38),('右下仰視',.42,-.18,.38)]
def capture(n,folder):
    root=BASE/n
    mounted=n==rooms[1]
    audit=(root/'audit.js').read_text(encoding='utf8')
    audit=audit[audit.index('(()=>{'):audit.index('  const fit=[],tex=[]')]
    cams=''.join(f"    v{i}:['UpperChest',[0,1.357,0],[{x},{y},{z}]],\n" for i,(_,x,y,z) in enumerate(views))
    audit=audit.replace('    straight:',cams+'    straight:').replace('320','448')
    audit+="""
    const pack=LOAD?style:'off';
    selectLayer('dressed');asset.outfit.set('pack',pack);applyVisibility();pose(0);
    let bands=0;
    v.clone.traverseVisible(m=>{
     if(m.isSkinnedMesh&&/^(Shoulder harness|Shoulder strap)/.test(m.userData.name||m.name))bands++;
    });
    if(bands!==(LOAD?2:0))throw Error('Wrong shoulder band count');
    const tex=Array.from({length:COUNT},(_,i)=>shot('v'+i));
    return {tex,role,index,style,bands,clip:c.name};
 };
})();
""".replace('LOAD',json.dumps(mounted)).replace('COUNT',str(len(views)))
    runner=(root/'verify.cjs').read_text(encoding='utf8')
    runner=re.sub(r' for\(const index of .*?for\(const style of .*?\{\n'," for(const index of [92])for(const style of ['original','alternate']){\n",runner)
    runner=runner.replace("fs.readFileSync('audit.js','utf8')",json.dumps(audit))
    runner=runner.replace("process.chdir(__dirname);","process.chdir(__dirname);")
    out=root/(folder+'.cjs')
    with out.open('x',encoding='utf8') as f:f.write(runner)
    env=dict(os.environ,OUT=folder)
    env.pop('QUICK',None)
    subprocess.run(['node',str(out),'detail',*ROLES],check=True,env=env)
    assert json.loads((root/folder/'served.json').read_bytes())==json.loads((root/'review/served.json').read_bytes())

def page(folder):
    target=BASE/rooms[1]/folder
    body=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>三角色衣領｜12 視角</title>
    <style>body{background:#151a20;color:#eef2fa;font:16px/1.6 system-ui;margin:auto;max-width:1220px;padding:16px}a{color:#ffc683}nav{position:sticky;top:0;padding:10px;background:#202833;z-index:1}nav a{display:inline-block;margin-right:14px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,480px),1fr));gap:16px}article{background:#202833;padding:12px;border-radius:8px}figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:4px}img{width:100%;display:block}h2{scroll-margin-top:110px;border-top:1px solid #596773;padding-top:12px}h3{margin:0}figcaption{color:#bfd0df;margin:5px 0}</style>
    <h1>衣領與肩線　12 視角對照</h1><p>同一站姿與鏡位，左圖為無背帶，右圖為有背帶。方位以正面畫面為準。點圖可看原圖。耳機、頭髮及背包保留，遮擋處無法單憑照片確認接觸。</p>
    <a href="../../fit78seat1/review.html">設定圖、分層與動作</a>　<a href="../review.html">背帶穿插紀錄</a>''']
    labels=['洛恩','葉澄曦','雨森澄葉']
    sections=[(r+'-'+s,label+' · '+style) for r,label in zip(ROLES,labels) for s,style in [('original','原色'),('alternate','替換色')]]
    body.append('<nav>'+''.join(f'<a href="#{key}">{label}</a>' for key,label in sections)+'</nav>')
    for n in rooms:
        root=BASE/n
        assert json.loads((root/folder/'served.json').read_bytes())==json.loads((root/'review/served.json').read_bytes())
        records=[json.loads(l) for l in (root/folder/'rows.jsonl').read_bytes().splitlines()]
        assert len(records)==6 and all(r['bands']==(2 if n==rooms[1] else 0) for r in records)
    for key,label in sections:
        body.append(f'<h2 id="{key}">{label}</h2><main>')
        for i,(angle,*_) in enumerate(views):
            body.append(f'<article><h3>{i+1:02d}　{angle}</h3><section>')
            for n,tag in zip(rooms,['無背帶 · 78seat1','有背帶 · 80i']):
                link=f'../../{n}/{folder}/{key}-92-{i}.jpg'
                data=(target/link).read_bytes()
                assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
                body.append(f'<figure><figcaption>{tag}</figcaption><a href="{link}"><img loading="lazy" src="{link}" alt="{label} {angle} {tag}"></a></figure>')
            body.append('</section></article>')
        body.append('</main>')
    (target/'index.html').write_text(''.join(body)+'</html>',encoding='utf8')
    print('Verified',len(sections)*len(views)*2,'views')

if __name__=='__main__':
    if '--page' not in sys.argv:
        for n in rooms:capture(n,sys.argv[1])
    page(sys.argv[1])
