"""Profile the two sleeves on actual pre-wrap snapshots in the browser engine."""
from cloth205 import room
from cloth203 import here
from replay161 import build_replay
from collections import Counter
import subprocess
import json


def instrument(code):
    marker='function update(frame){'
    profile="""const timings205={};
function timed205(name,fn){
 return (...args)=>{
  const group=name==='weave'?(name+':'+String(args[0]??'grid')):name;
  const start=performance.now();
  const result=fn(...args);
  const row=timings205[group]??={ms:0,calls:0};
  row.ms+=performance.now()-start;
  row.calls++;
  return result;
 };
}
"""
    assert code.count(marker)==1
    code=code.replace(marker,profile+marker)
    for key in ['paths','weave']:
        a=code.index(key+'=',code.index(' let ready=false; const '))
        z=code.index(')',a)+1
        body=code[a+len(key)+1:z]
        code=code[:a]+key+"=timed205('"+key+"',"+body+")"+code[z:]
    names=['wrap161','turn163','slit166','compression170','strip183','transport181',
           'slide188','support172','resolve196','evaluate185']
    patch='\n'.join(f" {key}=timed205('{key}',{key});" for key in names)
    point='trace163("surface");select206();' if 'function select206()' in code else 'trace163("surface");contact201();'
    assert code.count(point)==1
    return code.replace(point,patch+'\n'+point)


if __name__=='__main__':
    program=instrument(build_replay(room,'surface166.cjs'))
    result=subprocess.run(['node',here/'browserReplay200.cjs',room/'bowShots/result.json'],
                          input=program.encode(),check=True,capture_output=False,stdout=subprocess.PIPE,timeout=360)
    report=json.loads(result.stdout)
    assert len(report['samples'])==13 and report['peakMM']<1e-5
    totals=Counter()
    for sample in report['samples']:
        totals.update({key:val['ms'] for key,val in sample['timings205'].items()})
    assert totals.total()>0
    for name,elapsed in totals.most_common():
        print(name,round(elapsed/13,2),round(100*elapsed/totals.total(),2))
    report['msByStage']=dict(totals)
    (room/'profile.json').write_text(json.dumps(report,indent=2))
