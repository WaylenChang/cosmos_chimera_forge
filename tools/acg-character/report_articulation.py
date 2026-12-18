"""Render review evidence from audit_articulation and the mounted detail probes."""
from html import escape
import json
from build_static_fitting import art, PROFILES

folder = art/'fitting'
page = ['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>40b 頸部與手指檢查</title><style>
body{max-width:1050px;margin:3em auto;padding:0 4%;background:#101d26;color:#f2f5f7;font:16px/1.65 system-ui}
h2,summary,a{color:#81ded1}h2{margin-top:2.5em}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
figure{margin:0}img{width:100%;border-radius:8px}table{width:100%;border-collapse:collapse}td,th{padding:.4em;text-align:left;border-bottom:1px solid #415260}
details{margin:1em 0}summary{cursor:pointer}figcaption{font-size:.9em}</style>
<h1>40b 頸部與手指檢查</h1>
<p>每人 158 個遊戲動作，每秒 12 次取樣並包含片尾。以手掌為基準，量測各指末節附近頂點的三軸移動範圍。超過 0.1 mm 的動作計入下表。手持道具的接觸修正另見<a href="wardrobe-motion.html">穿衣測試</a>。</p>''']
for role,title in zip(PROFILES,['洛恩','葉','雨森']):
    d=json.loads((folder/(role+'-articulation.json')).read_bytes())
    page.append(f'<h2>{title}</h2>')
    if role=='roen':
        fit=json.loads((folder/'roen-neck-fit.json').read_bytes())
        assert fit['current']['sha256']==d['hash']
        assert fit['current']['actions']==len(d['clips'])
        page.append('<section>')
        for layer,label in [('body','裸裝'),('dressed','穿衣')]:
            for prefix,version in [('../pre-roen-neck/fitting/','前版'),('','本版')]:
                url=prefix+'roen-idle-head-'+layer+'.jpg'
                assert (folder/url).is_file()
                page.append(f'<figure><a href="{url}"><img src="{url}" alt="{label} {version}"></a><figcaption>{label} · {version}</figcaption></figure>')
        page.append('</section>')
        page.append('<table><tr><th>洛恩的幾何量測</th><th>前版</th><th>本版</th></tr>')
        for station in ('85','105','125'):
            before,after=[fit[v]['shoulderMm'][station] for v in ('prior','current')]
            page.append(f'<tr><td>下巴到肩部皮膚垂直距離（距中線 {station} mm）</td><td>{before:.1f} mm</td><td>{after:.1f} mm</td></tr>')
        for title,key in [('靜止下巴至肩線高度','restChinAboveArmMm'),('動作中下巴至上胸參考點最大距離','chinToChestAnchorMm'),('穿衣頸部網格兩端距離','dressedEndDistanceMm')]:
            page.append(f'<tr><td>{title}</td>')
            for version in ['priorNeck','neck']:
                v=d[version][key]
                measure=f'{v:.1f}' if isinstance(v,float) else (f"{v['min']:.1f} – " if key.startswith('dressed') else '')+f"{v['max']:.1f}"
                page.append(f'<td>{measure} mm</td>')
            page.append('</tr>')
        page.append('</table><p>穿衣頸部下端延伸至衣領內，上端埋入頭部。端點距離包含遮蔽部分。下巴位置也受轉頭角度影響。</p>')
        page.append('<details><summary>158 個動作的肩頸區局部拉伸比較</summary><p>每秒 30 次取樣，顯示左右側取樣網格邊長相對靜止值的最大倍率。範圍含上背與斜方肌。兩版網格不同，無法逐邊配對。</p>')
        before,after=[json.loads((directory/'roen-scan.json').read_bytes())['clips'] for directory in [art/'pre-roen-neck/fitting',folder]]
        assert [c['name'] for c in before]==[c['name'] for c in after]==d['clips']
        def peak(c):
            return max((c['regions'][k]['max'],c['regions'][k]['at']) for k in ('neckL','neckR'))
        page.append('<table><tr><th>動作</th><th>前版</th><th>本版</th><th>本版時間</th></tr>')
        for old,new in sorted(zip(before,after),key=lambda pair:peak(pair[1]),reverse=True):
            ratio,at=peak(new)
            page.append(f"<tr><td>{escape(new['name'])}</td><td>{peak(old)[0]:.3f}×</td><td>{ratio:.3f}×</td><td>{at:.3f} s</td></tr>")
        page.append('</table></details>')
        page.append('<h3>臉部與衣領周圍</h3><p>以中性表情的頭部橫截面估算衣物頂點落入頭部的程度。原款與旅行款在此區域共用相同形狀。這項檢查可能漏掉三角面之間、頭髮或取樣時間以外的穿插。</p>')
        page.append('<table><tr><th>零件</th><th>前版超過 1 mm 的畫面數</th><th>本版超過 1 mm 的畫面數</th></tr>')
        for key,name in [('Collar','衣領'),('Jersey','上衣'),('Headband','耳機頭帶'),('Monitor','耳罩'),('Hood','帽兜'),('Hood binding','帽兜包邊')]:
            before,after=[fit[v]['gear'][key]['framesOver1mm'] for v in ('prior','current')]
            page.append(f'<tr><td>{name}</td><td>{before}</td><td>{after}</td></tr>')
        page.append('</table><section>')
        for clip,caption in [('run','跑步 0.667 s'),('roll_dodge','翻滾 0.333 s'),('block-early','格擋 0.333 s'),('pet_s','撫摸 1.5 s')]:
            url='roen-'+clip+'-head-dressed.jpg'
            assert (folder/url).is_file()
            page.append(f'<figure><a href="{url}"><img src="{url}" alt="{caption}"></a><figcaption>{caption}</figcaption></figure>')
        page.append('</section><a href="roen-neck-fit.json">頭部與配件取樣結果</a>')
    page.append('<section>')
    for label,shot in [('待機','idle-head-dressed'),('跳躍','jump-head-dressed'),('格擋','block-head-dressed'),('待機・身體層','idle-head-body'),('待機手部','idle-hands-dressed'),('指令手部','command_point-hands-dressed'),('待機手部・身體層','idle-hands-body'),('指令手部・身體層','command_point-hands-body')]:
        name=role+'-'+shot+'.jpg'
        assert (folder/name).is_file()
        page.append(f'<figure><a href="{name}"><img src="{name}" alt="{label}"></a><figcaption>{label}</figcaption></figure>')
    page.append('</section><table><tr><th>手指</th><th>左手身體層</th><th>左手穿衣</th><th>右手身體層</th><th>右手穿衣</th></tr>')
    for digit,label in zip(['Thumb','Index','Middle','Ring','Little'],'拇食中無小'):
        page.append('<tr><td>'+('無名指' if label=='無' else label+'指')+'</td>')
        for side in ['Left','Right']:
            for layer in ['body','dressed']:
                page.append(f"<td>{d['tips'][layer][side+digit]['movingClips']} / 158</td>")
        page.append('</tr>')
    page.append('</table><details><summary>276 個關節與掛點</summary><table><tr><th>名稱</th><th>作用</th><th>有動畫軌</th><th>直接加權頂點數</th></tr>')
    for name,item in d['joints'].items():
        use={'skin':'直接蒙皮','socket':'掛點','ancestor':'父骨','no skin path':'未連至蒙皮'}[item['use']]
        page.append(f"<tr><td>{escape(name)}</td><td>{use}</td><td>{'有' if item['animated'] else '無'}</td><td>{item['direct']}</td></tr>")
    page.append(f'</table></details><a href="{role}-articulation.json">逐動作資料</a>')
(folder/'articulation.html').write_text('\n'.join(page),encoding='utf8')
