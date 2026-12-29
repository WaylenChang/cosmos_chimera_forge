"""Parallelize independent panels after completing the actual shared hem."""
import perf329
import perf362
import perf365
from perf329 import release,here

room=release.BASE/'perf369'
port=19179


def transform(source,binary,room=room):
    return add_panel(perf365.transform(source,binary,room))


def add_panel(src):
    start=src.index('function worker335(')
    end=src.index('const pool338=',start)
    part=src[start:end]
    def change(a,b):
        nonlocal part
        release.require(part.count(a)==1,a)
        part=part.replace(a,b)
    change(' function upload169(){',(here/'lane369.js').read_text()+' function upload169(){')
    change('()=>api.coupled182((recover?', '()=>coupled369((recover?')
    change('   data.pose[25]=0;', '   data.pose.fill(0,25);')
    src=src[:start]+part+src[end:]
    part=src
    change('3*bodyCount+26','3*bodyCount+29')
    change('pose:take(26)','pose:take(29)')
    change('window.sleeveStats335??={','window.sleeveStats335??={remote369:0,local369:0,wait369:0,')
    change('   stats335.checks365+=data.pose[25];','   stats335.remote369+=data.pose[26];stats335.local369+=data.pose[27];stats335.wait369+=data.pose[28];\n   stats335.checks365+=data.pose[25];')
    return part


def compile_cloth():
    # Use 362's contact compiler with a separate weave source.
    return perf362.compile_cloth(room,perf365.panel,here/'weave369.c')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
