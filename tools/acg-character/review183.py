"""Keep the severe poses separate from the original motion sample."""
from cloth183 import room
from cloth182 import room as previous
from cloth181 import room as baseline
from review182 import summary
from review167 import load
from paired166 import paired
from replay161 import replay
import json,sys,base64


def compare(new=room,old=previous):
    paired(old/'challenge',new/'challenge')
    table='<h2>拉弓、游泳、後滾 · 84 個連續姿勢</h2>'
    table+='<p>依 168 版全動作檢查中縱向布長誤差最高的三個動作選取。列出 182、183 版各自的最大值。穿臂姿勢按取樣時間去重。下方照片依 182 版的問題時間對照。</p>'
    table+='<table><tr><th>動作</th><th>版號</th><th>穿臂姿勢</th><th>最大縱向誤差 mm</th><th>最大橫向誤差 mm</th><th>整片面積最大偏差</th><th>薄點</th></tr>'
    by={}
    for d in (old,new):
        rows=load(d/'challenge','result.json')
        assert sum(len(c['rows']) for c in rows)==84
        for c in rows:
            checks=[w for r in c['rows'] for w in r['walls']]
            assert len(checks)==len(c['rows'])*4 and all(w['count']==4480 for w in checks)
            peaks=load(d/'challenge','audit.json')[c['name']]
            contacts=sum(bool(any(r['hits'])) for r in c['rows'])
            assert contacts==peaks['affected']
            by.setdefault(c['name'],[]).append([d.name[-3:],contacts,peaks['peaks']['length'][0],peaks['peaks']['width'][0],max(abs(w['areaPct']) for w in checks),sum(w['thin'] for w in checks)])
    for name,pair in by.items():
        for v,h,length,width,area,thin in pair:
            table+=f'<tr><td>{name}</td><td>{v}</td><td>{h}</td><td>{length:.3f}</td><td>{width:.2f}</td><td>{area:.2f}%</td><td>{thin}</td></tr>'
    table+='</table><p><a href="challenge/paired.json">逐姿勢接觸變化</a>　<a href="challenge/audit.json">逐動作量測</a></p>'
    (new/'challenge/comparison.json').write_text(json.dumps(by,indent=2))
    print(by)
    shots=[]
    for d in (old,new):
        cap=d/'challengeShots'
        for key in ['served.json','mount.json']:
            if load(cap,key)!=load(d/'challenge',key):raise ValueError(key)
        shots.append(load(cap,'result.json')['results'])
    assert len(shots[0])==4
    for a,b in zip(*shots,strict=True):
        assert a['motion']==b['motion'] and a['body']==b['body']
        table+=f"<h2>{a['motion']}</h2>"
        for d,sample in [(old,a),(new,b)]:
            table+='<b>'+d.name[-3:]+'</b><section>'
            for i,pic in enumerate(sample['pictures']):
                assert pic.startswith('data:image/jpeg;base64,')
                table+=f'<img src="{pic}" loading="lazy" alt="{a["motion"]}">'
                (d/'challengeShots'/f"{a['motion']}_{i}.jpg").write_bytes(base64.b64decode(pic.split(',')[1]))
            table+='</section>'
    page=new/'review.html'
    html=page.read_text(encoding='utf8')
    assert '84 個連續姿勢' not in html
    page.write_text(html.replace('<article>',table+'<article>',1),encoding='utf8')
    replay(new,True,new/'challengeShots/result.json','surface166.cjs')


if __name__=='__main__':
    if '--extra' not in sys.argv:summary(room,baseline)
    if '--main' not in sys.argv:compare()
