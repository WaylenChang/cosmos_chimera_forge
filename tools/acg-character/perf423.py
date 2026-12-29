"""Serial diagnostics in the existing CDP session, supervised by watch407."""
import os,sys,time,json
from pathlib import Path
import audit416, audit421, trace423, stage423 as stage, probe416
from watch407 import guard,publish
from measure328 import read

def run():
    job=Path(os.environ['AMEMORI_JOB'])
    pin=stage.check()['inputs']['studio.js']
    audit421.stage=stage
    audit421.ROOM=stage.ROOM
    rows=[]
    def receipt(folder):
        assert read(folder,'served')['studio.js']==pin==stage.release.digest(stage.ROOM/'studio.js')
        with (job/'receipts.txt').open('a') as f:
            print(folder.name,file=f)
    for plan in [[('walk',34),('run',34)],[('getup',33),('atk_axe_1h_dash',30),('climb_move',34)]]:
        publish('逐步回放 '+str(plan),rows)
        folder=trace423.capture(stage,plan)
        receipt(folder)
        for name,m in trace423.report(folder).items():
            rows.append(f"{name}　袖尖形變 {m['tip'][1]:.2f} mm/步　袖根距離 {max(m['gapMaxMm']):.5f} mm　反折 {m['reverse']}")
    for names in [('walk','run'),('getup','atk_axe_1h_dash'),('climb_move',)]:
        publish('接觸檢查 '+str(names),rows)
        folder=probe416.evaluate({'chr_'+n:None for n in names},stage,False)
        receipt(folder)
        clips=read(folder,'result')
        assert {c['name'] for c in clips}=={'chr_'+n for n in names}
        refs={}
        for k in audit421.CONTROLS:
            refs.update({c['name']:c for c in read(stage.base.ROOM/k,'result')})
        result=audit416.paths(clips,folder,refs)
        (folder/'summary423.json').write_text(json.dumps(result,indent=2))
        for name,m in result.items():
            rows.append(f"{name}　{m['poses']} 姿勢　袖臂 {m['arm']}　裙腿 {m['leg']}　袖面警示 {m['wall']}　長度誤差 {m['sleeveLength']:.1f} mm")
    for name in ['walk','run','getup','atk_axe_1h_dash','climb_move']:
        publish('1× 即時 '+name,rows)
        folder=audit421.time415.measure(stage.ROOM,name,20000,96,insets=True)
        receipt(folder)
        m=read(folder,'timing415')
        rows.append(dict(version=name,count=m['frames'],fps=m['fps'],hz=m['hz'],p95=m['p95'],debt=m['end']-m['start'],passed=m['passed'],folder=folder.name))
    stage.check()
    if any(isinstance(r,dict) and not r['passed'] for r in rows):
        publish('即時效能未達標',rows)
        raise RuntimeError('Review live playback intervals')
    publish('量測完成，碰撞與畫面另行驗收',rows,done=True)

if __name__=='__main__':
    if '--watch' in sys.argv:
        job=stage.ROOM.parent/('review423_'+str(time.time_ns()))
        job.mkdir()
        guard(job,'perf423.py')
    else:
        run()
