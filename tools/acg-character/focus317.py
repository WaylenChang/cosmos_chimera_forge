"""Run selected 317 motions with the unchanged mounted 316 measurement harness."""
import sys
from focus316 import run
from compare317 import groups
import survey317
if __name__=='__main__':
    version,out,*args=sys.argv[1:]
    names=[a.removeprefix('chr_') for a in args]
    if version!='317' or not names or not set(names)<=set().union(*groups.values()):
        raise ValueError('Specify 317, a new output suffix and focused action names')
    survey317.verify()
    run(survey317.room,19117,out,names)
