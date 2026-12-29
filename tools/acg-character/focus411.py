"""Replay through the mounted branch. Compare each triangle identity and both walls."""
import json
import os
import subprocess
import time

import cloth326
from probe411 import available
from stage411 import PORT, ROOM, release
from watch326 import catalog, metrics, compare

PRIORITY = ('chr_pet_s','chr_getup','chr_climb_move','chr_mine_pick','chr_atk_axe_1h_dash')


def run(names=PRIORITY,mode=411):
    available()
    ids=[next(i for i,(_,n,_) in enumerate(catalog) if n==name) for name in names]
    code=cloth326.program(PORT,ids)
    def change(a,b):
        nonlocal code
        release.require(code.count(a)==1,a)
        code=code.replace(a,b)
    change('await send("Page.addScriptToEvaluateOnNewDocument"', 'await send("Page.enable");await send("Page.addScriptToEvaluateOnNewDocument"')
    change("':astra_fit'+(process.env.DENSE",f"':astra_fit&study={mode}'+(process.env.DENSE")
    change('window.fitFrame(v,t);',
           'const prevGPU={...window.study411?.stats};v.defer96=true;try{window.fitFrame(v,t)}finally{v.defer96=false}if(v.draw96){v.draw96.draw();v.draw96=null}const newGPU=window.study411?.stats||{};const gpu=Object.fromEntries(Object.keys(newGPU).filter(k=>typeof newGPU[k]===typeof 0).map(k=>[k,newGPU[k]-(prevGPU[k]||0)]));')
    change('rows.push({t,fitMs,hits','rows.push({t,fitMs,gpu,hits')
    change('  delete clip.sheet;', '''  delete clip.sheet;
  clip.gpu={};
  for(const r of clip.rows)for(const [k,v] of Object.entries(r.gpu))clip.gpu[k]=(clip.gpu[k]||0)+v;
  if(failure)throw failure;''')
    folder=ROOM/('focus'+str(mode)+'_'+str(time.time_ns()))
    print('Focused replay',folder,flush=True)
    if os.environ.get('AMEMORI_JOB'):
        from pathlib import Path
        from watch407 import write
        write(Path(os.environ['AMEMORI_JOB']), 'active.txt',folder.name)
    start=time.monotonic()
    env=dict(os.environ,OUT=folder.name,ROOM_CDP_PORT='19383',BASE155='0',CONTINUOUS='1')
    for k in ('DENSE','SLEEVE','CYCLE','FAST'):
        env.pop(k,None)
    subprocess.run(['node','-','detail'],cwd=ROOM,input=code.encode(),env=env,check=True)
    elapsed=time.monotonic()-start
    result=analyze(folder,ids,mode,elapsed)
    if os.environ.get('AMEMORI_JOB'):
        write(Path(os.environ['AMEMORI_JOB']),'active.txt','')
    return result


def analyze(folder,ids,mode,elapsed):
    release.require(json.loads((folder/'catalog.json').read_bytes())==catalog,'Catalog drift')
    clips=json.loads((folder/'result.json').read_bytes())
    ref=release.BASE/'paint326/all326v1'
    old={}
    for line in (ref/'clips.jsonl').open(encoding='utf8'):
        for c in json.loads(line):
            if c['name'] in [catalog[i][1] for i in ids]:
                old[c['name']]=c
    report={'elapsed':elapsed,'folder':folder.name,'actions':[]}
    for i,c in zip(ids,clips,strict=True):
        n=len(c['rows'])
        g=c['gpu']
        if mode!=405:
            for r in c['rows']:
                step=r['gpu']
                release.require(step['ticks']==1 and step['arms']==(2 if mode in (409,411) else 0)
                                and step['legs']==int(mode in (410,411)), 'Missing pose work')
            release.require(g['ticks']==n and g['arms']==(2*n if mode in (409,411) else 0)
                            and g['legs']==(n if mode in (410,411) else 0),'Inactive solver '+str(g))
        a,b=[metrics(i,t) for t in (old[c['name']],c)]
        diff=compare(a,b)
        flags=lambda f:{(j,k):p[4]+p[5] for (j,k),p in f[2].items()}
        before,after=flags(a),flags(b)
        changes=[(v-before[key],*key,before[key],v) for key,v in after.items() if before[key]!=v]
        changes.sort(reverse=True)
        diff['wallChanges']=changes
        (folder/f'changes{i}.json').write_text(json.dumps(diff,indent=1))
        record=dict(name=c['name'],id=i,count=n,old=a[0],new=b[0],added=len(diff['added']),
                    removed=len(diff['removed']),newFlags=sum(x[3]==0 for x in changes),
                    worst=changes[:3],gpu=g)
        report['actions'].append(record)
        print(json.dumps(record),flush=True)
    (folder/'review.json').write_text(json.dumps(report,indent=1))
    return report


if __name__=='__main__':
    run(PRIORITY[:1])
