"""Signed overlap and projection-stage measurements against archived 324F."""
from survey325 import root,out,audit,ports,pin,player
from report324 import describe
import json,html,math
def load(folder,k):
    served=json.loads((folder/'served.json').read_bytes())
    expected=pin if k=='F' else audit.digest(player(k).encode())
    audit.require(served['studio.js']==expected and served[audit.MODEL]==audit.GLB,folder)
    return {c['name']:(folder,c) for c in json.loads((folder/'result.json').read_bytes())}
def stages(control,c,k,ref):
    lines=[]
    for a,b,lost,new in audit.compare(control,c):
        keys=[key for key in b['pieces'] if b['extra'][key]['part']=='Over skirt']
        lap={key:b['extra'][key]['lap325'] for key in keys}
        audit.require(len(lap)==20 and all(len(rows)==19 for rows in lap.values()),'Missing overlap')
        pairs=[(row[j],key,i,j) for key,rows in lap.items() for i,row in enumerate(rows) for j in (1,2)]
        audit.require(all(math.isfinite(p[0]) for p in pairs),'Invalid overlap')
        value,piece,r,wall=min(pairs)
        refrow=next(row for row in ref['rows'] if row['step']==b['step'])
        added=[(key,i,j) for v,key,i,j in pairs if v<0<=refrow['extra'][key]['lap325'][i][j]]
        lines.append(f"{b['step']}　重疊投影為負 {sum(v<0 for v,*_ in pairs)}/760　新增 {len(added)}　最小 {value:.2f} mm　{piece} 第 {r} 排 第 {wall} 面")
        if k=='R':
            same=a['pieces']==b['pieces'] and not (lost or new) and all(a['extra'][key][field]==b['extra'][key][field] for key in keys for field in ['anchor','hem'])
            lines.append('與 324F 裁片指標、裙片端點和接觸一致' if same else '注意：對照重播與封存有差異，需核對')
        details=[]
        for key in keys:
            seq=b.get('stages',{}).get(key,[])
            record=' '.join(f'{label} {max(x for x,y in rows):.3f}' for label,rows in seq)
            details.append(f"{key} {record} final {b['extra'][key]['extension']:.3f}")
            if key=='Knife_pleat026':
                lines.append(details[-1])
                lines.append('026→027 下襬重疊（原裁片、外面、內面） '+str([round(x,3) for x in lap[key][-1]]))
        lines.append('<details><summary>各片最大橫向增量與新增負投影</summary>'+html.escape(chr(10).join(details)+str(added))+'</details>')
    return '<br>'.join(lines)
def report():
    groups={'F':load(root/'focus324_Fsquat','F')|load(root/'focus324_Fchecks','F')}
    page=['<meta charset=utf-8><style>body{background:#18212b;color:#eee;font:16px system-ui;margin:3%}section{display:flex;overflow:auto;gap:10px}article{flex:1;min-width:360px}img{width:100%}div{overflow-wrap:anywhere;white-space:pre-wrap}summary{color:#8de;cursor:pointer}</style><h1>雨森 325　重疊與展開</h1><p>F 封存 324F　R 同設定重播　H 最後定位　J 多階段調整。重新載入可見已完成的組別。尚未採用。</p><p>展開和下移追蹤 324F 腰襬距離最短五片。重疊沿相鄰兩片的平均寬度方向投影。負值可能出現在折返或分離處，需看穿戴畫面。單位 mm。pre 初始、strip 橫向約束後、fit 定位後、walls 內外面修正後、contact 接觸修正後、final 蒙皮後。</p>']
    for k in ports:
        groups[k]={}
        for tag in ['squat','checks']:
            f=root/('focus325_'+k+tag)
            if not (f/'timing.json').exists():continue
            groups[k].update(load(f,k))
            t=json.loads((f/'timing.json').read_bytes())
            page.append(f"<p>{k} {tag}　{t['seconds']:.1f} s　推進 {sum(a[3] for a in t['plan'])} 步　取樣 {sum(len(a[2]) for a in t['plan'])} 步</p>")
    for name,(_,control) in groups['F'].items():
        page.append('<h2>'+name+'</h2><section>')
        for k,clips in groups.items():
            if name not in clips:continue
            f,c=clips[name]
            number=c['id'].split(':')[1]
            detail=stages(control,c,k,groups['R'][name][1]) if k!='F' else ''
            page.append(f'<article><h3>{k}</h3><img src="../{f.name}/{number}.jpg"><div>'+describe(control,c)+'<hr>'+detail+'</div></article>')
        page.append('</section>')
    tmp=out/'report.tmp'
    tmp.write_text(''.join(page),encoding='utf8')
    tmp.replace(out/'index.html')
if __name__=='__main__':report()
