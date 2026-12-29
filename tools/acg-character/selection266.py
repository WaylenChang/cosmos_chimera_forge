"""Inspect admissible contact states before altering any material response."""
from cloth262 import room
from replay246 import here,build_replay,change
import json,subprocess


def inspect(folder=room,tag='bend266'):
    code=build_replay(folder,'surface166.cjs')
    code=change(code,'const totals=[];', 'const totals=[],timings205=[];')
    code=change(code,' function contact201(){',""" function record266(label,s){
   timings205.push({side,label,recover206,seed215,...s});
  }
  function contact201(){""")
    for name in ('stick','slide','trial'):
        m='const '+name+'=strain201(resolve196());'
        assert m in code
        label="'warm'+slip201" if name=='trial' else "'"+name+"'"
        code=code.replace(m,m+'record266('+label+','+name+');')
    code=change(code,'select206();rim208();',"""select206();record266("chosen",strain201(resolve196(true)));rim208();""")
    code=change(code,'return {rest,draw154};','record266("final",strain201(resolve196(true)));return {rest,draw154};')
    run=subprocess.run(['node',here/'browserReplay200.cjs',folder/tag/'result.json'],input=code.encode(),stdout=subprocess.PIPE,check=True,timeout=300)
    report=json.loads(run.stdout)
    for s in report['samples']:
        assert s['peakMM']<1e-5
        print(s['motion'])
        for row in s['timings205']:
            if row['side']=='Right':
                print(row['label'],int(row['recover206']),row['hits'],*[round(1000*x,2) for x in (*row['peak'],*row['tension'],row['hem'],row['energy'],row['residual'])])
    (folder/tag/'selection.json').write_text(json.dumps(report,allow_nan=False))


if __name__=='__main__':
    inspect()
