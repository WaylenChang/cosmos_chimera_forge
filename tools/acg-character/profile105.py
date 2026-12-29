"""Profile the active player in the existing dedicated Chrome session."""
import os
import subprocess
import sys
from verify_fixed96 import BASE,HERE,measure,read,check_inputs,require

def run(folder,name,profile=True):
    out=folder/name
    require(not out.exists(),'Choose a new run name')
    src=(folder/'verify.cjs').read_text()
    probe=(HERE/'live_fixed96.js').read_text().replace(' const start=counts();',''' for(let i=0;i<20;i++)await wait();
 const start=counts();
 const before={...window.physics97?.stats,...window.batch98?.stats,...window.chest102?.stats,...window.body103?.stats,...window.phases105};''').replace('return {marks,summary}', '''return {marks,summary,before,after:{...window.physics97?.stats,...window.batch98?.stats,...window.chest102?.stats,...window.body103?.stats,...window.phases105},
    gpu:renderer.getContext().getParameter(renderer.getContext().getExtension("WEBGL_debug_renderer_info")?.UNMASKED_RENDERER_WEBGL||7937),
    viewport:[innerWidth,innerHeight,devicePixelRatio],camera:views[0].camera.position.toArray()}''')
    body="""
 await send('Profiler.enable');
 await send('Profiler.start');
 const result=await ev(process.env.LIVE97);
 const {profile}=await send('Profiler.stop');
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 fs.writeFileSync(process.env.OUT+'/cpu.json',JSON.stringify(profile));
 console.log(result.summary,result.gpu,result.before,result.after);
 }
"""
    if not profile:
        body='\n'.join(line for line in body.splitlines() if 'Profiler.' not in line and 'cpu.json' not in line)
    code=src[:src.index(' const result=await ev')]+body+src[src.index(' }finally{ws.close()'):]
    subprocess.run(['node','-','detail'],input=code.encode(),cwd=folder,check=True,
                   env={**os.environ,'OUT':name,'DENSE':'1','BASE91':'0','LIVE97':probe})
    check_inputs(out)
    if not profile:
        return
    print(measure(read(out,'result'),True))
    nodes=read(out,'cpu')['nodes']
    for node in sorted(nodes,key=lambda n:-n.get('hitCount',0))[:18]:
        f=node['callFrame']
        print(node['hitCount'],f['functionName'],f['lineNumber']+1)

if __name__=='__main__':
    for version in sys.argv[2:]:
        run(BASE/('rain82perf'+version),sys.argv[1])
