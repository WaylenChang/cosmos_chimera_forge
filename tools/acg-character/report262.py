"""Compare continuous mounted samples with independent frozen-state estimates."""
from cloth262 import source,room,digest
import json


def report():
    out=room/'width262'
    prior=source/'width262'
    for root in (source,room):
        served=json.loads((root/'width262/served.json').read_bytes())
        assert digest(root/'studio.js')==served['studio.js']
    frames=json.loads((out/'rows.json').read_bytes())
    frozen={s['motion']:s['timings205'] for s in json.loads((room/'width262.json').read_bytes())['samples']}
    assert set(frames)==set(frozen)
    previous={c['name']:c['rows'] for tag in ('challenge','faces') for c in json.loads((room.parent/'rain82cloth261'/tag/'result.json').read_bytes())}
    labels={'chr_run':'跑步','chr_atk_bow_cone':'弓箭'}
    def peak(values):
        return max(abs(v) for pair in values for v in pair[:2])
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 · 袖布橫向長度</title>
<style>body{background:#111b27;color:#edf4fa;font:16px/1.6 system-ui;margin:2em auto;max-width:1000px;padding:0 1em}a{color:#9cdcff}table{width:100%}th,td{text-align:right;padding:8px;border-bottom:1px solid #3c5570}div{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}img{width:100%}b{text-align:center;background:#223751;position:sticky;top:0}summary{cursor:pointer;padding:10px 0}</style>
<h1>雨森 · 右袖與肩部接縫</h1>
<p>依 258 版橫向縮短與拉伸的極值選取四個姿勢。各數值為四片袖布中單排布長與原裁片的最大絕對差，單位為 mm。固定輸入只重算布面，連續測試則從動作開頭逐步解算。姿勢編號由 0 起算。</p>
<p><a href="../validation262/status.html">六動作檢查</a> · <a href="../hold262/review.html">採礦停頓</a></p>
<table><tr><th>動作</th><th>258 連續</th><th>261 連續</th><th>262 固定輸入</th><th>262 連續</th><th>262 與 261 差值</th></tr>''']
    sections=[]
    for key,values in frames.items():
        name,j=key.rsplit('_',1)
        label=f'{labels[name]} 第 {j} 步'
        a,b=[max(r[k] for r in frozen[key]) for k in ('old','now')]
        prev=peak(previous[name][int(j)]["strain"])
        c=peak(values)
        print(key,round(a,3),round(prev,3),round(b,3),round(c,3))
        page.append(f'<tr><td>{label}</td><td>{a:.2f}</td><td>{prev:.2f}</td><td>{b:.2f}</td><td>{c:.2f}</td><td>{c-prev:+.2f}</td></tr>')
        sections.append(f'<details open><summary>{label}</summary><div><b>258</b><b>262</b>')
        for i in (0,3,1,2,4):
            for prefix in ('../../rain82cloth258/width262/',''):
                path=f'{prefix}{key}_{i}.jpg'
                assert (out/path).is_file()
                sections.append(f'<img loading="lazy" alt="{label} 視角 {i}" src="{path}">')
        sections.append('</div></details>')
    (out/'index.html').write_text(''.join(page+['</table><p>下圖左為 258，右為 262。弓箭第 20 步右袖仍擠在手臂附近。固定輸入檢查中，該步內外層局部間距不足的三角形由 195 增至 340，仍需改善。</p>']+sections+['</html>']),encoding='utf8')


if __name__=='__main__':
    report()
