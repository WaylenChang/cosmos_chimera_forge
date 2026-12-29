"""Time real 1x paints and current physical steps. Diagnostics use short intervals."""
import json
import math
import statistics
import sys
from measure328 import run, read
import stage415 as stage

def measure(room, action="climb_move", duration=3500, warm=70, *, insets=False):
    def script(code,probe,out):
        code=code.replace('climb_move',action).replace("if(v.method==='Runtime.exceptionThrown')failure", "if(v.method==='Runtime.exceptionThrown')console.error(v.params.exceptionDetails.exception?.description?.slice(0,800));if(v.method==='Runtime.exceptionThrown')failure")
        old=probe.replace('climb_move',action)
        new=old.replace('init<90',f'init<{warm}').replace('>=20000',f'>={duration}')
        new=new.replace('const marks=[];', """const deadline=performance.now()+45000,initialDebt=engine.debt;
 while(engine.debt>1/30&&performance.now()<deadline)await wait();
 const warmInfo={initialDebt,warmed:engine.stats.steps-init,debt:engine.debt};
 const marks=[];""").replace('return {marks,view:', 'return {marks,warmInfo,view:')
        new=new.replace('const marks=[];',  '''const marks=[];
 const snapshot=()=>JSON.parse(JSON.stringify(window.live415||{}));
 let start;''').replace('return {marks,warmInfo,view:', 'return {marks,warmInfo,start,end:snapshot(),view:')
        new=new.replace('last=engine.stats.paints;', 'last=engine.stats.paints;start??=snapshot();')
        return code.replace(json.dumps(old),json.dumps(new)).replace("if(failure)throw failure;", "if(failure)throw failure;").replace("if(v.method==='Runtime.exceptionThrown')","if(v.method==='Runtime.consoleAPICalled'&&v.params.type==='error')console.error(v.params.args.map(a=>a.value));if(v.method==='Runtime.exceptionThrown')")
    folder=run(True,False,room,False,script)
    return summary(folder,action,insets=insets)

def summary(folder,action=None,*,insets=False):
    r=read(folder,'result')
    if action:
        assert r["clip"]=="chr_"+action
    assert r['view']==[1160,820,1]
    if r["clip"]=="chr_climb_move":
        # The two full rings in pleats419.js each add one draw. Each
        # pleat contributes two triangles across 18 intervals.
        expected=(432,766544+(22+20)*18*2) if insets else (430,766544)
        assert (r["draws"]["calls"],r["draws"]["triangles"])==expected
    assert read(folder,'mount')==read(stage.stage414.ROOM/'live1798193728350602100','mount')
    marks=r['marks']
    a,b=marks[0],marks[-1]
    n=len(marks)-1
    seconds=(b['now']-a['now'])/1000
    intervals=[]
    for x,y in zip(marks,marks[1:]):
        assert y['paints']==x['paints']+1 and y['initial']==x['initial']
        assert y['steps']==x['steps']+1 and abs((y['t']-x['t'])*30-1)<1e-6
        intervals.append(y['now']-x['now'])
    print(r['clip'],r['draws'],r['view'],r['warmInfo'])
    print('wall, n, fps, median, p95, worst, debt in/out', seconds,n,n/seconds,statistics.median(intervals),
          sorted(intervals)[math.ceil(n*.95)-1],max(intervals),a['debt'],b['debt'])
    print({k:round((b[k]-v)/n,3) for k,v in a.items() if isinstance(v,(float,int)) and b[k]!=v})
    for k,end in r['end'].items():
        start=r['start'][k]
        print(k,{j:round((v-start[j])/n,3) for j,v in end.items() if j!='phases'},
              [round((v-w)/n,3) for v,w in zip(end['phases'],start['phases'])])
        assert end['sent']==end['done'] and end['errors']==0 and end['done']-start['done']==n
    assert set(r['end'])=={'Left','Right','waist'} and b["body"]-a["body"]==n
    assert all(math.isfinite(m[k]) for m in marks for k in ["now","t","steps","debt","initial","paints"])
    assert min(intervals)>0
    fps=n/seconds
    report=dict(folder=folder.name,served=read(folder,'served'),clip=r['clip'],view=r['view'],draws=r['draws'],
                warmed=r['warmInfo'],seconds=seconds,frames=n,fps=fps,hz=(b['steps']-a['steps'])/seconds,
                start=a['debt'],end=b['debt'],peak=max(m['debt'] for m in marks),
                median=statistics.median(intervals),p95=sorted(intervals)[math.ceil(n*.95)-1],worst=max(intervals),
                passed=seconds>=20 and fps>=30 and abs(fps/30-1)<.003 and b['debt']-a['debt']<=.001
                       and max(a['debt'],b['debt'])<1/30)
    (folder/'timing415.json').write_text(json.dumps(report,indent=2))
    print('Accepted interval',report['passed'],flush=True)
    return folder

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--live':
        stage.check(live=True)
        for action in sys.argv[2:] or ['climb_move']:
            measure(stage.ROOM,action,20000,96)
    else:
        measure(stage.ROOM,*sys.argv[1:])
