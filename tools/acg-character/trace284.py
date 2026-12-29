"""Track signed weft deviation and peak row through the actual membrane steps."""
from cloth283 import room,shoulder,source
from replay246 import stages,build_replay,change
from pathlib import Path
import json,subprocess
here=Path(__file__).parent


def measure(folder=room):
    code=build_replay(folder,'surface166.cjs')
    code=change(code,'const totals=[];', 'const totals=[],timings205=[];')
    code=change(code,'const trace163=()=>{};',"""const trace163=key=>{
     const out=draw154.map((face,f)=>{
      let peak=0,at=-1,link=0,col=-1;
      for(let r=0;r<41;r++){
       let error=0,max=0,c=0;
       for(let j=1;j<57;j++){
        const i=r*57+j,x=1000*(face[i].distanceTo(face[i-1])-rest[f][i].distanceTo(rest[f][i-1]));
        error+=x;if(x>max){max=x;c=j;}
       }
       if(Math.abs(error)>Math.abs(peak)){peak=error;at=r;link=max;col=c;}
      }
      return [peak,at,link,col];
     });
     timings205.push([side,key,...out]);
    };""")
    code=stages(code)
    code=change(code,'  return {load,energy,peak,tension,hem,shortening,hits,residual:evaluate185().residual};',"""  timings205.push([side,"decision",[hits,energy*1e6,evaluate185().residual*1000,...peak.map(x=>x*1000),...tension.map(x=>x*1000),hem*1000]]);
  return {load,energy,peak,tension,hem,shortening,hits,residual:evaluate185().residual};""")
    runner=change((here/'browserReplay200.cjs').read_text(),"assert(peak<1e-5,'Position mismatch '+motion+' '+peak);","assert(Number.isFinite(peak));")
    for src,tag in [(shoulder,'bend266'),(source,'width262')]:
        run=subprocess.run(['node','-e',runner,'check',src/tag/'result.json'],input=code.encode(),stdout=subprocess.PIPE,check=True,timeout=300)
        report=json.loads(run.stdout)
        (folder/(tag+'Trace284.json')).write_text(json.dumps(report,allow_nan=False))
        for s in report['samples']:
            ref=json.loads((folder/('local267.json' if tag=='bend266' else 'width262.json')).read_bytes())
            sample=next(x for x in ref['samples'] if x['motion']==s['motion'])
            rows=s['timings205']
            peak,side,f=max((abs(d[0]),side,i) for side,k,*panels in rows if k=='end' for i,d in enumerate(panels))
            assert abs(peak-max(r['now'] for r in sample['timings205']))<1e-5
            print(s['motion'],side,f,round(peak,2))
            if s['motion'] in ('chr_atk_bow_cone_19','chr_run_0'):
                for hand,k,*panels in rows:
                    if side==hand and k=='decision':print(k,*[round(x,3) for x in panels[0]])
                    if side==hand and k in ('selected','end'):
                        print(k,*[round(x,2) for x in panels[f]])


if __name__=='__main__':measure()
