"""Audit current Release 326 live receipts without legacy room 105 call assumptions."""
from pathlib import Path
import math
import sys
from statistics import mean
from measure328 import read, report
from perf328 import release
from perf_features import PANEL_STEPS


def live_rate(marks):
    # report() already verifies one render + one fixed step per mark pair.
    start,end=marks[0],marks[-1]
    count=len(marks)-1
    seconds=(end['now']-start['now'])/1000
    for mark in marks:
        release.require(all(math.isfinite(mark[k]) for k in
            ('now','paints','steps','initial','t','debt','parallel','matrixBatches','body','fields')),
            'Invalid live counters')
    release.require(seconds>=20 and count>0,'Short run')
    for key,factor in [('parallel',1),('body',1),('matrixBatches',1),('fields',47)]:
        release.require(end[key]-start[key]==factor*count,key+' count drift')
    for key in ('skirt','sleeves','render'):
        release.require(end[key]>start[key],key+' inactive')
    fps=(end['paints']-start['paints'])/seconds
    hz=(end['steps']-start['steps'])/seconds
    speed=(end['t']-start['t'])/seconds
    debt=end['debt']-start['debt']
    return dict(fps=fps,hz=hz,speed=speed,debt=debt,
                passed=fps>=30 and hz>=30 and abs(speed-1)<.003 and debt<=.001)


def audit(paths):
    release.require(len(paths)==4 and len(set(p.resolve() for p in paths))==4,'Need four distinct runs')
    candidate=paths[0].parent.resolve()
    base=release.DEST.resolve()
    release.require(candidate!=base and [p.parent.resolve() for p in paths]==
                    [candidate,base,base,candidate],'Unexpected trial order')
    release.require([int(p.name.removeprefix('live')) for p in paths]==
                    sorted(int(p.name.removeprefix('live')) for p in paths),'Time order')
    report(paths)
    cameras={}
    rates=[]
    for folder in paths:
        data=read(folder,'result')
        if candidate.name in PANEL_STEPS:
            for mark in data['marks']:
                eye=mark['eye']
                previous=cameras.setdefault(mark['t'],eye)
                release.require(len(eye)==9 and all(math.isfinite(x) and abs(x-y)<1e-7
                                for x,y in zip(eye,previous,strict=True)),'Camera drift at '+str(mark['t']))
            release.require(data['marks'][0]['t']==next(iter(cameras)),'Camera start phase')
        if folder.parent.resolve()==candidate:
            expected=('strip','panel','ring') if candidate.name in PANEL_STEPS else {'perf328':(), 'perf330':('strip','fold'),
                      'perf332':('strip','fold','panel','ring'),
                      'perf335':('strip','fold','panel','ring','shell'),
                      'perf337':('strip','panel','ring'),'perf338':('strip','panel','ring'),
                      'perf339':('strip','panel','ring'),'perf340':('strip','panel','ring')}[candidate.name]
            for key in expected:
                release.require(data[key]['jobs']>0 and data[key]['fallback']==0,key)
            if candidate.name in PANEL_STEPS:
                from measure342 import validate_live
                validate_live(candidate,data['marks'])
            if candidate.name in ('perf335','perf337','perf338','perf339','perf340'):
                from measure335 import check
                marks=data['marks']
                check(marks[0]['worker'],marks[-1]['worker'],
                      (2 if candidate.name in ('perf337','perf338','perf339','perf340') else 1)*(len(marks)-1))
            if candidate.name in ('perf339','perf340'):
                from measure339 import panel_check
                panel_check(marks[0]['finish'],marks[-1]['finish'],len(marks)-1)
        rate=live_rate(data['marks'])
        rates.append(rate)
        print(folder.name,'speed',round(rate['speed'],5),'debt growth',round(rate['debt'],3),
              'PASS' if rate['passed'] else 'FAIL')
    a,b,c,d=rates
    control=mean([b['fps'],c['fps']])
    trial=mean([a['fps'],d['fps']])
    print('Control %.4f FPS, candidate %.4f FPS, change %+.2f%%' %
          (control,trial,(trial/control-1)*100))
    print('Improved in both orders:',a['fps']>b['fps'] and d['fps']>c['fps'])
    return a['passed'] and d['passed']


if __name__=='__main__':
    if not audit(list(map(Path,sys.argv[1:]))):
        sys.exit('Live playback did not reach sustained 30 Hz.')
