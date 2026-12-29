"""Check the 79h screen and render a local comparison, preserving source runs."""
from collections import Counter
import csv
from urllib.request import urlopen
import json
from check_collar77 import BASE, ROLES, digest, require
from hashlib import sha256

current=BASE/'fit79h'
other=BASE/'fit79b'
control=BASE/'fit78f'


def records(root, sub):
    folder=root/sub
    receipt=json.loads((folder/'served.json').read_bytes())
    require(digest(root/'studio.js')==receipt['studio.js'],'Player mismatch')
    port=json.loads((root/'stage.json').read_bytes())['port']
    for name,value in receipt.items():
        path=root/name.replace('-astra_fit','')
        require(digest(path)==value,name)
        if name.endswith('.glb'):
            require(digest(control/path.name)==value,'Model drift')
        if root==current:
            with urlopen(f'http://127.0.0.1:{port}/{name}',timeout=15) as response:
                require(sha256(response.read()).hexdigest()==value,'Live drift')
    rows={}
    for line in (folder/'rows.jsonl').read_text(encoding='utf8').splitlines():
        r=json.loads(line)
        key=r['key']
        require(key not in rows,'Duplicate')
        n=r['index']
        if n==92:
            f=r['fit'][0]
            require(f['on']==f['off']==0 and (root==other or f['recovered']),'Restoration drift '+key)
        require(len(r['fit'])=={92:1,120:5,137:4,94:4,122:4}[n],'Coverage')
        for i in range(8 if n==92 else len(r['fit'])*3):
            require((folder/f'{key}-{i}.jpg').read_bytes()[-2:]==b'\xff\xd9','Missing shot')
        rows[key]=r
    return rows

def check():
    prior=records(other,'review')
    now=records(current,'review')
    expected={f'{r}-{s}-{i}' for r in ROLES for s in ('original','alternate') for i in (92,120,137,94,122)}
    require(set(now)==set(prior)==expected,'Incomplete paired screen')
    ledger=[]
    for key,row in now.items():
        old=prior[key]
        for a,b in zip(old['fit'],row['fit'],strict=True):
            require(a['t']==b['t'],'Phase drift')
            for pair in sorted(set(a['results'])|set(b['results'])):
                x,y=[f['results'].get(pair,[0])[0] for f in (a,b)]
                ledger.append((key,b['t'],pair,x,y))
    print('New, cleared, worsened and lower nonzero mesh-phase counts',
          [sum(rule(a,b) for _,_,_,a,b in ledger) for rule in (
              lambda a,b:a==0<b,lambda a,b:b==0<a,lambda a,b:b>a>0,lambda a,b:a>b>0)])
    with (current/'contacts.csv').open('w',newline='',encoding='utf8') as f:
        out=csv.writer(f)
        out.writerow(['key','phase','pair','79b','79h'])
        out.writerows(ledger)
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>背帶與領襟比較</title>
    <style>body{background:#181b20;color:#f3f4f8;font:16px system-ui;max-width:1360px;margin:auto;padding:24px}
    a{color:#ffc080}section{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}img{width:100%;display:block}
    h2{border-top:1px solid #666;padding-top:20px}table{border-collapse:collapse}th,td{text-align:right;padding:7px 14px;border-bottom:1px solid #484e58}th:first-child,td:first-child{text-align:left}summary{cursor:pointer;padding:12px 0}</style>
    <h1>背帶與領襟比較</h1><p>78f 卸下背包，79h 裝上背包。點圖放大。檢查涵蓋站姿及四種動作取樣，尚有背帶和衣物穿插。<a href="contacts.csv">逐件穿插紀錄</a>（79b 與 79h）</p>''']
    def strip(title,folder,key,ids):
        page.append('<h4>'+title+'</h4><section>')
        for i in ids:
            rel=folder+'/'+key+'-'+str(i)+'.jpg'
            require((current/rel).is_file(),rel)
            page.append(f'<a href="{rel}"><img loading="lazy" src="{rel}" alt="{title}"></a>')
        page.append('</section>')
    for role in ROLES:
        subject='chr_protagonist_'+role
        page.append(f'<h2>{role}</h2>')
        for port,caption in [(18806,'無背帶'),(18818,'有背帶')]:
            page.append(f'<a href="http://127.0.0.1:{port}/character-skill-demo.html?character={subject}&amp;version=local:{subject}:astra_fit">{caption}試衣室</a>　')
        group=now
        page.append('<p><a href="../fit78f/review.html">設定圖及內外層拆解</a></p>')
        labels={92:'站姿',120:'跑步',137:'走路',94:'拾取',122:'潛行'}
        page.append('<table><tr><th>動作</th><th>有相交的取樣</th><th>79b 相交三角形對</th><th>79h 相交三角形對</th></tr>')
        for clip,label in labels.items():
            def rows(data):
                return [f for r in data.values() if r['role']==role and r['index']==clip for f in r['fit']]
            def total(data):
                return sum(hit[0] for f in rows(data) for hit in f['results'].values())
            hits=sum(bool(f['results']) for f in rows(now))
            page.append(f'<tr><td>{label}</td><td>{hits} / {len(rows(now))}</td><td>{total(prior)}</td><td>{total(now)}</td></tr>')
        page.append('</table>')
        counts=Counter()
        affected=0
        for style,title in [('original','原色'),('alternate','替換色')]:
            page.append(f'<details {"open" if style=="original" else ""}><summary>{title}</summary>')
            for idx in [92,120,137,94,122]:
                key=f'{role}-{style}-{idx}'
                row=group[key]
                if idx==92:
                    strip('無背帶', '../fit78f/review',key,[32,33,38,39])
                    strip('有背帶','review',key,[0,1,6,7])
                    strip('有背帶｜左右側面、背面與俯視','review',key,[2,3,4,5])
                else:
                    ids=[4,5,7,8]
                    strip({120:'跑步第 8、9 幀',137:'走路',94:'拾取',122:'潛行'}[idx],'review',key,ids)
                for f in row['fit']:
                    affected+=bool(f['results'])
                    for pair,v in f['results'].items():
                        counts[pair.split('/')[-1]]+=v[0]
            page.append('</details>')
        page.append(f'<p>兩種配色合計 36 個取樣中，{affected} 個有背帶或肩墊與布料相交。</p>')
        print(role,affected,'of 36 phases with sampled crossings',dict(counts))
    (current/'review.html').write_text(''.join(page)+'</html>',encoding='utf8')
if __name__=='__main__':
    check()
