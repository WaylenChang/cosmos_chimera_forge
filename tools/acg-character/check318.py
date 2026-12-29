import sys,json
import resume_cut317 as ref
from survey318 import room,source
def player(out):
    if out=='pilot':return room.parent/'focus318_pilot/player.js'
    if out in ('reach','layers','control'):return room.parent/'continuation318/studio.js'
    return room/'studio.js'
def read(version,out):
    folder=room.parent/f'focus{version}_{out}'
    if version==318:ref.PINS[318]=(19118,source.digest(player(out)))
    return ref.load(version,out)
def control():
    return read(317,'low')|read(317,'bend')
if __name__=='__main__':
    a=control()
    for out in sys.argv[1:]:
        b=read(318,out)
        import contextlib,io
        log=io.StringIO()
        with contextlib.redirect_stdout(log):ref.audit(a,b)
        print(log.getvalue().replace('316 -> 317','317 -> 318'))
        for name,c in b.items():
            for r in c['rows']:
                print(name,r['step'],r['trace']['Knife_pleat018'],len(dict(r['thighs']).get('Knife_pleat018',[])),r['extension']['Over skirt'])
