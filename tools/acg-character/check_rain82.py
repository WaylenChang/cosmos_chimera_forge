"""Matched neckline and remount review for Amemori."""
import json,sys
from stage_strap76 import BASE
from check_collar77 import digest
name=sys.argv[1]
off=BASE/name
on=BASE/(name+'pack')
before=BASE/'seat81c'
role='amemori_sumiha'
def read(path):
    data=path/'review'
    for file,h in json.loads((data/'served.json').read_bytes()).items():
        assert digest(path/file.replace('-astra_fit',''))==h
    return {r['key']:r for l in (data/'rows.jsonl').read_bytes().splitlines() if (r:=json.loads(l))['role']==role}
base=read(before)
plain=read(off)
pack=read(on) if '--pack' in sys.argv else {}
assert len(plain)==6 and base.keys()==plain.keys()
page=['''<!doctype html><meta charset=utf-8><title>雨森澄葉 · 領口</title><style>body{background:#18212a;color:#eef4ff;font:16px system-ui;margin:auto;padding:2em;max-width:1200px}section{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}img{width:100%}a{color:#a3dfff}</style><h1>雨森澄葉 · 領口與肩線</h1>頭髮與包體暫時隱藏。點圖放大。''']
def strip(label,root,key,ids):
    page.append('<h3>'+label+'</h3><section>')
    for i in ids:
        rel=f'../{root.name}/review/{key}-{i}.jpg'
        assert (off/rel).read_bytes()[-2:]==b'\xff\xd9'
        page.append(f'<a href="{rel}"><img loading="lazy" src="{rel}"></a>')
    page.append('</section>')
for path,label in [(off,'無背帶'),(on,'有背帶')][:1+bool(pack)]:
    port=json.loads((path/'stage.json').read_bytes())['port']
    page.append(f'　<a href="http://127.0.0.1:{port}/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit">{label}試衣室</a>')
page.append('<h3>設定圖</h3><section>')
for v in ['front','3quarter','side','back']:
    page.append(f'<img src="../../{role}/refs/chr_protagonist_{role}_01_portrait_{v}.png">')
page.append('</section>')
for style,title in [('original','原色'),('alternate','替換色')]:
    page.append('<h2>'+title+'</h2>')
    for index,label in [(92,'站姿'),(94,'拾取 40%'),(120,'跑步第 9 幀')]:
        key=f'{role}-{style}-{index}'
        a=plain[key]['fit'][0]
        assert a['outfit']['pack']=='off'
        if index==92:
            for f in (base[key]['fit'][0],a):
                print(style,[(x[1],x[7]) for x in f['parts'] if x[1] in ['Kosode','Inner','Lapel','Lapel.001']])
        ids=range(8) if index==92 else [1,2]
        strip(label+' · 修正前',before,key,ids)
        strip('修正後',off,key,ids if index==92 else range(3))
        if pack:
            f=pack[key]['fit'][0]
            assert f['t']==a['time'] and f['drift']==0 and f.get('on',0)==f.get('off',0)==0
            print(key,f['drift'],list(f['results']))
            strip('裝上背帶',on,key,ids if index==92 else range(3))
            page.append('受測衣物與骨架位移為零。背帶相交三角形對數 '+str(sum(x[0] for x in f['results'].values())))
(off/'review.html').write_text(''.join(page),encoding='utf8')
