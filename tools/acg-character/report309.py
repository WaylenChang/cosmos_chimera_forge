"""Verify the 309 mounted sample at vertex and triangle resolution."""
from cloth309 import room,base,clips,read,receipt,digest
from report292 import geometry,measure,np,norm,json
from report289 import metrics
import sys

def check(clip):
    a,b=[read(f,clip) for f in (base,room)]
    assert a['cuts']==b['cuts'] and a['summary']==b['summary']
    assert a['served']['amemori_sumiha-astra_fit.glb']==b['served']['amemori_sumiha-astra_fit.glb']==digest(room.parent/'rain82drape155/amemori_sumiha.glb')
    rows=[]
    for x,y in zip(a['results'],b['results'],strict=True):
        assert x['j']==y['j'] and x['pins']==y['pins']
        assert x['hits']==y['hits'],(clip,y['j'],'thigh contact changed')
        old,new=measure(a,x),measure(b,y)
        shifts=np.zeros(2)
        increases=np.zeros(5)
        changes=[]
        for name,info in a['cuts'].items():
            shape=(2,-1,info['width'],3)
            q=np.array(info['rest']).reshape(shape)
            p,r=[np.array(z['walls'][name]).reshape(shape) for z in (x,y)]
            if np.array_equal(p,r):continue
            shift=norm(p-r).max(axis=(1,2))*1000
            shifts=np.maximum(shifts,shift)
            assert shift[0]==0 and np.array_equal(p[:,0],r[:,0])
            before,after=[np.array(metrics(q,z)[:5]) for z in (p,r)]
            increases=np.maximum(increases,after-before)
            _,v,o=geometry(info,p)
            _,w,h=geometry(info,r)
            assert not (w&~v).any() and not (h&~o).any()
            changes.append(dict(piece=name,shift=float(shift[1]),folds=[int(o.sum()),int(h.sum())],before=before.tolist(),after=after.tolist()))
        rows.append(dict(step=y['j'],before=old,after=new,shift=shifts.tolist(),increases=increases.tolist(),changes=changes))
    return rows

def report():
    data={name:check(name) for name in clips}
    dest=room/'lower289'
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>雨森 · 裙布內襯對照</title><style>body{background:#101d2b;color:#e2e9f0;font:16px system-ui;margin:4vw;max-width:1100px}a,summary{color:#90e0cc}summary{cursor:pointer;padding:12px 0}div{display:grid;grid-template-columns:repeat(2,minmax(0,320px));gap:6px}img{width:100%}section{overflow:auto}td,th{white-space:nowrap;text-align:right;padding:9px;border-bottom:1px solid #365065}</style>
<h1>雨森 · 裙布內襯對照</h1><p>兩版沿用 155 模型及原始裁片。每個取樣位置先按 30 Hz 逐步解算，再以相同鏡頭拍攝穿著和單獨裙布。數值是取樣時各裁片最大的絕對誤差，單位為毫米。接觸只檢查裙布與大腿。</p>
<a href="../../rain82cloth307/pairedFaces/status.html">11 個完整動作的內襯對照</a>''']
    flat=[r for rows in data.values() for r in rows]
    peak=np.max([r['after'] for r in flat],axis=0)
    page.append(f"<p>共 {len(flat)} 個取樣姿勢。裙布外層最大位移 {max(r['shift'][0] for r in flat):.5f} mm，內襯最大位移 {max(r['shift'][1] for r in flat):.4f} mm。外層長度誤差最高 {peak[0]:.5f} mm，內襯長度誤差最高 {peak[1]:.4f} mm，厚度誤差最高 {peak[4]:.5f} mm。</p>")
    page.append('<p>表格中的長寬與厚度為 309 版相對原裁片的誤差。位移為 309 與 307 版在同一影格的差異。箭頭由 307 指向 309，異常數量以三角面為單位。取樣未涵蓋所有影格。</p>')
    for name,rows in data.items():
        page.append(f'<h2>{clips[name]}</h2><section><table><tr><th>影格</th><th>外層長</th><th>內襯長</th><th>外層寬</th><th>內襯寬</th><th>厚度</th><th>外層位移</th><th>內襯位移</th><th>翻面</th><th>對折</th><th>大腿相交</th></tr>')
        for r in rows:
            cells=''.join(f'<td>{x:.5f}</td>' for x in [*r['after'][:5],*r['shift']])
            cells+=''.join(f"<td>{r['before'][k]:.0f} → {r['after'][k]:.0f}</td>" for k in [6,7,8])
            page.append(f"<tr><td>{r['step']}</td>{cells}</tr>")
        page.append('</table></section>')
        for r in rows:
            for piece in r['changes']:
                label=piece['piece']
                note='、'.join(f'{k} {u:.5f} → {v:.5f}' for k,u,v in zip(['外層長','內襯長','外層寬','內襯寬','厚度'],piece['before'],piece['after'],strict=True) if v>u+1e-8)
                status=f'局部誤差增加（mm）　{note}' if note else '這片布的五項最大誤差均未增加'
                page.append(f"<p>第 {r['step']} 幀　{label}　{status}</p>")
        for r in rows:
            j=r['step']
            page.append(f'<details {"open" if r["changes"] else ""}><summary>第 {j} 幀 · 穿著與裙布</summary><div><b>307</b><b>309</b>')
            for k in range(4):
                for f in (base,room):
                    p=f/'lower289'/name/f'{j}_{k}.jpg'
                    assert p.stat().st_size>1000
                    page.append(f'<img loading="lazy" alt="{clips[name]} {j} {k}" src="../../{p.relative_to(room.parent).as_posix()}">')
            page.append('</div></details>')
    (dest/'index.html').write_text(''.join(page)+'</html>',encoding='utf8')
    (dest/'comparison.json').write_text(json.dumps(data,allow_nan=False))
    for name,rows in data.items():
        print(name,len(rows),np.max([r['after'][:5] for r in rows],axis=0),np.sum([r['after'][6:] for r in rows],axis=0),np.max([r['increases'] for r in rows],axis=0))

if __name__=='__main__':
    if len(sys.argv)==1:report()
    else:
        for row in check(sys.argv[1]):print(row['step'],row['changes'],row['after'][8])
