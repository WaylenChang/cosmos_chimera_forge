"""Batch exact arm intersections in each fine solver's private memory."""
import perf329
import perf360
import perf361
import perf362
from perf329 import release,here

room=release.BASE/'perf365'
port=19175


def panel(folder):
    return perf360.panel(folder,'arm365.c',',--export=buf365,--export=refit365,--export=check365')


def transform(source,binary,room=room):
    src=perf361.arm_probes(perf362.transform(source,binary,room))
    start=src.index('function worker335(')
    end=src.index('const pool338=',start)
    worker=src[start:end]
    def change(a,b):
        nonlocal worker
        release.require(worker.count(a)==1,a)
        worker=worker.replace(a,b)
    change(' const root=tree(rows);',' const root=tree(rows);\n'+(here/'arm365.js').read_text())
    change('   refit(root);','   if(packed365)packed365.refit();else refit(root);')
    change('  const reuse=probe&&clean361;','  const reuse=probe&&clean361;\n  if(packed365)return packed365.check(p,activeOnly,probe,reuse);')
    change('   contact196.invalidate();binned226=false;', '   data.pose[25]=0;contact196.invalidate();binned226=false;')
    src=src[:start]+worker+src[end:]
    src=src.replace('window.sleeveStats335??={launched:0','window.sleeveStats335??={checks365:0,packed365:0,launched:0')
    src=src.replace('stats335.shared+=data.pose[23];','stats335.checks365+=data.pose[25];stats335.packed365+=+(data.pose[25]>0);stats335.shared+=data.pose[23];')
    release.require(src.count('stats335.packed365')==1,'Arm receipt')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf362.compile_cloth(room,panel))
