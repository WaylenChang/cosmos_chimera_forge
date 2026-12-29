"""Compare rendered triangle areas and within-panel deformation separately."""
from review175 import baseline
from review172 import report
from local177 import control, room, load
from cloth171 import room as first


def build(room=room,control=control):
    result=baseline(room,control,label="vs"+control.name[-3:],lower="lower")
    report(room,first,control,"faces","faces")
    page=room/"review.html"
    html=page.read_text(encoding="utf8")
    table=f"""<h2>78 個連續姿勢 · 每版 1,397,760 個三角形樣本</h2>
<p>以下面積採用模型實際繪製的三角形。低於配對距離一半的統計包含投影反向。惡化片次按每一姿勢的四片袖布分別計算。</p>
<table><tr><th>指標</th><th>{control.name[-3:]}</th><th>{room.name[-3:]}</th><th>惡化片次</th></tr>"""
    for key,label in [('areaPct','整片面積最大偏差 %'),('thin','投影厚度不足一半'),('reversed','內襯投影反向'),('opposed','內外層朝向相反')]:
        r=result[key]
        table+=f"""<tr><td>{label}</td><td>{round(r['before'],2)}</td><td>{round(r['after'],2)}</td><td>{len(r['worse'])}</td></tr>"""
    table+=f'</table><p><a href="faces/vs{control.name[-3:]}.json">逐片退步紀錄</a>　<a href="faces/lower.json">裙擺與腰繩差異</a></p>'
    samples=load(room/'faces','local.json')
    table+='<h2>十個獨立截圖姿勢 · 局部形變</h2><p>局部面積偏差先取每個三角形面積變化的絕對值，再按原始面積加權，避免同一片布的伸縮互相抵銷。</p>'
    for v,rows in samples.items():
        mean=sum(r['localPct'] for r in rows)/len(rows)
        worst=max(rows,key=lambda r:r['localPct'])
        table+=f"""<p>{v} 版平均局部偏差 {mean:.2f}%，最大 {worst['localPct']:.2f}%（{worst['motion']}，第 {worst['panel']+1} 片）。</p>"""
    table+='<p><a href="faces/local.json">逐片局部量測</a>　<a href="faces/capture_drift.json">重播差異</a></p>'
    page.write_text(html.replace('<article>',table+'<article>',1),encoding='utf8')


if __name__=='__main__':
    build()
