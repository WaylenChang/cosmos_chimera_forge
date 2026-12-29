"""Check both consecutive changes and the net effect on the 208 control."""
from audit209 import audit,base as control,room as interior
from cloth210 import room
from review192 import differences
from summary193 import comparison
import json


def verify():
    reports={}
    for old in [control,interior]:
        stats=audit(old,room)
        print(old.name,stats['outerMM'],stats['gaugeDeltaMM'],stats['turnDegrees'])
        for key in ['thin','opposed','reversed']:
            print(key,{k:v for k,v in stats[key].items() if k!='byRow'})
        if stats['outerMM']>1e-5 or stats['gaugeDeltaMM']>.001:
            raise ValueError('Outer geometry or gauge drift')
        if old==control and stats['turnDegrees']>20.06:
            raise ValueError('Rotation exceeded the material limit')
        reports[old.name]=stats
    (room/'wallAudit.json').write_text(json.dumps(reports,indent=2))


def complete():
    verify()
    rows=[r for key in ('challenge','faces') for r in differences(room,control,key)]
    if len(rows)!=648 or any(r['delta'][k] for r in rows for k in ('width','grain','areaPct','hits')):
        raise ValueError('Outer material or contact changed')
    regressions=[r for r in rows if any(r['delta'][k]>0 for k in ('thin','opposed','reversed'))]
    data=dict(vs208=comparison(room,control),regressions=regressions)
    (room/'net.json').write_text(json.dumps(data,indent=2))


def annotate():
    report=room/'review.html'
    html=report.read_text(encoding='utf8')
    audit_data=json.loads((room/'wallAudit.json').read_text())
    net=json.loads((room/'net.json').read_text())
    start,end='<!--wall210-->','<!--/wall210-->'
    if start in html:
        html=html.split(start)[0]+html.split(end)[1]
    block=start+'<h2>內襯與接縫</h2><p>比較同一位置的 13 個近拍。新出現的缺陷與改善的缺陷分開計數。每個三角形可以同時有多項缺陷。</p>'
    block+='<article><table><tr><th>對照版</th><th>缺陷</th><th>原有</th><th>210 版</th><th>新增</th><th>恢復</th><th>新增位置與片號（從 0 起）</th></tr>'
    for name,data in audit_data.items():
        for key,label in [('thin','厚度不足'),('reversed','投影反向'),('opposed','內外朝向相反')]:
            r=data[key]
            poses='、'.join(f'{pose} [{i}] × {count}' for pose,panels in r['addedByPose'].items()
                          for i,count in enumerate(panels) if count)
            block+=f'<tr><td>{name[-3:]}</td><td>{label}</td><td>{r["before"]}</td><td>{r["after"]}</td><td>{r["added"]}</td><td>{r["recovered"]}</td><td>{poses or "—"}</td></tr>'
    block+='</table></article>'
    block+=f'<p>六個動作共 648 筆袖片，相較 208 版有 {len(net["regressions"])} 筆的上述任一缺陷數增加。<a href="net.json">完整動作增減</a> · <a href="wallAudit.json">近拍逐列量測</a></p>'+end
    block=block.replace(end,'<p>和 208 版比較，62 筆袖片的最大單步位移增加，跑步第 11 步第 0 片最多增加 2.22 毫米。橫向布長誤差最高仍為 72.40 毫米，袖根仍有硬折。</p>'+end)
    marker='<h2>袖布橫向拉伸</h2>'
    if html.count(marker)!=1:
        raise ValueError(marker)
    report.write_text(html.replace(marker,block+marker),encoding='utf8')


if __name__=='__main__':
    complete()
    annotate()
