"""Audit same-input replay, matched live timing and worker participation."""
import argparse
import statistics
from verify_fixed96 import BASE, OLD, NEW, verify, check_inputs, read, require, measure
from profile97 import run as benchmark

STUDY=BASE/'rain82perf97'


def compare(name,run):
    control=verify(OLD/'ref96', STUDY/name)
    for rate in ('10','30','60'):
        original=read(NEW/'final96',rate)
        current=read(STUDY/name,rate)
        for key in ('snapshots','images'):
            require(current[key]==original[key],f'96 drift at {rate}: {key}')
    profile=STUDY/'cpuD'
    require(check_inputs(profile)==control,'Profile mount mismatch')
    result=read(profile,'result')
    delta={k:result['after'][k]-result['before'][k] for k in ('worker','local','rails','sleeve')}
    require(min(delta[k] for k in ('worker','rails','sleeve'))>0,'Missing accelerated path')
    print('Profile including transport checks',delta)
    timings={NEW:[],STUDY:[]}
    for order,folders in enumerate(((NEW,STUDY),(STUDY,NEW))):
        for folder in folders:
            output=name+'_live'+str(order)
            if run:
                benchmark(folder,output,False)
            require(check_inputs(folder/output)==control,'Live mount mismatch')
            live=read(folder/output,'result')
            marks=live['marks']
            if folder==STUDY:
                print('Worker jobs',live['after']['worker']-live['before']['worker'])
            dt=[b['now']-a['now'] for a,b in zip(marks,marks[1:])]
            draws=live['summary']['draws']
            require((draws['calls'],draws['triangles'])==(706,855490),'Draw count drift')
            print(folder.name,measure(live,True),f'callback median {statistics.median(dt):.1f} ms')
            timings[folder].append(live['summary']['painted'])
    for folder,values in timings.items():
        print(folder.name,'mean paints/s',round(statistics.mean(values),3))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-live',action='store_true')
    parser.add_argument('--name',default='checkD')
    args=parser.parse_args()
    compare(args.name,args.run_live)
