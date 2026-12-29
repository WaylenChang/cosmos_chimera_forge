"""Prune groups of sleeve faces using the current arm hierarchy."""
import perf329
import perf360
import perf370
import perf374
from perf329 import release,here

room=release.BASE/'perf378'
port=19188


def panel(folder):
    return perf360.panel(folder,'contact378.c',',--export=buf365,--export=refit365,--export=check365,--export=recover372,--export=rejected378')


def transform(source,binary):
    src=perf374.transform(source,binary,room)
    for before,after in [
        ('3*bodyCount+26','3*bodyCount+27'),('pose:take(26)','pose:take(27)'),
        ('data.pose[25]=0;', 'data.pose[25]=0;data.pose[26]=0;'),
        ('const hits=api.check365(faces,+activeOnly,+probe,+reuse);',
         'const before378=api.rejected378();const hits=api.check365(faces,+activeOnly,+probe,+reuse);data.pose[26]+=(api.rejected378()-before378)>>>0;'),
        ('window.sleeveStats335??={checks365:0','window.sleeveStats335??={rejected378:0,checks365:0'),
        ('stats335.checks365+=data.pose[25];','stats335.checks365+=data.pose[25];stats335.rejected378+=data.pose[26];')]:
        release.require(src.count(before)==1,before)
        src=src.replace(before,after)
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,panel))
