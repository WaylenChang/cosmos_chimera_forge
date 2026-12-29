"""Check native and independent histories, then a single full-load live sample."""
from perf_features import WALL_HELPERS, SKIN_BATCH, FINAL_NORMALS, STATIC_FIELDS, PRODUCTS, PROPOSALS, SWEEP, RECOVERY, EARLY_ORNAMENT, DUAL_PANEL, THIGH, RAYS, ARM_CONTACT, ARM_FRAMES, CONTACT, WAIST_FRAMES, CHEST, UNFOLD, PANEL_STEPS, EARLY_SKIN, SPLIT_PHASES, WAIST, TRIM, MATERIAL, RING_WORKER
import ctypes
import sys
import traceback
from audit332 import live_rate
from measure328 import read,report,run
from measure330 import supervise
from measure332 import native_pair,wait_for_browser
from measure335 import check
from measure339 import panel_check
from perf342 import room,release
from pixels328 import compare


def check_step(first,last):
    jobs=lambda m:m['remote']+m['main']
    release.require(last['batches']>first['batches'] and jobs(last)-jobs(first)>=45,
                    'Incomplete dressed panel step')


def ring_check(a,b,count):
    delta={k:b['ringWorker'][k]-v for k,v in a['ringWorker'].items()}
    rows=b['coupled']['rows']-a['coupled']['rows']
    batches=b['coupled']['jobs']-a['coupled']['jobs']
    release.require(delta['remote']>=count and not delta['stalled'] and
                    batches==delta['remote']+delta['local'] and rows>=count,'Missing ring worker')
    if 'components' in delta:
        release.require(delta['components']>=2*count,'Missing parallel ring components')
    if 'proved' in delta:
        release.require(delta['proved']+delta['ordered']==delta['remote'],'Unaccounted convergence')
    if 'accepted387' in delta:
        release.require(delta['resumed387']<=delta['ordered'] and delta['accepted387']>=delta['resumed387'],'Invalid prefix count')
    return dict(**delta,rows=rows,batches=batches)


def material_check(a,b):
    delta=tuple(b['material'][k]-a['material'][k] for k in ('rows','batches'))
    release.require(min(delta)>0,'Missing current material matrices')
    return delta


def trim_check(a,b):
    delta={k:b['trim'][k]-v for k,v in a['trim'].items()}
    release.require(all(delta[k]>0 for k in ('piping','fabric','matrices')) and not delta['fallback'],
                    'Incomplete accessory fit')
    return delta


def helper398(a,b,live=False):
    first,last=a['worker'],b['worker']
    folds,shells,remote,wall,local,wait=[last[k]-first[k] for k in
        ('fold','shell','fold398','wall398','local398','wait398')]
    release.require(folds>0 and shells>0 and 2*(remote+wall+local)==folds+2*shells
                    and min(remote,wall,local,wait)>=0,'Unaccounted sleeve interiors')
    if live:
        release.require(local==0 and 2*remote==folds and wall==shells,'Local sleeve interiors')
    return dict(folds=remote,walls=wall,local=local,wait=round(wait,3))


def second_panel(a,b,ticks,live=False):
    first,last=a['worker'],b['worker']
    remote,local,wait=[last[k]-first[k] for k in ('remote369','local369','wait369')]
    release.require(remote>0 and remote+local>=ticks and wait>=0,'Missing sleeve panel work')
    if live:
        release.require(local==0 and remote>=ticks,'Local sleeve panel fallback')
    return dict(remote=remote,local=local,wait=round(wait,3))


def skin_check396(a,b):
    d={k:v-a['skin396'][k] for k,v in b['skin396'].items()}
    arm=b['worker']['armPoints375']-a['worker']['armPoints375']
    leg=b['thigh']['bodyPoints']-a['thigh']['bodyPoints']
    release.require(d['arm']==arm>0 and d['leg']==leg>0 and d['skirt']>0
                    and d['reuse']>0 and d['fallback']==0,'Incomplete current skin batch')
    if 'shared' in d:
        release.require(0<d['shared']<=min(leg,d['hip']),'Missing hip overlap')
    return d


def products_check(a,b,count):
    points,panels=(b['worker'][k]-a['worker'][k] for k in ('armPoints375','panels375'))
    vertices,inverses=(b['band'][k]-a['band'][k] for k in ('vertices','inverses'))
    release.require(points>0 and panels==4*count and 0<inverses<=vertices,'Missing current skin products')
    if 'surfaces392' in b['worker']:
        release.require(b['worker']['surfaces392']-a['worker']['surfaces392']==2*count,'Missing sleeve reconstruction')
    if 'writes391' in b['worker']:
        rows,writes=(b['worker'][k]-a['worker'][k] for k in ('rows','writes391'))
        release.require(0<rows<=writes==count*4*2*2337,'Incomplete sleeve transforms')
    if 'packed401' in b['worker']:
        release.require(b['worker']['packed401']-a['worker']['packed401']==rows,'Partial sleeve matrix block')
    return dict(points=points,panels=panels,vertices=vertices,inverses=inverses)


def recovery_check(a,b,count):
    d={k:b['recovery'][k]-v for k,v in a['recovery'].items()}
    release.require(d['clear']>0 and d['clear']+d['loaded']==45*count
                    and 0<=d['reverted']<=d['changed']<=d['clear'],'Incomplete panel recovery')
    return d


def thigh_check(a,b,count):
    d={k:b['thigh'][k]-v for k,v in a['thigh'].items()}
    release.require(d['builds']==count and not d['slow'] and d['checks']>=count and
                    d['faces']>=d['checks'],'Incomplete current thigh traversal')
    if 'direct399' in d:
        release.require(d['indices399']==d['checks'] and d['direct399']>0,'Missing joined skirt data')
    if 'bodyTriangles' in d:
        release.require(d['bodyTriangles']>32768*count and d['bodyPoints']>0,'Incomplete full thigh surface')
    return {k:round(v/count,3) for k,v in d.items()}


def ray_counts(a,b):
    rays=b['rays367']-a.get('rays367',0)
    rejected=(b['rejected367']-a.get('rejected367',0))%2**32
    release.require(rays>0 and rejected>0,'No webbing queries or culling')
    return rays


def arm_contact(a,b,ticks):
    start,end=a['worker'],b['worker']
    checks=end['checks365']-start['checks365']
    release.require(end['packed365']-start['packed365']==ticks and checks>=ticks,'Missing arm queries')
    return checks


def arm_frames(a,b,ticks):
    first,last=a['worker'],b['worker']
    rows=last['rows']-first['rows']
    release.require(last['panels364']-first['panels364']==4*ticks and rows>0,'Missing sleeve frames')
    return rows


def current_contact(delta):
    release.require(delta['substeps']>0 and delta['passes']==6*delta['substeps']
                    and delta['loads']>=delta['slips']>=0,'Waist contact substeps')


def waist_check(a,b):
    delta={k:b['waist'][k]-v for k,v in a['waist'].items()}
    release.require(delta['prepared']>0 and delta['shared']>0 and delta['passes']>0
                    and delta['passes']%6==0,'Incomplete waist pass')
    if 'packed400' in delta:
        release.require(delta['used400']==delta['packed400'] and 0<delta['forward400']<delta['packed400'],
                        'Missing current packed waist transforms')
    if 'written384' in delta:
        release.require(delta['written384']>0,'Missing current waist offsets')
    return delta


def unfold_check(a,b):
    change={key:b['unfold'][key]-v for key,v in a['unfold'].items()}
    print('Current wall searches',change)
    release.require(change['jobs']>0 and not change['fallback'],'Wall search inactive or fallback')


def worker(room=room,predecessor='measure340.py'):
    wait_for_browser(predecessor,independent=room.name in (RECOVERY|SWEEP))
    release.verify(live=True)
    print('Check native histories')
    a,b=native_pair(room)
    check(a['worker'],b['worker'],48)
    if room.name in WALL_HELPERS:
        print('Native interiors',helper398(a,b))
    if room.name in SKIN_BATCH:
        print('Native current skin',skin_check396(a,b))
    if room.name in PRODUCTS:
        print('Native skin products',products_check(a,b,24))
    if room.name in RECOVERY:
        print('Native recovery',recovery_check(a,b,24))
    if room.name in DUAL_PANEL:
        print('Native second panels',second_panel(a,b,48))
    if room.name in THIGH:
        print('Native thigh per step',thigh_check(a,b,24))
    if room.name in RAYS:
        print('Native webbing queries',ray_counts(a['chest367'],b['chest367']))
    if room.name in ARM_CONTACT:
        print('Native arm checks',arm_contact(a,b,48))
    if room.name in ARM_FRAMES:
        arm_frames(a,b,24)
    panel_check(a['finish'],b['finish'],24)
    if room.name in UNFOLD:
        unfold_check(a,b)
    if room.name in PANEL_STEPS:
        release.require(len(b['batches'])==24,'Missing native batch trace')
        for first,last in zip([a['finish']]+b['batches'][:-1],b['batches'],strict=True):
            check_step(first,last)
        release.require(b['panel']['jobs']-a['panel']['jobs']>=45*24,'Missing native panels')
    if room.name in WAIST:
        if room.name in CONTACT:
            current_contact(waist_check(a,b))
        if room.name in WAIST_FRAMES:
            release.require(waist_check(a,b)['rows']>0,'No waist matrices')
        print('Native waist',waist_check(a,b))
    if room.name in TRIM:
        print('Native accessory fit',trim_check(a,b))
    if room.name in MATERIAL:
        print('Native frame rows and batches',material_check(a,b))
    if room.name in RING_WORKER:
        print('Native ring worker',ring_check(a,b,24))
    print('Independent player')
    test=run(True,True,room,True)
    compare(release.DEST/'match1798160484936589300',test)
    print('Single live diagnostic')
    trial=run(True,False,room,True)
    report([trial])
    validate_live(room,read(trial,'result')['marks'])


def validate_live(room,marks):
    panel_check(marks[0]['finish'],marks[-1]['finish'],len(marks)-1)
    check(marks[0]['worker'],marks[-1]['worker'],2*(len(marks)-1))
    if room.name in UNFOLD:
        unfold_check(marks[0],marks[-1])
    if room.name in PANEL_STEPS:
        for first,last in zip(marks,marks[1:]):
            check_step(first['finish'],last['finish'])
    if room.name in EARLY_SKIN:
        for first,last in zip(marks,marks[1:]):
            release.require(last['earlySkin']>first['earlySkin'] and last['rays']>first['rays']
                            and last['sleeveJoin']>first['sleeveJoin'],'Missing current phase')
    if room.name in SPLIT_PHASES:
        for first,last in zip(marks,marks[1:]):
            for key in ['waist350','thigh350','material350']:
                release.require(last[key]>first[key],key+' missing')
    if room.name in WAIST:
        for first,last in zip(marks,marks[1:]):
            delta=waist_check(first,last)
            if room.name in CONTACT:
                current_contact(delta)
            if room.name in WAIST_FRAMES:
                release.require(delta["rows"]>0,"No live waist matrices")
        print('Live waist',waist_check(marks[0],marks[-1]))
    if room.name in TRIM:
        for first,last in zip(marks,marks[1:]):
            trim_check(first,last)
        print('Live accessory fit',trim_check(marks[0],marks[-1]))
    if room.name in MATERIAL:
        counts={material_check(first,last) for first,last in zip(marks,marks[1:])}
        release.require(len(counts)==1,'Material count changed')
        print('Current frame rows and batches',counts)
    if room.name in RING_WORKER:
        for first,last in zip(marks,marks[1:]):
            ring_check(first,last,1)
        summary=ring_check(marks[0],marks[-1],len(marks)-1)
        print('Live ring worker',summary)
        if room.name in SWEEP:
            if 'accepted387' in summary:
                release.require(summary['accepted387']>0,'No proven rows')
            else:
                release.require(summary['proved']>0,'All trials used ordered convergence')
    if room.name in CHEST:
        for a,b in zip(marks,marks[1:]):
            release.require(b['chestRemote']==a['chestRemote']+1 and b['chestLocal']==a['chestLocal']
                            and not b['chestStalled'],'Missing current chest projection')
        print('Remote chest steps',len(marks)-1,'mean wait ms',
              (marks[-1]['rayWait']-marks[0]['rayWait'])/(len(marks)-1))
    if room.name in ARM_FRAMES:
        counts={arm_frames(a,b,1) for a,b in zip(marks,marks[1:])}
        release.require(len(counts)==1,'Unexpected sleeve frame count')
        print('Arm frame rows per tick',counts)
    if room.name in ARM_CONTACT:
        print('Arm checks',sum(arm_contact(a,b,2) for a,b in zip(marks,marks[1:])))
    if room.name in RAYS:
        print('Live webbing queries',sum(ray_counts(a,b) for a,b in zip(marks,marks[1:])))
    if room.name in FINAL_NORMALS:
        for a,b in zip(marks,marks[1:]):
            release.require(0<b['normal']['deferred']-a['normal']['deferred']<=45
                            and b['normal']['vertices']>a['normal']['vertices'],'Inactive final normals')
        print('Deferred normal work',{k:round((v-marks[0]['normal'][k])/(len(marks)-1),2)
                                      for k,v in marks[-1]['normal'].items()})
    if room.name in STATIC_FIELDS:
        keys=('reusedBody','reusedChest','reusedPose','saved381')
        for a,b in zip(marks,marks[1:]):
            release.require(all(b[k]>a[k] for k in keys),'Missing field stream reuse')
        print('Mean upload savings per step',{k:round((marks[-1][k]-marks[0][k])/(len(marks)-1),2) for k in keys})
    if room.name in SKIN_BATCH:
        for a,b in zip(marks,marks[1:]):
            skin_check396(a,b)
        print('Live current skin',skin_check396(marks[0],marks[-1]))
    if room.name in PRODUCTS:
        for a,b in zip(marks,marks[1:]):
            products_check(a,b,1)
        totals=products_check(marks[0],marks[-1],len(marks)-1)
        print('Current skin products',totals)
        release.require(totals['vertices']>totals['inverses'],'No shared webbing transforms')
    if room.name in RECOVERY:
        for a,b in zip(marks,marks[1:]):
            recovery_check(a,b,1)
        total=recovery_check(marks[0],marks[-1],len(marks)-1)
        print('Live recovery',total)
        if room.name in PROPOSALS:
            release.require(0<total['parallel']<=total['clear'],'No current parallel recovery')
    if room.name in EARLY_ORNAMENT:
        pairs=set()
        for a,b in zip(marks,marks[1:]):
            d={k:b['ornament'][k]-v for k,v in a['ornament'].items()}
            release.require(d['starts']==d['ends']==1 and min(d['early'],d['late'])>0
                            and d['early']+d['late']==d['total'],'Incomplete accessory split')
            pairs.add((d['early'],d['late']))
        release.require(len(pairs)==1,'Visible ornament count changed')
        print('Early and late vertices',pairs)
    if room.name in THIGH:
        for a,b in zip(marks,marks[1:]):
            thigh_check(a,b,1)
        print('Live thigh per step',thigh_check(marks[0],marks[-1],len(marks)-1))
    if room.name in WALL_HELPERS:
        for a,b in zip(marks,marks[1:]):
            helper398(a,b,True)
        print('Live interiors',helper398(marks[0],marks[-1],True))
    if room.name in DUAL_PANEL:
        for a,b in zip(marks,marks[1:]):
            second_panel(a,b,2,True)
        print('Live second panels',second_panel(marks[0],marks[-1],2*(len(marks)-1),True))
    totals={key:round((marks[-1].get(key,0)-marks[0].get(key,0))/(len(marks)-1),3)
            for key in ('pose','drape','sleeveStart','waist350','thigh350','material350','earlySkin','skirtStart','upload',
                        'earlyOrnaments','sleeveJoin','skirt','attachments','profiles','rays','contacts','render')}
    print('Phase ms per step',totals)
    print('Single sample',live_rate(marks))


def main(room,script,predecessor):
    if '--worker' in sys.argv:
        worker(room,predecessor)
    else:
        try:
            supervise(room,script,2700)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),room.name+' interrupted',0x30)
            raise


if __name__=='__main__':
    main(room,__file__,'measure340.py')
