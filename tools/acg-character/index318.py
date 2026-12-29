"""Create a compact review index from the validated matching trials."""
from pathlib import Path
import io,contextlib,sys,json,statistics,math
from PIL import Image
import stats318
from check318 import ref,room
def index(suffix):
    target=room.parent/('focus318_'+suffix)
    stats318.out=target
    log=io.StringIO()
    with contextlib.redirect_stdout(log):stats318.summarize()
    (target/'stats.txt').write_text(log.getvalue(),encoding='utf8')
    data=json.loads((target/'details.json').read_bytes())
    steps={'chr_pet_s':('111',[40]),'chr_getup':('87',[13,19]),'chr_defeated':('76',[12,23]),'chr_dodge_miss':('79',[4,12])}
    pairs=[p for g in data.values() for p in g]
    metric=lambda g,j:[sum(ref.metrics(p[h])[j] for p in g) for h in (0,1)]
    assert [metric(pairs,k)[0] for k in range(3)]==[3935,1421,5119]
    def show(u,v):
        tag='b' if v>u else 'em'
        return f'<td><{tag}>{u} → {v}</{tag}></td>' if u!=v else f'<td>{u}</td>'
    page=['''<h2>四個動作 · 21 個姿勢 · 945 組裁片</h2><table>
    <tr><th>動作</th><th>翻面</th><th>內外面反向</th><th>穿腿</th><th>消失</th><th>新增</th><th>紅裙穿腿</th></tr>''']
    for k,g in [*data.items(),('合計',pairs)]:
        page.append('<tr><th>'+k+'</th>'+''.join(show(*metric(g,j)) for j in range(3)))
        for h in (0,1):
            page.append('<td>'+str(sum((ref.contacts(p[h])-ref.contacts(p[1-h])).total() for p in g))+'</td>')
        page.append(show(*[sum(len(hits) for p in g for key,hits in p[h]['thighs'] if p[h]['extra'][key]['part']=='Red skirt') for h in (0,1)])+'</tr>')
    page.append('''</table><p>每筆穿腿以腿別和裁片三角形識別，無法換算為穿透深度。各步 fit 時間包含整體貼合及候選診斷，受到並行負載影響。</p>
    <a href="stats.txt">尺寸、位移及退步統計</a>　<a href="summary.csv">逐步分層比較</a>
    <p>橘色表示數值增加，綠色表示減少。下表的時間使用原始 317 存檔。統計文字檔的時間使用補拍 317。</p>''')
    import csv
    with (target/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['action','step','trial','part','hits','reverse','opposed','peak row compression mm','extension mm','max abs warp mm','max abs gauge mm','mean hem chord mm','peak abs top gap change mm','peak abs hem gap change mm'])
        for name,(file,centers) in steps.items():
            g=data[name]
            image=Image.open(target/(file+'.png'))
            sheet=Image.new('RGB',(len(centers)*576,1152))
            for col,pair in enumerate(g):
                step=pair[0]['step']
                if step in centers:
                    for j in range(4):
                        sheet.paste(image.crop((288*col,576*j,288*(col+1),576*(j+1))),(576*centers.index(step)+288*(j%2),576*(j//2)))
                for h,r in enumerate(pair):
                    for role in ('Red skirt','Over skirt','Apron','accessory'):
                        def group(k):return 'accessory' if k.startswith(('Prayer_slip','Pennant')) else r['extra'][k]['part']
                        keys=[k for k in r['pieces'] if group(k)==role]
                        if not keys:continue
                        vals=[r['pieces'][k] for k in keys]
                        peak=lambda field:max(abs(r['extra'][k].get(field,0)) for k in keys)
                        writer.writerow([name,step,317+h,role,sum(len(v) for k,v in r['thighs'] if k in keys),sum(v[4] for v in vals),sum(v[5] for v in vals),peak('compression'),peak('extension'),max(max(v[:2]) for v in vals),max(v[6] for v in vals),statistics.mean(r['extra'][k]['opening'] for k in keys),peak('join'),peak('slide')])
            sheet.save(target/(file+'centers.png'))
            image.thumbnail((768,1024))
            image.save(target/(file+'preview.jpg'),quality=92)
    raw=(target/'review.html').read_text(encoding='utf8')
    raw=raw[:raw.index('</h1>')+5]+''.join(page)+raw[raw.index('<p>局部回歸'):]
    (target/'index.html').write_text(raw,encoding='utf8')
if __name__=='__main__':index(sys.argv[1])
