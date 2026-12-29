"""Keep the original sparse harness and capture intermediate contact counts."""
from pathlib import Path
import sys
import focus316 as probe
import survey318 as study
from compare317 import groups
from probe214 import change
original=probe.source.probe
def instrument():
    p=change(original(),'const started=performance.now();window.fitFrame','window.trace318=steps.includes(step)?{}:null;const started=performance.now();window.fitFrame')
    p=change(p,'fitMs,hits,pieces','fitMs,trace:window.trace318,hits,pieces')
    p=change(p,"   sheet.sample(rows.length,times.length-1);",Path(__file__).with_name("observe318.js").read_text()+"   sheet.sample(rows.length,times.length-1);")
    p=change(p,"trace:window.trace318","extra,trace:window.trace318")
    return p
if __name__=='__main__':
    out,*names=sys.argv[1:]
    if not names or not set(names)<=set().union(*groups.values()):raise ValueError(names)
    observe=out.startswith("reference")
    if observe:study.base.verify()
    else:study.verify()
    probe.source.probe=instrument
    probe.run(study.base.room if observe else study.room,19117 if observe else 19118,out,names)
