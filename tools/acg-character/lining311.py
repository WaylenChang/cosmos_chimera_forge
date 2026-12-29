"""One bounded, independent sleeve lining trial against 307."""
from cloth307 import room,change
from survey307 import verify
from pathlib import Path
from html import escape
import json,time
from slip310 import compare as compare_outer

indices=[7,16,0,5,6,9,12,14]
job=room/'liningTrial'
page=job/'status.html'

def baseline():
    with (room/'survey307/clips.jsonl').open('rb') as f:
        rows=[json.loads(next(f))[0] for _ in range(max(indices)+1)]
    return [rows[i] for i in indices]

def candidate():
    verify()
    src=(room/'studio.js').read_text(encoding='utf8')
    marker=' function finish254(){'
    src=change(src,marker,Path(__file__).with_name('orient311.js').read_text()+'''
 const liningCut311=silk.map(q=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(q.source.attributes.position,i+N)));
 function lining311(){
  copy185(lining206,dirs172);
  let moved=false;
  for(let f=0;f<2;f++){
   if(orient311(draw154[f],dirs172[f],thickness172[f],inward171[f],liningCut311[f]))moved=true;
  }
  if(moved&&resolve196(true))copy185(dirs172,lining206);
 }
'''+marker)
    return change(src,'spread238(true);trace163("final")','spread238(true);lining311();trace163("final")')

def compare(a,b):
    result=compare_outer(a,b)
    keys=['thin','reversed','opposed']
    result['totals']=[[sum(q[k] for r in c['rows'] for q in r['walls']) for c in (a,b)] for k in keys]
    result['gauge']=max(p[4] for r in b['rows'] for p in r['panels'])
    result['length']=max(p[1] for r in b['rows'] for p in r['panels'])
    result['improved']=[i for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True))
                         if any(v[k]<u[k] for u,v in zip(x['walls'],y['walls'],strict=True) for k in keys)]
    return result

def update(results,state,terminal=False):
    head='' if terminal else '<meta http-equiv="refresh" content="10">'
    out=[f'<!doctype html><meta charset="utf-8">{head}<title>雨森 · 袖布內襯</title><style>body{{background:#102334;color:white;font:16px system-ui;margin:4vw}}td,th{{padding:9px;border-bottom:1px solid #456}}</style><h1>袖布內襯比較　{len(results)} / {len(indices)}</h1><p>{escape(state)} · {time.strftime("%H:%M:%S")}　依序顯示 307 版與測試結果。每個影格逐片計算，尚未視覺驗收。</p><table><tr><th>動作</th><th>改善影格 / 全部</th><th>投影厚度偏低</th><th>翻向</th><th>對折</th><th>外層變動影格</th><th>退步指標筆數</th></tr>']
    for r in results:
        cells=''.join(f'<td>{x} → {y}</td>' for x,y in r['totals'])
        out.append(f"<tr><td>{escape(r['name'])}</td><td>{len(r['improved'])} / {r['poses']}</td>{cells}<td>{r['changed']}</td><td>{len(r['new'])}</td></tr>")
    tmp=page.with_suffix('.tmp')
    tmp.write_text(''.join(out)+'</table>',encoding='utf8');tmp.replace(page)
