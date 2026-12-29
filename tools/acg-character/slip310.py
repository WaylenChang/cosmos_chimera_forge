"""Evaluate partial sliding under transverse tension on fixed motion histories."""
from cloth307 import room,change
from survey307 import verify
import json,time
from html import escape

indices=[9,14,10,11,0,3,7,13]
job=room/'partialSlip'
page=job/'status.html'

def baseline():
    with (room/'survey307/clips.jsonl').open('rb') as f:
        rows=[json.loads(next(f))[0] for _ in range(max(indices)+1)]
    return [rows[i] for i in indices]

def candidate():
    verify()
    src=(room/'studio.js').read_text(encoding='utf8')
    marker='  if(!seed215||best.hits||best.load<=.04)return best;'
    return change(src,marker,'''  // When neither friction limit releases the loaded fabric, test an
  // intermediate station on the same arm. Preserve both panel bounds.
  if(!best.hits&&best.load>.04){
   copy185(stuck201,draw154);copy185(normal201,dirs172);
   copy185(draw154,start201);
   slip201=.5;
   let trial;
   try{route185();trial=strain201(resolve196())}finally{slip201=0}
   if(!trial.hits&&trial.energy<best.energy&&trial.load<best.load&&
      trial.residual<=Math.max(.000081,best.residual)&&trial.hem<=best.hem&&
      bounded215(trial,best)){
    best=trial;
   }else{
    copy185(draw154,stuck201);copy185(dirs172,normal201);
   }
  }
'''+marker)

def compare(a,b):
    assert (a['name'],a['id'],a['duration'])==(b['name'],b['id'],b['duration'])
    assert b['rows'][0]['t']==0 and abs(b['rows'][-1]['t']-b['duration'])<1e-7
    new=[]
    peaks=[0.,0.]
    changed=0
    for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
        for key in ('t','assemblies','waist','bottoms'):
            if x[key]!=y[key]:raise ValueError((key,i,a['name']))
        if x['strain']!=y['strain']:changed+=1
        if x['hits']!=y['hits']:new.append([i,'contact',x['hits'],y['hits']])
        for k,r in enumerate((x,y)):
            peaks[k]=max(peaks[k],*(p[1] for p in r['strain']))
        for j in range(4):
            def values(r):
                lo,hi,area,folds=r['strain'][j]
                return dict(width=max(abs(lo),abs(hi)),stretch=hi,area=abs(area),folds=folds,length=r['panels'][j][1],gauge=r['panels'][j][4],**{k:r['walls'][j][k] for k in ('reversed','opposed','thin')})
            before=values(x)
            for k,v in values(y).items():
                if v>before[k]+1e-5:new.append([i,j,k,before[k],v])
    return dict(name=a['name'],poses=len(a['rows']),changed=changed,peaks=peaks,new=new)

def update(results,state,terminal=False):
    head='' if terminal else '<meta http-equiv="refresh" content="10">'
    out=[f'<!doctype html><meta charset="utf-8">{head}<title>雨森 · 袖布滑動</title><style>body{{background:#102334;color:white;font:16px system-ui;margin:4vw}}td,th{{padding:10px;border-bottom:1px solid #456}}</style><h1>右袖與左袖滑動測試　{len(results)} / {len(indices)}</h1><p>{escape(state)} · {time.strftime("%H:%M:%S")}　所有量測仍待畫面驗收。</p><table><tr><th>動作</th><th>姿勢</th><th>有變化</th><th>最大橫向伸長 mm</th><th>退步指標筆數</th></tr>']
    for r in results:
        a,b=r['peaks']
        out.append(f"<tr><td>{escape(r['name'])}</td><td>{r['poses']}</td><td>{r['changed']}</td><td>{a:.2f} → {b:.2f}</td><td>{len(r['new'])}</td></tr>")
    tmp=page.with_suffix('.tmp')
    tmp.write_text(''.join(out)+'</table>',encoding='utf8');tmp.replace(page)
