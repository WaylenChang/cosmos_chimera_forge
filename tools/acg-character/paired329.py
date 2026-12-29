"""Paired diagnostic only. Switch whole functions in a single mounted document."""
from perf_features import FINAL_NORMALS, PANEL_STEPS, ARM_FRAMES, ARM_CONTACT, RAYS
from measure328 import run, read
from perf329 import room, release
import json
import sys


def paired(code,probe,out,native=False,trace=False):
    room = out.parent
    base = (release.DEST/'studio.js').read_text(encoding='utf8')
    test = (room/'studio.js').read_text(encoding='utf8')
    blocks=[('inner292','orient291','s,passes'),
                          ('orient291','relax305','s,repair'),
                          ('fold212','relax212','p,cut,u,g,sign,passes,paired,tension')]
    if 'function originalShell333(' in test:
        blocks.append(('shell210','span270','grid,field,gauge,inward,passes,seamPasses,limit,original,finish,exact263'))
    for name,end,args in blocks:
        marker=' function '+name+'('
        original=base[base.index(marker):base.index(' function '+end+'(')]
        start=test.index(marker,test.index('function sleeveMaterial(') if name in ('fold212','shell210') else 0)
        i=test.index('{',start)+1
        test=(test[:start]+original.replace(marker,' function base'+name+'(')+
              test[start:i]+f'if(window.baseline329)return base{name}({args});'+test[i:])
    test=test.replace('function strip291(group,closed,passes){',
        'function strip291(group,closed,passes){if(window.baseline329)return originalStrip329(group,closed,passes);')
    for entry in ('solve331(surface)','rings332(panels)'):
        token='function '+entry+'{'
        if token in test:
            test=test.replace(token,token+'if(window.baseline329)return false;')
    if room.name in ARM_FRAMES:
        start=base.index('    const original=silk[f].source.attributes.position;',base.index('  for(const [f,{position,refs,base}]'))
        hook='    for(const j of [i,lining]){'
        stop=base.index(hook,start)
        i=test.index('    // The solved direction owns the lining.')
        j=test.index(hook,i)
        test=test[:i]+'    if(window.baseline329){\n'+base[start:stop]+'    }else{\n'+test[i:j]+'    }\n'+test[j:]
    if native and room.name in RAYS:
        test='window.verify367=true;\n'+test
    source=out.parent/(out.name+'.js')
    if native and room.name in FINAL_NORMALS:
        # In the diagnostic only, poison skipped intermediate normals. The
        # normal path must republish finite values before any render.
        skip='stats382.deferred++;'
        publish='t.dirty=true;p.needsUpdate=true;normals94(t.geo);\n  }\n  phase368("write");'
        release.require(test.count(skip)==test.count(publish)==1,'Final normal diagnostic hooks')
        test=test.replace(skip,skip+'t.geo.attributes.normal.array.fill(NaN);')
        test=test.replace(publish,publish.replace('normals94(t.geo);',
             "normals94(t.geo);if(!t.geo.attributes.normal.array.every(Number.isFinite))throw Error('Stale panel normal');"))
    source.write_text(test,encoding='utf8')
    code=code.replace('await send("Page.navigate"', '''
 const body=fs.readFileSync(process.env.OUT+'.js').toString('base64');
 ws.addEventListener('message',event=>{
   const m=JSON.parse(event.data);
   if(m.method==='Fetch.requestPaused'){
     if(!m.params.request.url.startsWith(base+'studio.js'))throw Error('Unexpected URL');
     send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,
       responseHeaders:[{name:'Content-Type',value:'application/javascript; charset=utf-8'}],body});
   }
 });
 await send('Fetch.enable',{patterns:[{urlPattern:base+'studio.js*',resourceType:'Script'}]});
 await send("Page.navigate"''')
    # selectMotion rebuilds the rig on each action. Reuse materials, camera and GPU context.
    probe=probe.replace(
        'const snapshots=[],images=[],costs=[];', 'const snapshots=[],images=[],costs=[],jobs=[];').replace(
        'now+=100;', 'jobs.push({...window.stripStats329});now+=100;').replace(
        'return {strip:', 'return {jobs,strip:')
    if room.name in PANEL_STEPS:
        probe=probe.replace('const snapshots=[],','const batches=[],snapshots=[],').replace('function capture(v,j){','function capture(v,j){batches.push({...window.finishStats339});').replace('return {jobs,strip:', 'return {batches,jobs,strip:')
    if native and room.name in ARM_FRAMES|ARM_CONTACT:
        from control352 import draw_probe
        probe=draw_probe(probe,trace=trace)
        release.require('draw,raw,strip:' in probe and 'const draw=[]' in probe,'Draw diagnostics missing')
    if native and room.name in RAYS:
        probe=probe.replace('draw,raw,strip:', 'draw,raw,chest367:{...window.chest102.stats},strip:')
        release.require('chest367:' in probe,'Missing chest counters')
    if native:
        probe=probe.replace("if([0,3,n,30,33,60,63].includes(j)){","{")
        probe=probe.replace("canvas.width=320;canvas.height=320;","canvas.width=renderer.domElement.width;canvas.height=renderer.domElement.height;")
        probe=probe.replace("drawImage(renderer.domElement,0,0,320,320)","drawImage(renderer.domElement,0,0)")
    else:
        probe=probe.replace("['climb_move',12],['run',6],['walk',3]", "['climb_move',3],['run',3],['walk',3]")
    return code[:code.index(' const result=await ev')] + '''
 fs.renameSync(process.env.OUT+'.js',process.env.OUT+'/instrumented.js');
 for(const baseline of [true,false]){
    await ev('window.baseline329='+baseline);
    const result=await ev('''+json.dumps(probe)+''');
    fs.writeFileSync(process.env.OUT+'/'+(baseline?'base':'result')+'.json',JSON.stringify(result));
    console.log(process.env.OUT,baseline,result.summary,result.jobs);
 }
 }
''' + code[code.index(' }finally{ws.close()'):]


if __name__=='__main__':
    if '--330' in sys.argv:
        from perf330 import room
    folder=run(True,True,room,True,paired)
    a,b=read(folder,'base'),read(folder,'result')
    release.require(all(j['jobs']==0 for j in a['jobs']),'Control path')
    release.require(all(j['jobs'] and not j['fallback'] for j in b['jobs']),'Wasm path')
    if '--330' in sys.argv:
        release.require(b['fold']['jobs']>a['fold']['jobs'] and not b['fold']['fallback'],'Fold path')
    for key in ('snapshots','images'):
        release.require(a[key] and a[key]==b[key],key)
    print('Paired parity passed')
