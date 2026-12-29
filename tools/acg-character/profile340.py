"""Collect a short CPU sample separately from live acceptance evidence."""
import json
from collections import Counter
from measure328 import run,read
from measure332 import wait_for_browser
from perf340 import room,release


def sample(code,probe,out):
    probe=probe.replace('init<90','init<24').replace('>=20000','>=12000')
    return code[:code.index(' const result=await ev')]+"""
 await send('Profiler.enable');
 await send('Profiler.start');
 const result=await ev("""+json.dumps(probe)+""");
 const {profile}=await send('Profiler.stop');
 fs.writeFileSync(process.env.OUT+'/cpu.json',JSON.stringify(profile));
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 console.log(process.env.OUT,result.clip,result.draws,result.marks.length);
 }
"""+code[code.index(' }finally{ws.close()'):]


def analyze(out):
    cpu=read(out,'cpu')
    nodes={n['id']:n for n in cpu['nodes']}
    parents={i:n['id'] for n in nodes.values() for i in n.get('children',[])}
    def label(i):
        f=nodes[i]['callFrame']
        return f["functionName"]+'@'+str(f["lineNumber"]+1)
    flat,tree=Counter(),Counter()
    for i in cpu['samples']:
        flat[label(i)]+=1
        seen=set()
        while i:
            seen.add(label(i))
            i=parents.get(i)
        tree.update(seen)
    for title,totals in [('Self',flat),('Inclusive',tree)]:
        print(title)
        for name,n in totals.most_common(24):
            print(round(n*100/len(cpu['samples']),2),name)


if __name__=='__main__':
    wait_for_browser('measure340.py')
    release.verify(live=True)
    analyze(run(True,False,room,True,sample))
