"""Guarded live trial and bounded, full-step action checks. No promotion."""
import json
import math
import statistics

from focus411 import PRIORITY, run as focus
from measure328 import report
from probe411 import run
from stage411 import check, release
from watch407 import publish


def assess(path, data, mode):
    report([path])
    rows=data['marks']
    a,b=rows[0],rows[-1]
    times=sorted(y['now']-x['now'] for x,y in zip(rows,rows[1:]))
    n=len(times)
    duration=(b['now']-a['now'])/1000
    fps=(b['paints']-a['paints'])/duration
    hz=(b['steps']-a['steps'])/duration
    speed=(b['t']-a['t'])/duration
    debt=b['debt']-a['debt']
    release.require(a['steps']>=90 and duration>=20,'Insufficient interval')
    for x,y in zip(rows,rows[1:]):
        for k,units in [('ticks',1),('arms',2 if mode in (409,411) else 0),('legs',int(mode in (410,411)))]:
            release.require(y['gpu'][k]-x['gpu'][k]==units,'Wrong GPU workload '+k)
        release.require(y['gpu']['faces']==84482 and y['gpu']['links']>0 and y['gpu']['mode']==mode,'Body stream drift')
        for k in ('body','parallel'):
            release.require(y[k]==x[k]+1,'Missing body or webbing update '+k)
    ok=fps>=30 and hz>=30 and abs(speed-1)<.003 and debt<=.001
    fields=['strainRetry','rejected','bodyMs','armMs','legMs','joinMs','contact','armRetry','legRetry','finalContactPanels']
    counts={k:(b['gpu'].get(k,0)-a['gpu'].get(k,0))/n for k in fields}
    return dict(version=mode,receipt=path.name,count=n,fps=fps,hz=hz,speed=speed,debt=debt,
                start=a['debt'],end=b['debt'],median=statistics.median(times),p95=times[math.ceil(n*.95)-1],
                worst=max(times),perStep=counts,passed=ok)


def summarize(result):
    rows=[]
    for r in result['actions']:
        v=r['new']
        rows.append(f"{r['name']} · {r['count']} 步 · 相交新增 {r['added']}，解除 {r['removed']} · "
                    f"方向警示峰值 {r['old'][2][0]} → {v[2][0]} · 新增警示位置 {r['newFlags']}")
    return rows+[f"{result['folder']} · {result['elapsed']:.1f} s"]


def main():
    rows=[]
    publish('411 · 核對 405 衍生播放器與 326 模型',rows)
    check()
    publish('411 · 深蹲壓力測試 · 逐步檢查',rows)
    result=focus(PRIORITY[:1])
    rows.extend(summarize(result))
    publish('411 · 完整穿戴，攀爬暖機及 1× 實測',rows)
    path,data=run(411,live=True)
    rate=assess(path,data,411)
    print(json.dumps(rate),flush=True)
    rows.append(rate)
    q=rate['perStep']
    rows.append(f"每步等待 {q['joinMs']:.2f} ms · 每步袖子重算 {q['armRetry']:.2f} / 2 · 裙子重算 {q['legRetry']:.2f} / 1")
    publish('411 · 起身、攀爬、採礦及對照動作，逐步檢查',rows)
    result=focus(PRIORITY[1:])
    rows.extend(summarize(result))
    check()
    publish('411 · 量測完成，保留 326，目視判讀另列',rows,done=True)


if __name__=='__main__':
    main()
