"""Compare the live 30 Hz timeline across the wrap, independently of the endpoint survey."""
from survey309 import room,change,inputs,verify,PieceProgress
from pathlib import Path
from html import escape
import json,math

names=['chr_run','chr_walk','chr_mine_pick','chr_swim_move','chr_atk_axe_hammer_2h_front']
def roster():
    data=json.loads((room.parent/'rain82cloth198/survey198/result.json').read_bytes())
    return [(x['name'],x['duration'],[r['t'] for r in x['rows']]) for x in data]

def stage(write=False):
    verify()
    src=(room/'studio.js').read_text(encoding='utf8')
    start=src.index('function clock96(){')
    clock=src[start:src.index('(()=>{',start)]
    data=roster()
    order=[next(i for i,c in enumerate(data) if c[0]==name) for name in names]
    js=(room/'coverage.js').read_text()
    js=change(js,'clips.slice(first,last)',f'{json.dumps(order)}.map(i=>clips[i]).slice(first,last)')
    line=next(x for x in js.splitlines() if 'const times=dense?' in x)
    js=change(js,line,clock+"""
  const sim=clock96(),edge=Math.ceil(c.duration*30),times=[0];
  sim.reset(0);
  for(let k=1;k<=edge+2;k++){
   sim.add(1/30);times.push(sim.next());
   if(sim.due())throw Error('Clock retained a step');
  }
  let state309;
""")
    js=change(js,'   sheet.sample(rows.length,times.length-1);','''   if(!rows.length)state309=v.fabric26;
   if(!state309||state309!==v.fabric26)throw Error('History lost');
   if(rows.length>=edge-2)sheet.sample(rows.length-edge+2,4);''')
    js=change(js,'rows.push({t,fitMs,hits,','rows.push({t,phase:clipTime(v,t),fitMs,hits,')
    runner=(room/'coverage.cjs').read_text()
    runner=change(runner,"const count=await ev('asset.actualClips.size');",f"const count={len(order)};")
    runner=change(runner,"'coverage.js'","'wrap309.js'")
    for f,body in [('wrap309.js',js),('wrap309.cjs',runner)]:
        if write:(room/f).write_bytes(body.encode())
        assert (room/f).read_text()==body

class WrapProgress(PieceProgress):
    def __init__(self):
        super().__init__()
        self.bounds=[]
    def record(self,c):
        super().record(c)
        rows=c['rows']
        edge=math.ceil(c['duration']*30)
        if len(rows)!=edge+3 or c['name']!=names[len(self.bounds)]:raise ValueError(c['name'])
        for j,r in enumerate(rows):
            if r['t']!=j/30 or abs(r['phase']-r['t']%c['duration'])>1e-10:raise ValueError((c['name'],j))
        if rows[edge]['phase']>=rows[edge-1]['phase']:raise ValueError('No wrap')
        travel=[max(w['travel']['peak'] for w in r['walls']) for r in rows]
        self.bounds.append((c['name'],edge,max(travel[1:edge]),travel[edge],max(travel[edge+1:])))
    def update(self,job):
        super().update(job)
        out=[f'<h2>固定步循環交界　{self.clips} / {len(names)}</h2><p>每秒 30 步。點動作名稱查看交界前兩步、回繞當下與後兩步。袖布位移含手臂移動，單位為毫米。量測仍需視覺驗收。</p>',
             '<table><tr><th>動作</th><th>回繞步數</th><th>交界前峰值</th><th>回繞當下</th><th>交界後峰值</th><th>全段穿腿</th><th>全段穿臂</th></tr>']
        for i,(name,j,x,y,z) in enumerate(self.bounds):
            flags=self.entries[i][-1]
            out.append(f'<tr><td><a href="{i}.jpg">{escape(name)}</a></td><td>{j}</td><td>{x:.2f}</td><td>{y:.2f}</td><td>{z:.2f}</td><td>{flags[2]}</td><td>{flags[3]}</td></tr>')
        return ''.join(out)+'</table>'

def finish(job,data):
    from progress212 import verify_archive
    for k,v in inputs().items():
        if json.loads((job/k).read_bytes())!=v:raise ValueError(k)
    if [c['name'] for c in data]!=names:raise ValueError('Wrong actions')
    p=WrapProgress()
    p.update(job)
    assert p.clips==len(names)
    verify_archive(job,data)
    (job/'complete.json').write_text(json.dumps(dict(clips=p.clips,poses=p.frames,bounds=p.bounds,inputs=inputs())))

if __name__=='__main__':
    data=roster()
    print('Sub-microsecond endpoints',sum(t[-1]-t[-2]<1e-6 for _,_,t in data))
    stage(True)
