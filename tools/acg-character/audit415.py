"""Replay dressed poses through the deferred branch and retain individual differences."""
import json
import os
import subprocess
import sys
import time
import cloth326
from focus411 import PRIORITY, catalog, metrics, compare
import stage415 as stage

CONTROL = ['focus414_1798193938305703300', 'focus414_1798194051171691200']

def analyze(folder, elapsed):
    def read(room):
        assert json.loads((room/'catalog.json').read_bytes())==catalog
        return json.loads((room/'result.json').read_bytes())
    prior={c['name']:c for path in CONTROL for c in read(stage.stage414.ROOM/path)}
    report=dict(elapsed=elapsed,control=CONTROL,current=folder.name,actions=[])
    for c in read(folder):
        i=next(i for i,(_,name,_) in enumerate(catalog) if name==c['name'])
        a,b=(metrics(i,x) for x in (prior[c['name']],c))
        diff=compare(a,b)
        flags=lambda f:{(j,k):p[4]+p[5] for (j,k),p in f[2].items()}
        before,after=flags(a),flags(b)
        changes=sorted([(v-before[key],*key,before[key],v) for key,v in after.items() if v!=before[key]],reverse=True)
        diff['wallChanges']=changes
        (folder/f'changes{i}.json').write_text(json.dumps(diff,indent=1))
        record=dict(name=c['name'],id=i,count=len(c['rows']),old=a[0],new=b[0],added=len(diff['added']),
                    removed=len(diff['removed']),newFlags=sum(x[3]==0 for x in changes),
                    worst=changes[:3],addedByPose=sorted(set((j,k) for j,k,*_ in diff['added'])))
        report['actions'].append(record)
        print(c["name"],record['count'],[round(k,3) for k,j in a[0]],'->',[round(k,3) for k,j in b[0]],
              'added, removed, new flags', record['added'],record['removed'],record['newFlags'],changes[:1],flush=True)
    (folder/'versus414.json').write_text(json.dumps(report,indent=1))
    print(folder,round(elapsed,1),'s',flush=True)
    return report

def run(names):
    stage.check(live=True)
    ids=[next(i for i,(_,n,_) in enumerate(catalog) if n==name) for name in names]
    code=cloth326.program(stage.PORT,ids)
    for old,new in [('await send("Page.addScriptToEvaluateOnNewDocument"', 'await send("Page.enable");await send("Page.addScriptToEvaluateOnNewDocument"'),
                    ('window.fitFrame(v,t);','v.defer96=true;try{window.fitFrame(v,t)}finally{v.defer96=false}if(v.draw96){v.draw96.draw();v.draw96=null}'),
                    ('  delete clip.sheet;', '  delete clip.sheet;if(failure)throw failure;')]:
        assert code.count(old)==1
        code=code.replace(old,new)
    folder=stage.ROOM/('focus415_'+str(time.time_ns()))
    print('Focused replay',folder,flush=True)
    env=dict(os.environ,OUT=folder.name,ROOM_CDP_PORT='19383',BASE155='0',CONTINUOUS='1')
    for k in ('DENSE','SLEEVE','CYCLE','FAST'):
        env.pop(k,None)
    start=time.monotonic()
    subprocess.run(['node','-','detail'],cwd=stage.ROOM,input=code.encode(),env=env,check=True,timeout=420)
    return analyze(folder,time.monotonic()-start)

if __name__=='__main__':
    run(PRIORITY[1:] if sys.argv[1:]==['more'] else PRIORITY[:1])
