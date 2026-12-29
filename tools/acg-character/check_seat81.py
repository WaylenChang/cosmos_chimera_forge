"""Verify isolated renders and report matched shoulder and outfit samples."""
import sys,json,statistics
from pathlib import Path
from stage_strap76 import BASE, ROLES
from check_collar77 import digest
before,off,on=[BASE/n for n in ['seat81base','seat81c','seat81c3pack']]
loaded='--pack' in sys.argv
def read(root):
    data=root/'review'
    for file,h in json.loads((data/'served.json').read_bytes()).items():
        path=root/file.replace('-astra_fit','')
        assert digest(path)==h
        if path.suffix=='.glb':assert digest(before/path.name)==h
    rows={}
    for line in (data/'rows.jsonl').read_bytes().splitlines():
        r=json.loads(line)
        key=r['key']
        assert key not in rows
        rows[key]=r
        assert len(r['fit'])==(3 if r['index']==92 and root!=on else 1)
        for f in r['fit']:
            if root==on:
                assert f['drift']==0 and f.get('off',0)==f.get('on',0)==0
                assert len(f['contact'])==2 and f['t']==plain[key]['fit'][0]['time']
            else:
                assert f['outfit']['pack']=='off' and (f['gap'] or 0)<1e-5
    assert len(rows)==(3 if root==before else 18)
    return rows
base=read(before)
plain=read(off)
pack=read(on) if loaded else {}
page=['''<!doctype html><meta charset=utf-8><title>領襟對照</title>
<style>body{max-width:1240px;background:#172029;color:#eef3f5;font:17px system-ui;margin:auto;padding:24px}section{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}img{width:100%}a{color:#a9dbea}summary{cursor:pointer;padding:.8em}h2{border-top:1px solid #769099;padding-top:1em}</style>
<h1>領口與衣襟 · 遮擋物隱藏</h1>包體隱藏時，背帶末端仍連至原背包位置。點圖可放大。動作取樣為拾取 40% 和跑步第 9 幀。''']
def strip(label,root,key,ids):
    page.append('<h4>'+label+'</h4><section>')
    for i in ids:
        rel=f'../{root.name}/review/{key}-{i}.jpg'
        assert (off/rel).read_bytes()[-2:]==b'\xff\xd9'
        page.append(f'<a href="{rel}"><img loading="lazy" src="{rel}"></a>')
    page.append('</section>')
for role in ROLES:
    page.append('<h2>'+dict(roen='洛恩',yeh_chengxi='葉澄汐',amemori_sumiha='雨森澄葉')[role]+'</h2>')
    for port,title in [(18834,'無背帶'),(18837,'背帶單獨顯示')][:1+int(loaded)]:
        code='chr_protagonist_'+role
        page.append(f'<a href="http://127.0.0.1:{port}/character-skill-demo.html?character={code}&amp;version=local:{code}:astra_fit">{title}</a>　')
    key=role+'-original-92'
    page.append('<h4>設定圖</h4>')
    for view in ['front','3quarter','side','back']:
        rel=f'../../{role}/refs/chr_protagonist_{role}_01_portrait_{view}.png'
        assert (off/rel).exists()
        page.append(f'<a href="{rel}"><img style="width:24%" src="{rel}"></a>')
    strip('原色修正前',before,key,range(8))
    for style,title in [('original','原色'),('alternate','替換色')]:
        key=role+'-'+style+'-92'
        page.append(f'<details {"open" if style=="original" else ""}><summary>{title}</summary>')
        strip('無背帶',off,key,range(8))
        strip('內層',off,key,[8,10,12,14])
        strip('外層',off,key,[16,18,20,22])
        if loaded:strip('背帶',on,key,range(8))
        for clip,label in [(94,'拾取'),(120,'跑步')]:
            k=role+'-'+style+'-'+str(clip)
            strip(label+' · 無背帶',off,k,[1,2])
            if loaded:strip(label+' · 背帶',on,k,[1,2])
        page.append('</details>')
    if loaded:
        frames=[f for r in pack.values() if r['role']==role for f in r['fit']]
        hits=sum(bool(f['results']) for f in frames)
        gaps=[v for f in frames for b in f['contact'] for row in b for v in row[1:3]]
        info=f'受測衣物頂點及骨架切換差異為零。背帶與布料相交 {hits}/6 組。兩側間距中位數 {statistics.median(gaps):.1f} mm，最大 {max(gaps):.1f} mm。'
        print(role,hits,statistics.median(gaps),max(gaps))
        page.append('<p>'+info+'</p>')
        for k,r in pack.items():
            if r['role']==role and r['fit'][0]['results']:print(k,list(r['fit'][0]['results']))
for data in [base,plain]:
    for role in ROLES:
        m=data[role+'-original-92']['fit'][0]['measure']
        print(role,statistics.mean(m['edge']) if 'edge' in m else m)
(off/'review.html').write_text(''.join(page),encoding='utf8')
