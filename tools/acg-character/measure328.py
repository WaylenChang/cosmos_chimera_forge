"""Measure live 1x and compare independent controlled histories in existing CDP."""
from perf328 import room, release
import json
import os
import subprocess
import sys
import time
from statistics import median
from pathlib import Path

def run(candidate, parity, room=room, strip=False, paired=None):
    folder = room if candidate else release.DEST
    out = ('match' if parity else 'live') + str(time.time_ns())
    src = (folder/'verify.cjs').read_text()
    prefix = src[:src.index(' const result=await ev')]
    if parity:
        prefix = prefix.replace('await send("Page.navigate"', '''await send("Page.enable");
 await send("Page.addScriptToEvaluateOnNewDocument",{source:"window.freeze=true"});
 await send("Page.navigate"''')
        probe = Path(__file__).with_name('compare_fixed96.js').read_text()
        probe = probe[:probe.index(' const plan=')] + " const plan=[['climb_move',12],['run',6],['walk',3]];\n" + probe[probe.index(' const snapshots='):]
        start = probe.index(' const loads=')
        probe = probe[:start] + ''' const loads=v.cloth86.sides.flatMap(h=>[...h.load.toArray(),
    ...h.strap.nodes.flatMap(b=>[...b.x.toArray(),...b.v.toArray(),...b.shift.toArray()])]);
''' + probe[probe.index('  const bones=',start):]
        probe = probe.replace('FPS96','30').replace('fixed?.stop();','fixed.stop();window.freeze=false;').replace('if(j%3===0)','').replace('fixed.render();','renderer.setScissorTest(false);renderer.clear();fixed.render();')
    else:
        probe = Path(__file__).with_name('sustain105.py').read_text().split('probe="""')[1].split('"""')[0]
    if strip:
        probe = probe.replace('return {summary:', 'return {strip:window.stripStats329,fold:window.foldStats330,panel:window.panelStats331,ring:window.ringStats332,shell:window.shellStats333,worker:window.sleeveStats335,finish:window.finishStats339,unfold:window.unfoldStats347,waist:window.waistStats351,trim:window.trimStats353,material:window.frameStats354,ringWorker:window.ringStats356,coupled:window.coupledStats355,thigh:window.thighStats368,recovery:window.recovery372,band:window.bandStats375,normal:window.fit382,summary:').replace('return {marks,view:', 'return {strip:window.stripStats329,fold:window.foldStats330,panel:window.panelStats331,ring:window.ringStats332,shell:window.shellStats333,worker:window.sleeveStats335,finish:window.finishStats339,unfold:window.unfoldStats347,waist:window.waistStats351,trim:window.trimStats353,material:window.frameStats354,ringWorker:window.ringStats356,coupled:window.coupledStats355,thigh:window.thighStats368,recovery:window.recovery372,band:window.bandStats375,normal:window.fit382,skin396:window.skinStats396,marks,view:')
    if not parity:
        marker='marks.push({now,...metrics()});'
        release.require(probe.count(marker)==1,'Camera trace hook')
        probe=probe.replace(marker,'marks.push({now,...metrics(),eye:[...v.camera.position.toArray(),...v.camera.quaternion.toArray(),v.camera.fov,v.camera.zoom]});')
    if strip and not parity:
        probe = probe.replace('const metrics=()=>({','const metrics=()=>({worker:{...window.sleeveStats335},finish:{...window.finishStats339},unfold:{...window.unfoldStats347},waist:{...window.waistStats351},trim:{...window.trimStats353},material:{...window.frameStats354},ringWorker:{...window.ringStats356},coupled:{...window.coupledStats355},thigh:{...window.thighStats368},ornament:{...window.ornament371},recovery:{...window.recovery372},band:{...window.bandStats375},normal:{...window.fit382},skin396:{...window.skinStats396},')
    code = prefix + ' const result=await ev('+json.dumps(probe)+''');
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 console.log(process.env.OUT,result.summary||[result.marks[0].steps,result.marks.at(-1).steps]);
 }
''' + src[src.index(' }finally{ws.close()'):]
    if paired:
        code = paired(code,probe,folder/out)
    subprocess.run(['node','-','detail'],input=code.encode(),cwd=folder,check=True,
                   env={**os.environ,'OUT':out,'DENSE':'1','ROOM_CDP_PORT':'19383','BASE155':'0'})
    return folder/out


def read(folder, name):
    return json.loads((folder / (name + '.json')).read_bytes())


def report(folders):
    reference = read(folders[0], 'mount')
    for folder in folders:
        release.require(read(folder,'mount') == reference, 'Outfit changed')
        for name, digest in read(folder,'served').items():
            release.require(release.digest(folder.parent/name.replace('-astra_fit','')) == digest, name)
        result = read(folder,'result')
        if 'marks' not in result:
            continue
        release.require(result['clip']=='chr_climb_move' and result['view']==[1160,820,1], 'View drift')
        draws = result['draws']
        release.require((draws['calls'],draws['triangles'])==(430,766544), 'Load drift')
        marks = result['marks']
        first,last = marks[0],marks[-1]
        intervals = []
        for a,b in zip(marks,marks[1:]):
            release.require(b['paints']==a['paints']+1 and b['initial']==a['initial'], 'Interrupted')
            release.require(b['steps']==a['steps']+1 and abs((b['t']-a['t'])*30-1)<1e-6,'Tick drift')
            intervals.append(b['now']-a['now'])
        seconds = (last['now']-first['now'])/1000
        release.require(seconds>=20 and min(intervals)>0, 'Invalid interval')
        count = len(intervals)
        print(folder.parent.name,folder.name,count,*(round(v,3) for v in (
            count/seconds,first['debt'],last['debt'],median(intervals),
            sorted(intervals)[int(.95*count)],max(intervals),
            *((last[k]-first[k])/count for k in ('skirt','sleeves','render')))))
    matches = [read(f,'result') for f in folders if f.name.startswith('match')]
    if matches:
        a,b = matches
        for key in ('snapshots','images'):
            release.require(a[key] and a[key]==b[key],key)
        print(len(a['snapshots']),len(a['snapshots'][0]['geometry']),len(a['images']))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--report':
        report([Path(p) for p in sys.argv[2:]])
    else:
        runs = [] if '--parity' in sys.argv else [run(c,False) for c in (True,False,False,True)]
        report(runs + [run(c,True) for c in (False,True)])
