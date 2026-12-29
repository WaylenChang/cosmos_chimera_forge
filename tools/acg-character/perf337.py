"""Run two same-tick fine solves beside the independent initial waist integration."""
import perf329
import perf333
import perf335
import perf336
from perf329 import release

room=release.BASE/'perf337'
port=19147


def transform(source,binary):
    src=perf335.transform(source,binary,perf336)
    def change(before,after):
        nonlocal src
        release.require(src.count(before)==1,before)
        src=src.replace(before,after)

    change('const parallel335=sleeveFinishes.length===0;', 'const parallel335=true;')
    change(' return ()=>{\n  for(const t of targets)if(t.dirty){',
           ' function integrate337(){\n  for(const t of targets)if(t.dirty){')
    change('legs73.advance318();const finish=view.cloth86.skirts(targets,view.cloth86.elapsed,legs73);',
           '''legs73.advance318();return view.cloth86.skirts(targets,view.cloth86.elapsed,legs73);
 }
 function pressure337(finish){''')
    change('  skirts();finish?.(view);\n };',
           '''  skirts();finish?.(view);
 }
 function press337(){pressure337(integrate337())}
 press337.begin=()=>{
  const finish=integrate337();
  return ()=>pressure337(finish);
 };
 return press337;''')
    change('''  let pending335;
  for(const f of sleeveFinishes){
   const commit=f(dt);
   if(commit)pending335=commit;
  }
  if(pending335)pending335();
  view.join103?.();
  if(finalBand86)finalBand86(dt,press56);else press56?.()''',
           '''  const pending=[];
  for(const f of sleeveFinishes){
   const commit=f(dt);
   if(commit)pending.push(commit);
  }
  view.join103?.();
  let pressure=press56;
  if(pending.length&&press56){
   window.phase105('sleeveStart');
   pressure=press56.begin();
   window.phase105('skirtStart');
  }
  // Both current sleeves are needed for the field and the chest snapshot.
  for(const commit of pending)commit();
  if(finalBand86)finalBand86(dt,pressure);else pressure?.()''')
    change('join:0,copy:0,work:0,fold:0,shell:0','join:0,copy:0,work:0,fold:0,shell:0,shared:0,solved:0')
    change('3*bodyCount+24','3*bodyCount+26')
    change('pose:take(24)','pose:take(26)')
    change('const folds=window.foldStats330.jobs',
           'const {shared,solved}=window.prefixStats336;const folds=window.foldStats330.jobs')
    change('data.pose[22]=performance.now()-begin;',
           '''data.pose[22]=performance.now()-begin;
   data.pose[23]=window.prefixStats336.shared-shared;
   data.pose[24]=window.prefixStats336.solved-solved;''')
    change('stats335.completed++;','stats335.shared+=data.pose[23];stats335.solved+=data.pose[24];stats335.completed++;')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda: perf333.compile_cloth(room))
