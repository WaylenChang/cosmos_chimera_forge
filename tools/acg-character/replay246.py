"""Instrument the actual replay solver without changing any accepted particle or vertex."""
from cloth242 import room
from replay161 import build_replay
from probe214 import change
from pathlib import Path
import subprocess,json
here=Path(__file__).parent


def measure(room=room,side="Left"):
    assert side in ("Left","Right")
    code=build_replay(room,'surface166.cjs')
    code=change(code,'const totals=[];', 'const totals=[],timings205=[];')
    code=change(code,'const trace163=()=>{};',"""const trace163=key=>{
     if(side!=='TARGET')return;
     const out=draw154.map(face=>{
      const p=face.filter((v,i)=>i%57===56);
      const u=p.slice(1).map((v,j)=>v.clone().sub(p[j]));
      const a=u.slice(1).map((v,j)=>v.angleTo(u[j])*180/Math.PI);
      return [1000*(p[0].y-p[40].y),1000*u.reduce((s,v)=>s+v.length(),0),Math.max(...a),a.reduce((s,v)=>s+v,0),a.indexOf(Math.max(...a))+1,...a.slice(6,13)];
     });
     timings205.push([key,...out]);
    };""".replace("TARGET",side))
    code=stages(code)
    run=subprocess.run(['node',here/'browserReplay200.cjs',room/'impact246/result.json'],input=code.encode(),stdout=subprocess.PIPE,check=True,timeout=300)
    report=json.loads(run.stdout)
    (room/('trace246.json' if side=='Left' else 'traceRight246.json')).write_text(json.dumps(report,allow_nan=False))
    for sample in report['samples']:
        steps=sample['timings205']
        print(sample['motion'],sample['peakMM'],len(steps))
        if sample==report['samples'][-1]:
            for k,x,y in steps:print(k,*[round(a,1) for a in x])


def stages(code):
    code=change(code,'}strip183();weave(\'transfer\');transport181();slide188();weave(\'coupled\',false,recover206);support172();',""";trace163('area'+it)}
   strip183();trace163('strip');weave('transfer');trace163('transfer');transport181();trace163('transport');slide188();trace163('slide');weave('coupled',false,recover206);trace163('coupled');support172();trace163('support');""")
    code=change(code,'if(k%3===2)paths()}for(let it=0;it<4;',"""if(k%3===2)paths()}trace163('turn');for(let it=0;it<4;""")
    code=change(code,'select206();rim208();settle210();relax212();spread238();',"""select206();trace163('selected');rim208();settle210();trace163('lining');relax212();trace163('relax');spread238();trace163('crown');""")
    code=change(code,'return {rest,draw154};','trace163("end");return {rest,draw154};')
    code=change(code,'weave(true);if(k%3===2)paths()', '''weave(true);trace163("weave"+k);if(k%3===2){paths();trace163("path"+k)}''')
    return code


if __name__=='__main__':
    measure()
