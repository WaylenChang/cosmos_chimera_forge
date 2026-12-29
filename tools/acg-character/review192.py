"""Browser comparison of the original and elevated-contact clips."""
import mountedStudies as mounted_studies
from cloth192 import room
import sys
if __name__=="__main__" and sys.argv[1:]==["193"]:
    from cloth193 import room
from cloth188 import room as base
if __name__=="__main__" and sys.argv[1:] in (["194"],["195"],["196"]):
    from cloth193 import room as base
    if sys.argv[1]=="194":
        from cloth194 import room
    elif sys.argv[1]=="195":
        from cloth195 import room
    else:
        from cloth196 import room
if __name__=="__main__" and sys.argv[1:]==["197"]:
    from cloth196 import room as base
    from cloth197 import room
# Each study has one matched visual control independent of its code parent.
visual_controls={199:197,200:199,201:199,202:201,203:202,204:203,205:203,206:203,207:206,208:207,209:208,210:209,211:210,212:210,213:212,214:212,215:214,217:215,223:217,227:223,231:223,237:231,238:231,240:231,242:238,**{int(v):int(c) for v,c in mounted_studies.controls.items()}}
if __name__=="__main__" and len(sys.argv)==2 and sys.argv[1].isdigit():
    version=int(sys.argv[1])
    if version in visual_controls:
        from importlib import import_module
        base=import_module(f"cloth{visual_controls[version]}").room
        room=import_module(f"cloth{version}").room
version=int(room.name[-3:])
control_shots='seamControl' if base.name.endswith('188') else 'bowShots'

from relative185 import relative
from compare185 import compare as movement
from review167 import load
import base64,json
from review186 import captured_hits, measure, series
import numpy as np


def differences(d,old,key):
    changes=[]
    for a,b in zip(series(old,key),series(d,key),strict=True):
        assert a['name']==b['name']
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            assert x['t']==y['t'] and x['bottoms'].keys()==y['bottoms'].keys()
            for part,(length,gap,n) in y['bottoms'].items():
                if n!=x['bottoms'][part][2] or length>.01 or gap>.001:raise ValueError((part,i,length,gap))
            for j in range(4):
                def metrics(row):
                    wall=row['walls'][j]
                    values={k:abs(wall[k]) for k in ['areaPct','thin','reversed','opposed']}
                    return dict(**values,width=max(map(abs,row['strain'][j][:2])),grain=row['panels'][j][1],
                                gap=row['panels'][j][4],peak=wall['travel']['peak'],rms=wall['travel']['rms'],
                                hits=len(row['hits'][j]))
                before,after=metrics(x),metrics(y)
                delta={k:after[k]-before[k] for k in after}
                if not np.all(np.isfinite(list(delta.values()))):raise ValueError('Non-finite measurement')
                changes.append(dict(motion=a['name'],step=i,panel=j,before=before,after=after,delta=delta,
                                    worse={k:v for k,v in delta.items() if v>1e-6}))
    return changes


def regressions(key):
    rows=differences(room,base,key)
    assert len(rows)==4*(84 if key=='challenge' else 78)
    (room/key/'panels.json').write_text(json.dumps(rows,indent=2))
    changed=[r for r in rows if r['worse']]
    (room/key/'worse.json').write_text(json.dumps(changed,indent=2))
    print(key,{k:sum(k in r['worse'] for r in changed) for k in rows[0]['delta']})


def gallery():
    tracks={base.name:relative(base,control_shots),room.name:relative(room,'bowShots')}
    assert tracks[base.name].keys()==tracks[room.name].keys() and len(tracks[base.name])==28
    (room/'bowShots/movement.json').write_text(json.dumps(tracks,indent=2))
    seams={}
    pairs=[]
    for d in [base,room]:
        folder=d/(control_shots if d==base else 'bowShots')
        for k in ['served.json','mount.json']:
            assert load(folder,k)==load(d/'challenge',k)
        samples=load(folder,'result.json')['results']
        if d.name.endswith('196') and not room.name.endswith('197'):
            assert len(samples)==13
            samples=[r for r in samples if r['motion'] not in ('chr_atk_bow_cone_21','chr_atk_bow_cone_25')]
        assert len(samples)==(13 if (version==197 or version in visual_controls) else 11)
        roll=d/'hemRoll'
        for k in ['served.json','mount.json']:
            assert load(roll,k)==load(folder,k)
        original={r['motion']:r for r in samples}
        for shot in load(roll,'result.json')['results']:
            match=original[shot['motion']]
            assert shot['body']==match['body'] and shot['panels']==match['panels']
            match['pictures']=shot['pictures']
        pairs.append(samples)
        seams[d.name]={}
        hits=captured_hits(folder)
        for r in samples:
            grid=np.array([panel['points'][:2337] for panel in r['panels']]).reshape(4,41,57,3)
            dist=lambda a:np.linalg.norm(a,axis=-1)*1000
            gap=dist(grid[::2][:,[0,40]]-grid[1::2][:,[0,40]])
            edge=dist(np.diff(grid[:,40],axis=1))
            source=np.array([q[:2337*3] for q in r['source']]).reshape(4,41,57,3)
            rest=dist(np.diff(source[:,40],axis=1))
            seams[d.name][r['motion']]=dict(gap=float(gap.max()),edge=float(edge.max()),error=float(abs(edge-rest).max()),hits=hits[r['motion']])
        print(d.name,'peak seam gap and edge',max(z['gap'] for z in seams[d.name].values()),max(z['edge'] for z in seams[d.name].values()))
    (room/'bowShots/seams.json').write_text(json.dumps(seams,indent=2))
    out=f'<h2>接縫近拍 · 拉弓、後滾、游泳</h2><p>每組上排為 {base.name[-3:]} 版，下排為 {room.name[-3:]} 版。<a href="bowShots/movement.json">扣除上臂移動的位移比較</a></p>'
    changes={}
    for a,b in zip(*pairs,strict=True):
        assert a['motion']==b['motion'] and a['body']==b['body']
        shift=np.array([np.linalg.norm(np.array(x['points'])-y['points'],axis=1) for x,y in zip(a['panels'],b['panels'],strict=True)])*1000
        changes[a['motion']]=shift.max(axis=1).tolist()
        out+=f"<h3>{a['motion']} · 最大位置差 {shift.max():.3f} mm</h3>"
        for d,row in [(base,a),(room,b)]:
            m=seams[d.name][row['motion']]
            out+=f'<b>{d.name[-3:]} · 最長下緣網格邊 {m["edge"]:.2f} mm · 接縫分離 {m["gap"]:.5f} mm · 穿臂 {sum(m["hits"])}</b><section>'
            assert len(row['pictures'])==3
            for i,pic in enumerate(row['pictures']):
                assert pic.startswith('data:image/jpeg;base64,') and len(pic)>4000
                name=f"{d.name[-3:]}_{row['motion']}_{i}.jpg"
                (room/'bowShots'/name).write_bytes(base64.b64decode(pic.split(',')[1]))
                if version in visual_controls:
                    pic='bowShots/'+name
                out+=f'<img src="{pic}" alt="{name}">'
            out+='</section>'
    print(changes)
    (room/'bowShots/shifts.json').write_text(json.dumps(changes,indent=2))
    return out


def main():
    html="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森 192 · 連續布料檢查</title><style>body{background:#141e28;color:#edf3f8;font:16px/1.65 system-ui;max-width:1160px;margin:2rem auto;padding:0 2%}td,th{padding:6px 10px;text-align:right;border-bottom:1px solid #435263}section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}table{border-collapse:collapse;white-space:nowrap}</style>
<h1>雨森 192 · 連續布料檢查</h1><p>155 版模型與預設裝備。離線以每秒 30 個時間點取樣，逐步檢查兩側手臂與袖布內外層。這批檢查未涵蓋全部動作、轉場、其他衣物接觸與即時效能。</p>"""
    html=html.replace('雨森 192','雨森 '+room.name[-3:])
    if room.name.endswith('193'):
        summary=load(room,'summary.json')
        old,new=summary[base.name],summary[room.name]
        width=summary['vs188']['width']
        html+=f"""<h2>共用接縫測試</h2><p>六個動作各取四片袖布，逐片橫向誤差有 {width['decreases']} 筆下降、{width['increases']} 筆增加。最大誤差從 {old['width']:.2f} 降到 {new['width']:.2f} 毫米。游泳第 26 步第 0 片反而增加 {width['worst'][3]:.2f} 毫米。</p>
<p>累計投影薄點從 {old['thin']:,} 降為 {new['thin']:,}。局部硬折仍可見，最大面積偏差從 {old['area']:.2f}% 升到 {new['area']:.2f}%。每步服裝處理時間依動作中位數為 {new['time'][0]:.0f} 至 {new['time'][1]:.0f} 毫秒，未達即時播放要求。</p>
<p>以下採用瀏覽器實測值。11 個姿勢在 Node 重算的最大差異約 0.3754 毫米，超過 0.00001 毫米門檻。<a href="summary.json">量測摘要</a></p>"""
    if base.name.endswith('193'):
        from summary193 import summarize,comparison
        old,new=summarize(base),summarize(room)
        metrics=comparison(room,base)
        (room/'summary.json').write_text(json.dumps({base.name:old,room.name:new,'vs193':metrics},indent=2))
        event=metrics['width']['worst']
        if room.name.endswith('196'):
            html+='<p>196 版以實際手臂表面檢查袖布內外層，接觸時沿同一條布線移動兩面。相較 193 版的差異也包括後緣解算和舊袖布網格移除。</p>'
        html+=f"""<h2>共用布料解算器</h2><p>移除袖布在共用解算前的第二套網格、皺褶與袖口擺動。{'肩部接縫以下的後緣也交給布料粒子解算。' if room.name.endswith(('195','196')) else '後緣仍固定在骨架。'}</p>
<p>手臂與袖布相交紀錄從 {old['armHits']} 變為 {new['armHits']}。橫向誤差峰值由 {old['width']:.2f} 變為 {new['width']:.2f} 毫米。逐片橫向誤差有 {metrics['width']['decreases']} 筆下降、{metrics['width']['increases']} 筆增加。增幅最大的是 {event[0]} 第 {event[1]} 步第 {event[2]} 片，增加 {event[3]:.2f} 毫米。</p>
<p>各動作每步處理時間中位數為 {new['time'][0]:.0f} 至 {new['time'][1]:.0f} 毫秒，未達即時播放要求。<a href="summary.json">量測摘要</a></p>"""
    if room.name.endswith('197'):
        from summary193 import summarize,comparison
        from cloth195 import room as source
        old,new=summarize(base),summarize(room)
        metrics=comparison(room,base)
        (room/'summary.json').write_text(json.dumps({base.name:old,room.name:new,'vs196':metrics},indent=2))
        controls={}
        for folder in ['bowShots','bowControl']:
            for key in ['served.json','mount.json']:
                assert load(source/folder,key)==load(source/'challenge',key)
            for row in load(source/folder,'result.json')['results']:
                controls[row['motion']]=row
        html+='<h2>手臂接觸修正</h2><p>以原始網格順序選擇相交面。袖布離開手臂後，縮小修正幅度並重查受影響的三角形。兩版以同一份 195 版未修正的布面為基準，表中列出最大位移。</p><table><tr><th>姿勢</th><th>196 mm</th><th>197 mm</th></tr>'
        changes={}
        for d in (base,room):
            for r in load(d/'bowShots','result.json')['results']:
                k=r['motion']
                a=controls[k]
                assert a['body']==r['body']
                pts=lambda x:np.array([p['points'] for p in x['panels']])
                shift=(pts(a)-pts(r)).reshape(4,2,41,57,3)*1000
                assert np.linalg.norm(shift-shift[:,0:1,0:1],axis=-1).max()<.001
                changes.setdefault(k,[]).append(float(np.linalg.norm(shift,axis=-1).max()))
        assert len(changes)==13
        for k,(x,y) in changes.items():
            if x or y:html+=f'<tr><td>{k}</td><td>{x:.3f}</td><td>{y:.3f}</td></tr>'
        (room/'offsets.json').write_text(json.dumps(changes,indent=2))
        html+=f'</table><p>橫向誤差峰值從 {old["width"]:.2f} 變為 {new["width"]:.2f} 毫米。仍可見局部硬折。各動作每步處理時間中位數為 {new["time"][0]:.0f} 至 {new["time"][1]:.0f} 毫秒，未達即時播放要求。<a href="summary.json">量測摘要</a></p>'
    if version in visual_controls:
        from summary193 import summarize,comparison
        old,new=summarize(base),summarize(room)
        metrics=comparison(room,base)
        (room/'summary.json').write_text(json.dumps({base.name:old,room.name:new,'vs'+base.name[-3:]:metrics},indent=2))
        html+=f"""<h2>袖布橫向拉伸</h2><p>同一姿勢內，沿布面累積已接受的位移，反覆校正長度。{base.name[-3:]} 版與 {room.name[-3:]} 版的橫向最大偏差分別為 {old['width']:.2f} 和 {new['width']:.2f} 毫米，最大面積偏差分別為 {old['area']:.2f}% 和 {new['area']:.2f}%。</p>
<p>{room.name[-3:]} 版使用單執行緒檢查，各動作每步處理時間中位數為 {new['time'][0]:.0f} 至 {new['time'][1]:.0f} 毫秒。<a href="summary.json">逐片增減統計</a></p>"""
        if version>=200:
            html+='<p>200 版讓袖布沿彎曲手臂的內側滑動。接觸範圍仍以原始布料位置判斷。</p>'
            if room.name.endswith('201'):
                html+='<p>201 版會先測試固定接觸。布面受拉或碰到手臂時，再根據接觸、布長及拉伸比較滑動後的解。此處以 199 版作對照。</p>'
            if room.name.endswith('202'):
                html+='<p>202 版與 201 版使用相同的接觸判斷。當穿臂數相同時，兩片布的最大橫向偏差都不能增加，總拉伸能量也必須降低，才會採用滑動解。</p>'
            if room.name.endswith('203'):
                html+='<p>203 版分別限制兩片袖布的最大伸長量和最大絕對偏差，避免縮短掩蓋另一排新增的拉伸。<a href="signed.json">逐片拉伸和縮短量測</a></p>'
            if room.name.endswith('204'):
                html+='<p>204 版依袖口與原裁片的長度差，在整圈縮短時讓兩面共同舒展。<a href="signed.json">逐片拉伸和縮短量測</a></p>'
            if room.name.endswith('205'):
                html+='<p>以 203 版為對照。205 版依布邊每段縮短的程度與方向，將回復位移分配至整段袖口。兩面共享接縫，並分別檢查縱向長度。<a href="signed.json">逐片伸長與縮短</a></p>'
            if version==206:
                html+='<p>與 203 版比較。袖口縮短超過裁片長度的 1% 時，重新解算兩面。檢查貼合手臂後的拉伸能量、橫向伸長、縱向長度和穿臂，再決定是否採用。<a href="signed.json">逐片量測</a></p>'
            if version==215:
                html+='<p>215 版比較每片布的橫向偏差與拉伸負擔。兩種接觸方式都穿臂時，以前一步合格布面重新嘗試。<a href="signed.json">逐片量測</a> · <a href="risk215/review.html">三個動作回歸檢查</a></p>'
            if version==214:
                html+='<p>214 版延續 213 的重力設定，增加彎曲阻尼與空氣阻力。此處比較 212 版。<a href="signed.json">逐片量測</a></p>'
            if version==213:
                html+='<p>213 版移除重力積分以外的袖布下壓及袖口方向壓平。比較 212 版的擺動、接觸和布料變形。<a href="signed.json">逐片量測</a></p>'
            if version==212:
                html+='<p>212 版與 210 版比較。布面繞縱向支點彎曲，接近厚度下限的三角形不能再壓薄。<a href="signed.json">逐片量測</a></p>'
            if version==211:
                html+='<p>211 版讓局部硬折繞縱向相鄰支點轉動，保留縱向布長並限制每一列的橫向偏差和整片面積偏差。<a href="signed.json">逐片量測</a></p>'
            if version==210:
                html+='<p>210 版讓袖布接縫兩側共用內襯方向，限制內襯相對初始方向的偏轉。<a href="signed.json">逐片量測</a></p>'
            if version==209:
                html+='<p>209 版在袖布完成接觸解算後，沿著固定厚度的球面調整內襯方向，再驗證手臂接觸。<a href="signed.json">逐片量測</a></p>'
            if version==208:
                html+='<p>208 版在袖布上緣受壓時，讓兩片布繞共同支點轉動，檢查局部厚度、穿臂及兩片布的伸長。<a href="signed.json">逐片量測</a></p>'
            if version==207:
                html+='<p>207 版將成對布線的長度、接觸和殘差修正移至 WebAssembly。比較相同服裝與動作下的 206 版。<a href="parity207.json">連續量測比對</a></p>'
            replay=load(room,'browserReplay'+room.name[-3:]+'.json')
            assert replay['served']==load(room/'bowShots','served.json')
            assert replay['vertices']==13*4*2337 and replay['peakMM']<1e-5
            html+=f"""<p>使用相同瀏覽器重算 13 個姿勢的 {replay['vertices']:,} 個袖布表面頂點，最大位置差 {replay['peakMM']:.6f} 毫米。這項比較從布面輸入開始，未檢驗完整動畫歷程或其他執行環境。<a href="browserReplay{room.name[-3:]}.json">逐姿勢紀錄</a></p>"""
    summary=[]
    for key,title in [('challenge','拉弓、游泳、後滾 · 84 個姿勢'),('faces','甩索、跑步、拾取 · 78 個姿勢')]:
        movement(base/key,room/key)
        regressions(key)
        html+=f'<h2>{title}</h2><article><table><tr><th>動作</th><th>版號</th><th>穿臂姿勢</th><th>縱向 mm</th><th>橫向 mm</th><th>面積偏差 %</th><th>薄點</th><th>投影反向</th><th>內外朝向相反</th></tr>'
        for group in zip(*(measure(d,key) for d in [base,room]),strict=True):
            for r in group:
                summary.append(r)
                print(r['version'],r['clip'],r['hitFrames'],r['warp'],r['width'],r['thin'])
                html+=f"""<tr><td>{r['clip']}</td><td>{r['version']}</td><td>{r['hitFrames']}</td><td>{r['warp']:.3f}</td><td>{r['width']:.2f}</td><td>{r['area']:.2f}</td><td>{r['thin']}</td><td>{r['reversed']}</td><td>{r['opposed']}</td></tr>"""
        html+=f'</table></article><p>列出各動作最大絕對誤差。薄點為投影厚度低於配對距離一半的三角形，包含反向。<a href="{key}/worse.json">逐片退步紀錄</a></p>'
    (room/'comparison.json').write_text(json.dumps(summary,indent=2))

    html+=f'<h2>驗收限制</h2><p>比較同一時刻兩片布的共用接縫，逐點距離不能代表垂直於布面的厚度。檢查涵蓋 {13 if (version==197 or version in visual_controls) else 11} 個姿勢的接縫位置。<a href="bowShots/seams.json">查看接縫與手臂接觸紀錄</a></p>'
    html+=gallery()
    html+=f'<h2>逐片比較</h2><p>下表計算各時刻每片布相較 {base.name[-3:]} 版變差的次數。同一片在不同時間分別計算。新增穿臂欄以步數和片號表示。<a href="challenge/panels.json">前三個動作明細</a> · <a href="faces/panels.json">後三個動作明細</a></p><table><tr><th>動作</th><th>橫向</th><th>面積</th><th>薄點</th><th>投影反向</th><th>內外朝向相反</th><th>新增穿臂</th></tr>'
    for key in ['challenge','faces']:
        worse=load(room/key,'worse.json')
        for name,pairs in load(room/key,'paired.json').items():
            counts=[sum(k in row['worse'] and row['motion']==name for row in worse) for k in ['width','areaPct','thin','reversed','opposed']]
            hits=[str(r['step'])+'/'+str(r['panel']) for r in pairs if r['after']>r['before']]
            html+=f'<tr><td>{name}</td>'+''.join(f'<td>{i}</td>' for i in counts)+f'<td>{", ".join(hits) or "—"}</td></tr>'
    html+='</table>'
    (room/'review.html').write_text(html+'</html>',encoding='utf8')


if __name__=='__main__':main()
