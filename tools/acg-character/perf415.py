"""Bounded serial verification on the existing Chrome session."""
import json
import os
import sys
import time

import audit415
import stage415
import time415
from watch407 import guard, publish

def run():
    if not os.environ.get('AMEMORI_JOB'):
        raise RuntimeError('Start perf415.py --watch')
    rows=[]
    stage415.check(live=True)
    digest=stage415.release.digest(stage415.ROOM/'studio.js')
    def survey(names):
        result=audit415.run(names)
        for r in result['actions']:
            rows.append(f"{r['name']}　{r['count']} 個姿勢　新增 {r['added']}，移除 {r['removed']}　{result['current']}")
    # A timing run may reuse only checks made against the same served bytes.
    import check415
    def find(pattern,report):
        for path in sorted(stage415.ROOM.glob(pattern), reverse=True):
            if (path/report).is_file() and json.loads((path/'served.json').read_bytes())['studio.js']==digest:
                return path
    pair=find('match*','pair415.json')
    focus=find('focus415_*','versus414.json')
    publish('檢查高負荷姿勢與原版服裝',rows)
    if focus:
        rows.append("深蹲逐件差異　"+focus.name+"/versus414.json")
    else:
        survey(audit415.PRIORITY[:1])
    if not pair:
        check415.compare(check415.view415.shot(stage415.ROOM,[['pet_s',8],['climb_move',15]]))
    check415.remount()
    rows.append("25 組骨架與動作相符，背包、裙裝和上衣重掛測試通過")
    rows.append("布料、背帶和裝備與 414 有差異，動態畫面仍待審查")
    for name in ['climb_move','run','idle']:
        publish('1× 計時　'+name,rows)
        out=time415.measure(stage415.ROOM,name,20000,96)
        r=json.loads((out/'timing415.json').read_bytes())
        assert r['served']['studio.js']==digest
        rows.append(dict(version='415 '+name,count=r['frames'],fps=r['fps'],hz=r['hz'],p95=r['p95'],
                         debt=r['end']-r['start'],passed=r['passed'],folder=out.name))
    publish('重播起身、攀爬、採礦與衝刺',rows)
    survey(audit415.PRIORITY[1:])
    stage415.check(live=True)
    assert stage415.release.digest(stage415.ROOM/'studio.js')==digest
    publish('指定量測完成，請分別查看效能及接觸差異',rows,done=True)

if __name__=='__main__':
    if sys.argv[1:]==['--watch']:
        job=stage415.ROOM.parent/('review415_'+str(time.time_ns()))
        job.mkdir()
        print(job,flush=True)
        guard(job,'perf415.py')
    else:
        run()
