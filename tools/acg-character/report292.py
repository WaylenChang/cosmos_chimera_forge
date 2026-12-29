"""Mounted comparison of both waist walls on identical source cuts."""
from cloth292 import room,base
from cloth288 import room as control
from compare289 import read,summarize
from join290 import join
from report289 import metrics,norm,np
import json
clips={'chr_run':'跑步','chr_interact_pickup':'拾取','chr_swim_move':'游泳'}


def geometry(info,points):
    v=np.array(points).reshape(2,-1,3)
    q=np.array(info['rest']).reshape(v.shape)
    faces=np.array(info['indices']).reshape(-1,3)
    i,j,k=faces[faces.max(axis=1)<v.shape[1]].T
    def normals(p):return np.cross(p[:,j]-p[:,i],p[:,k]-p[:,i])
    def sign(p):
        d=p[1]-p[0]
        return np.sign(((d[i]+d[j]+d[k])*normals(p)[0]).sum(axis=1))
    n=normals(v)
    area=100*(norm(n).sum(axis=1)/norm(normals(q)).sum(axis=1)-1)
    return area,(sign(v)*sign(q)<0),((n[0]*n[1]).sum(axis=1)<0)


def measure(data,s):
    vals=[]
    for name,info in data['cuts'].items():
        shape=(2,-1,info['width'],3)
        raw=s['walls'][name]
        p=np.array(raw).reshape(shape)
        q=np.array(info['rest']).reshape(shape)
        a,r,o=geometry(info,raw)
        vals.append([*metrics(q,p)[:5],max(abs(a)),sum(r),sum(o)])
    v=np.array(vals)
    assert np.isfinite(v).all() and v[:,0].max()<.001 and v[:,4].max()<.001
    return [*v[:,:6].max(axis=0),*v[:,6:].sum(axis=0),sum(map(len,s['hits'].values()))]


def report(room=room,base=base,control=control):
    folders=[control,base,room]
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 · 裙裝與內襯</title>
<style>body{max-width:1140px;margin:2em auto;background:#102031;color:#edf5fc;font:16px/1.6 system-ui}a{color:#bee6ff}table{width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #456;padding:6px}th,b{position:sticky;top:0;background:#213951}div{display:grid;grid-template-columns:repeat(3,1fr);gap:.4em;text-align:center}img{width:100%}summary{cursor:pointer;margin:14px 0}</style>
<h1>雨森 · 裙裝與內襯</h1>
<p>同一套 155 模型與預設穿戴，從每個動作起點連續解算。每個動作取三個姿勢，統計紅裙、外裙、圍裙及垂掛布片。數值為各項最大絕對誤差，長度單位為 mm。面積按實際三角網格計算。</p>
<p>反向為內襯相對外層的方向與裁片相反，對折為內外三角面法向相反。碰撞計算布片與大腿皮膚相交的三角面數。三欄都累加三個姿勢，無法排除取樣之間或衣物各層間的穿透。</p>''']
    if (room/'survey294/status.html').exists():
        page.append('<p><a href="../survey294/status.html">全動作即時檢查</a></p>')
    summary={}
    for clip,label in clips.items():
        records=[read(f,clip) for f in folders]
        assert all(d['cuts']==records[0]['cuts'] and d['summary']==records[0]['summary'] for d in records)
        page.append(f'<h2>{label}</h2><table><tr><th>版本</th><th>外層長</th><th>內襯長</th><th>外層寬</th><th>內襯寬</th><th>厚度</th><th>面積 %</th><th>反向</th><th>對折</th><th>碰撞</th></tr>')
        summary[clip]={}
        for f,data in zip(folders,records):
            vals=np.array([measure(data,s) for s in data['results']])
            m=[*vals[:,:6].max(axis=0),*vals[:,6:].sum(axis=0)]
            ver=f.name[-3:]
            summary[clip][ver]=m
            print(clip,ver,np.round(m,4))
            page.append(f'<tr><td>{ver}</td>'+''.join(f'<td>{x:.4f}</td>' if i in [0,4] else f'<td>{x:.2f}</td>' if i<6 else f'<td>{int(x)}</td>' for i,x in enumerate(m))+'</tr>')
        page.append('</table>')
        page.append('<details><summary>各步裙褶接縫最大間距（mm）</summary><p>相鄰裙褶邊緣對應頂點的實際距離。裁片本身也有間距，這項數值不直接代表可見破口。</p><table><tr><th>版本</th><th>步數</th><th>紅裙外層</th><th>紅裙內襯</th><th>外裙外層</th><th>外裙內襯</th></tr>')
        for f,data in zip(folders,records):
            red,over=[join(data,part) for part in ('Red skirt','Over skirt')]
            for j,r,o in zip(['原裁片',*data['summary']],[red[0],*red[1]],[over[0],*over[1]],strict=True):
                spans=[p[:,i].max() for p in (r,o) for i in (0,1)]
                page.append(f'<tr><td>{f.name[-3:]}</td><td>{j}</td>'+''.join(f'<td>{v:.2f}</td>' for v in spans)+'</tr>')
        page.append('</table></details>')
        for j in records[0]['summary']:
            page.append(f'<details {"open" if j==records[0]["summary"][1] else ""}><summary>第 {j} 步 · 穿戴與裙裝單獨檢視</summary><div><b>{control.name[-3:]}</b><b>{base.name[-3:]}</b><b>{room.name[-3:]}</b>')
            for k in range(4):
                for f in folders:
                    image=f/'lower289'/clip/f'{j}_{k}.jpg'
                    assert image.stat().st_size>1000
                    page.append(f'<img loading="lazy" alt="{label} {j} {k}" src="../../{image.relative_to(room.parent).as_posix()}">')
            page.append('</div></details>')
    (room/'lower289/summary.json').write_text(json.dumps(summary,allow_nan=False))
    (room/'lower289/index.html').write_text(''.join(page)+'</html>',encoding='utf8')

if __name__=='__main__':report()
