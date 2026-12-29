"""Measure row errors throughout one exact replay of each recorded maximum."""
from replay246 import stages,here,build_replay,change
from cloth258 import room
import json,subprocess


def trace(folder=room):
    code=stages(build_replay(folder,'surface166.cjs'))
    code=change(code,'const totals=[];', 'const totals=[],timings205=[];')
    code=change(code,'const trace163=()=>{};',"""const trace163=key=>{
     const out=draw154.map((p,f)=>Array.from({length:41},(_,r)=>{
      let err=0;
      for(let i=r*57+1;i<(r+1)*57;i++)err+=p[i].distanceTo(p[i-1])-rest[f][i].distanceTo(rest[f][i-1]);
      return 1000*err;
     }));
     timings205.push([side,key,...out]);
    };""")
    run=subprocess.run(['node',here/'browserReplay200.cjs',folder/'width262/result.json'],input=code.encode(),stdout=subprocess.PIPE,check=True,timeout=300)
    report=json.loads(run.stdout)
    for sample in report['samples']:
        assert sample['peakMM']<1e-5
        rows=[s for s in sample['timings205'] if s[0]=='Right']
        peak,f,r=max((abs(d),f,r) for f,x in enumerate(rows[-1][2:]) for r,d in enumerate(x))
        print(sample['motion'],f,r,round(peak,2))
        print([(s[1],round(s[2+f][r],1)) for s in rows if s[1] in ('surface','wrapped','woven','turn','area3','slide','coupled','selected','crown','end')])
    (folder/'width262/stages.json').write_text(json.dumps(report,separators=(',',':'),allow_nan=False))


if __name__=='__main__':
    trace()
