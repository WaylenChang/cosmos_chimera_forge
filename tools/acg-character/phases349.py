"""Compare whole current-frame paths, accounting for renamed phase boundaries."""
from pathlib import Path
import sys
from measure328 import read,report
from audit332 import live_rate
from measure342 import check_step,unfold_check
from measure339 import panel_check
from measure335 import check
from perf329 import release


def phases(folder):
    data=read(folder,'result')
    marks=data['marks']
    first,last=marks[0],marks[-1]
    steps=len(marks)-1
    rate=live_rate(marks)
    check(first['worker'],last['worker'],2*steps)
    panel_check(first['finish'],last['finish'],steps)
    for a,b in zip(marks,marks[1:]):
        check_step(a['finish'],b['finish'])
    if first.get('unfold'):
        unfold_check(first,last)
    groups={
        'pose and drape':'pose drape',
        'sleeves, waist, chest and rays':'sleeveStart waist350 thigh350 material350 earlySkin skirtStart sleeves upload sleeveJoin profiles join rays',
        'skirt':'skirt',
        'attachments and contacts':'attachments contacts',
        'post and rendering':'post render',
    }
    def mean(key):
        return (last.get(key,0)-first.get(key,0))/steps
    result={name:sum(mean(key) for key in keys.split()) for name,keys in groups.items()}
    wall=(last['now']-first['now'])/steps
    result['unattributed']=wall-sum(result.values())
    result['wall']=wall
    result['of which sleeve wait']=(last['worker']['join']-first['worker']['join'])/steps
    print(folder.parent.name,folder.name,rate)
    print({name:round(ms,2) for name,ms in result.items()})
    return result


if __name__=='__main__':
    paths=[release.BASE/Path(name) for name in sys.argv[1:]]
    release.require(bool(paths),'Provide room/live receipt paths')
    report(paths)
    for path in paths:
        phases(path)
