"""Measure the wrapped support coordinate and local stretch on the recorded arm."""
from cloth262 import room
from replay246 import here,build_replay,change
import json,subprocess


def inspect(folder=room,tag='bend266'):
    code=build_replay(folder,'surface166.cjs')
    code=change(code,'const totals=[];', 'const totals=[],timings205=[];')
    code=change(code,' function wrap161(){',""" let trace269;
 function wrap161(){
  trace269={barrier185,slip201,recover206,columns:[]};
  if(side==='Right')timings205.push(trace269);""")
    code=change(code,'   const angle=Math.PI-lo;',"""   trace269.columns.push({c,phi,safe,x,y});
   const angle=Math.PI-lo;""")
    code=change(code,'     face[i].lerp(point161,1-released);',"""     if(f===1&&r===7){
      Object.assign(trace269.columns[c],{before:face[i].toArray(),distanceIn,station,point:point161.toArray(),released});
     }
     face[i].lerp(point161,1-released);
     if(f===1&&r===7)trace269.columns[c].wrapped=face[i].toArray();""")
    code=change(code,'  return {load,energy,peak,tension,hem,shortening,hits,residual:', '  trace269.peak=peak;return {load,energy,peak,tension,hem,shortening,hits,residual:')
    run=subprocess.run(['node',here/'browserReplay200.cjs',folder/tag/'result.json'],input=code.encode(),stdout=subprocess.PIPE,check=True,timeout=300)
    report=json.loads(run.stdout)
    for s in report['samples']:
        print(s['motion'],s['peakMM'])
        for trial in s['timings205']:
            if not trial.get('peak'):continue
            print(trial['slip201'],trial['barrier185'],round(trial['peak'][1]*1000,2),'angles',[round(c['safe'],2) for c in trial['columns'][::4]])
    (folder/tag/'wrap269.json').write_text(json.dumps(report,allow_nan=False))


if __name__=='__main__':
    inspect()
