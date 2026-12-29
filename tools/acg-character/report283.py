"""Compare fixed-input maxima without pooling incompatible incoming histories."""
from cloth271 import room as control
from cloth283 import room
from report268 import paired
import html


def report():
    old,new=map(paired,(control,room))
    assert old.keys()==new.keys()
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 283 · 袖布取樣</title>
<style>body{max-width:1100px;margin:2em auto;background:#102031;color:#edf5fc;font:16px/1.6 system-ui}a{color:#b5e5ff}table{width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #456;padding:6px}th{position:sticky;top:0;background:#213951}td:first-child{text-align:left}.up{color:#ffb18c}.down{color:#76dbc2}</style>
<h1>雨森 · 271 與 283 版袖布比較</h1>
<p>每列各取四片袖布中的最大值。以相同姿勢與前一步布料狀態重算，來源版號標示輸入歷史。橘色表示誤差或折角增加，綠色表示減少。步數從 0 起算。</p>
<p><a href="hold283/review.html">完整採礦停頓</a> · <a href="validation283/status.html">六動作連續驗證</a></p>
<table><tr><th>動作與步數</th><th>來源</th><th>271 橫向 mm</th><th>283 橫向 mm</th><th>271 折角 °</th><th>283 折角 °</th><th>283 縱向 mm</th></tr>''']
    for src,motion in sorted({key[:2] for key in old},key=lambda x:(x[1].rsplit('_',1)[0],int(x[1].split('_')[-1]),x[0])):
        keys=[(src,motion,i) for i in range(4)]
        page.append(f'<tr><td>{html.escape(motion)}</td><td>{src}</td>')
        for fn in (lambda r:r['now'],lambda r:r['edge']['turn']):
            a,b=[max(fn(d[k]) for k in keys) for d in (old,new)]
            style='up' if round(b,2)>round(a,2) else 'down' if round(b,2)<round(a,2) else ''
            page.append(f'<td>{a:.2f}</td><td class="{style}">{b:.2f}</td>')
        page.append(f'<td>{max(new[k]["residual"] for k in keys):.4f}</td></tr>')
    (room/'paired283.html').write_text(''.join(page)+'</table></html>',encoding='utf8')


if __name__=='__main__':report()
