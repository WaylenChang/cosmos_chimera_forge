"""Audit sibling room receipts, sample equality, live timing and real preview paints."""
from statistics import mean, median
from verify_fixed96 import BASE, OLD, check_inputs, measure, read, require, verify
from check_preview100 import check

def room(version):
    return BASE / f'rain82perf{version}'

def audit():
    for version,name in ((98,'parityA'),(99,'parity99a')):
        print('Room',version)
        path=room(version)/name
        control=verify(OLD/'ref96',path)
        for rate in ('10','30','60'):
            result=read(path,rate)
            for key in ('images','snapshots'):
                require(result[key]==read(room(97)/'checkD',rate)[key],key+' changed from 97')
    # Strip only the two transport insertions. All 99 solver bytes must survive.
    player=(room(100)/'studio.js').read_bytes()
    start=player.index(b' // Optional finite preview.')
    end=player.index(b' draw=function(now){',start)
    player=player[:start]+player[end:]
    start=player.index(b'  button.hidden=!supported(v)')
    end=player.index(b'  if(!supported(v)){',start)
    require(player[:start]+player[end:]==(room(99)/'studio.js').read_bytes(),'Solver drift')
    timings={97:[],100:[]}
    for version,order in ((100,'a'),(97,'a'),(97,'b'),(100,'b')):
        path=room(version)/('live100'+order)
        require(check_inputs(path)==control,'Mount drift')
        live=read(path,'result')
        marks=live['marks']
        dt=[b['now']-a['now'] for a,b in zip(marks,marks[1:])]
        draws=live['summary']['draws']
        require((draws['calls'],draws['triangles'])==(706,855490),'Changed draw load')
        if version==100:
            jobs={key:live['after'][key]-live['before'][key] for key in ('worker','draw','bend','fit','tension')}
            require(min(jobs.values())>0,'Missing worker or tension coverage')
            print(jobs)
        print(version,measure(live,True),f'median {median(dt):.1f} ms')
        timings[version].append(live['summary']['painted'])
    print({k:mean(v) for k,v in timings.items()})
    for name in ('previewB','previewC'):
        require(check_inputs(room(100)/name)==control,'Preview input mismatch')
        check(name)

if __name__=='__main__':
    audit()
