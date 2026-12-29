"""Time isolated current-pose sleeve solves. Use test335.py separately for parity."""
import json
import subprocess
import test335
from perf340 import room as control
from perf342 import release,room


def measure(folder):
    test335.room=folder
    script=test335.program()
    if folder.name=='perf361':
        script=script.replace('  const reuse=probe&&clean361;', '  data.pose[25]++;const reuse=probe&&clean361;')
        script=script.replace('   contact196.invalidate();binned226=false;', '   data.pose[25]=0;contact196.invalidate();binned226=false;')
    a=script.index('  for(const [name,buffer]')
    b=script.index('  assert(data.flag[2]',a)
    script=script[:a]+"  console.log(JSON.stringify([i,state.side,...data.pose.slice(22)]));\n"+script[b:]
    script=script.replace('  const result=baseline({...state,sample});','').replace(' console.log(i,sample.motion,jobs.length);','')
    output=subprocess.run(['node','-',release.BASE/'rain82cloth293/bowShots/result.json',folder/'strip329.wasm','13'],
        input=script.encode(),check=True,stdout=subprocess.PIPE,
        creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
    data=[json.loads(line) for line in output.stdout.splitlines()]
    release.require(len(data)==26 and all(d[2]>0 and d[4]>0 for d in data),'Invalid sleeve samples')
    if folder.name in ('perf361','perf365'):
        release.require(all(d[5]>0 for d in data),'No arm checks')
        print('Arm checks',sum(d[5] for d in data))
    print(folder.name,'total worker ms',round(sum(d[2] for d in data),2),'warm',round(sum(d[2] for d in data[6:]),2),flush=True)
    if folder.name=='perf378':
        print('Rejected faces',sum(row[6] for row in data))
        return [row[:6] for row in data]
    if folder.name=='perf398':
        print('Fold/wall/local/wait ms',*[round(sum(d[i] for d in data),2) for i in (9,10,11,12)])
        release.require(all(d[9]>0 and d[10]>0 and d[11]==0 for d in data[6:]),'Missing helper')
    if folder.name in ('perf369','perf383','perf389','perf390','perf395','perf398','perf392','perf402','perf403'):
        print('Second panel remote/local/wait ms',*[round(sum(d[i] for d in data),2) for i in (6,7,8)])
        return [d[:6] for d in data]
    return data


if __name__=='__main__':
    import sys
    if '--343' in sys.argv:
        from perf342 import room as control
        from perf343 import room
    if '--344' in sys.argv:
        from perf342 import room as control
        from perf344 import room
    if '--345' in sys.argv:
        from perf342 import room as control
        from perf345 import room
    if '--359' in sys.argv:
        from perf356 import room as control
        from perf359 import room
    if '--361' in sys.argv:
        from perf356 import room as control
        from perf361 import room
    if '--369' in sys.argv:
        from perf365 import room as control
        from perf369 import room
    if '--403' in sys.argv:
        from perf392 import room as control
        from perf403 import room
    if '--402' in sys.argv:
        from perf392 import room as control
        from perf402 import room
    if '--398' in sys.argv:
        from perf392 import room as control
        from perf398 import room
    if '--392' in sys.argv:
        from perf392 import room
    if '--395' in sys.argv:
        from perf389 import room as control
        from perf395 import room
    if '--390' in sys.argv:
        from perf389 import room as control
        from perf390 import room
    if '--389' in sys.argv:
        from perf380 import room as control
        from perf389 import room
    if '--383' in sys.argv:
        from perf380 import room as control
        from perf383 import room
    if '--379' in sys.argv:
        from perf377 import room as control
        from perf379 import room
    if '--378' in sys.argv:
        from perf374 import room as control
        from perf378 import room
    if '--376' in sys.argv:
        from perf372 import room as control
        from perf376 import room
    if '--365' in sys.argv:
        from perf361 import room as control
        from perf365 import room
    a,b,c,d=[measure(f) for f in (control,room,room,control)]
    for group in zip(a,b,c,d,strict=True):
        release.require(len({tuple(r[:2]+r[3:]) for r in group})==1,'Job drift')
    for first in [0,6]:
        total=lambda x,y:sum(r[2] for r in x[first:]+y[first:])
        print('First sample',first//2,'worker time reduction %',round(100*(1-total(b,c)/total(a,d)),2))
