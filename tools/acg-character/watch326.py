"""Supervise the two independent fixed-step runs and publish comparable screens."""
import ctypes,html,math,traceback
from trial327 import trial,source,folder,port,Path,os,sys,time,json,subprocess
from PIL import Image
catalog=json.loads((source/'pilotCloth326/catalog.json').read_bytes())
def metrics(i,c):
    rows=c['rows']
    assert [c[k] for k in ('id','name','duration')]==catalog[i]
    assert len(rows)==math.ceil(c['duration']*30-1e-7)+1
    values=[]; hits=set(); pieces={}
    for j,r in enumerate(rows):
        assert r['t']==min(j/30,c['duration']) and len(r['pieces'])==45
        for k,h in r['thighs']:
            hits.update((j,k,*z) for z in h)
        for a,h in enumerate(r['hits']):
            hits.update((j,'arm'+str(a),*z) for z in h)
        for k,p in r['pieces'].items():
            assert len(p)==13 and all(math.isfinite(t) for t in p if t is not None)
            pieces[j,k]=p
        ext=r['extension']
        ps=list(r['pieces'].values())
        uniform=j>=2 and abs(r['t']-rows[j-1]['t']-1/30)<1e-6
        values.append([sum(map(len,r['hits'])),sum(len(h) for k,h in r['thighs']),
            sum(z[4]+z[5] for z in ps),max(z[9] for z in ps),max(z[10] for z in ps),
            max(ext[k] for k in ('Over skirt','Apron','ribbon')),ext['Red skirt'],
            max(z[1] for z in r['strain']),max(z[8] for z in ps) if uniform else 0])
    return [max((v,-j) for j,v in enumerate(col)) for col in zip(*values)],hits,pieces
def compare(a,b):
    assert a[2].keys()==b[2].keys()
    diff={}
    for i in (4,5,8,9,10,11,12):
        ds=[(p[i]-a[2][k][i],*k) for k,p in b[2].items() if p[i]!=None]
        if ds:diff[i]=[max(ds),min(ds),sum(d>.001 for d,j,k in ds),sum(d<-.001 for d,j,k in ds)]
    return dict(added=sorted(b[1]-a[1]),removed=sorted(a[1]-b[1]),changes=diff)
if __name__=='__main__' and sys.argv[1]=='pilot':
    m=[metrics(0,json.loads((p/'result.json').read_bytes())[0]) for p in (source/'pilotCloth326',trial/'pilot327')]
    print(m[0][0],m[1][0],compare(*m))
page=folder/'status.html'
def publish(note,rows,terminal=False):
    doc="""<!doctype html><meta charset=utf-8><title>雨森 326 布料回放</title>
    <style>body{background:#101b28;color:#eef4ff;font:16px system-ui;margin:3%}a{color:#8fe3ec}td,th{padding:6px;text-align:right}th{background:#254055;position:sticky;top:0}tr:nth-child(even){background:#192b3c}small{color:#99bdce}progress{width:80%}</style>"""
    if not terminal:doc+='<meta http-equiv=refresh content=12>'
    doc+=f'<h1>雨森　326 原版與 327 試作</h1><p>{html.escape(note)}</p><p>{time.strftime("%F %T")} · 監控 {os.getpid()} · <a href="queue.log">執行紀錄</a></p>'
    doc+='<p>每版 159 個動作，5,935 個排定姿勢。點動作開啟穿戴圖，點差異查看新增與移除的接觸及各指標極值。畫面與連續運動待人工判讀。</p><p>各欄為單幀最大值，小字為步號。袖臂、裙腿為相交紀錄數，翻面含雙壁方向相反。長度以 mm 表示，跳動為裙襬相對固定端位移的二階差分，含角色轉身影響。末端不足一幀不計跳動。紅裙允許橫向伸展。</p>'
    for label,data in rows.items():
        doc+=f'<h2>{label}　{len(data)}/159　{sum(x[1] for x in data):,} 個姿勢</h2><progress max="159" value="{len(data)}"></progress>'
        doc+='<table><tr><th>動作<th>姿勢<th>袖臂<th>裙腿<th>翻面<th>縱伸<th>縱縮<th>外層橫伸<th>紅裙橫伸<th>袖伸<th>跳動<th>比對</tr>'
        for i,n,vals,link,diff in reversed(data):
            doc+=f'<tr><td><a href="{link}">{catalog[i][1]}</a><td>{n}'
            doc+=''.join(f'<td>{v:.3f}<br><small>#{-j}</small>' for v,j in vals)+f'<td>{diff}</tr>'
        doc+='</table>'
    tmp=page.with_suffix('.tmp')
    tmp.write_text(doc,encoding='utf8')
    tmp.replace(page)
def queue():
    rows={};started=time.monotonic()
    for ver,room,script in [('326',source,'cloth326.py'),('327',trial,'trial327.py')]:
        out=room/'all326v1'
        if out.exists():raise FileExistsError(out)
        data=rows[ver]=[]
        start=time.time()
        child=subprocess.Popen([sys.executable,'-B','-u',script,out.name])
        offset=0
        while True:
            code=child.poll()
            if code:raise RuntimeError((ver,code))
            pulse=out/'pulse'
            if time.time()-(pulse.stat().st_mtime if pulse.exists() else start)>480:raise TimeoutError(f'{ver} worker {child.pid} stalled. Inspect descendants.')
            progress=pulse.read_text() if pulse.exists() else '載入中'
            raw=out/'clips.jsonl'
            if raw.exists():
                with raw.open('rb') as f:
                    f.seek(offset)
                    while (line:=f.readline()).endswith(b'\n'):
                        i=len(data)
                        c,=json.loads(line)
                        b=metrics(i,c)
                        with Image.open(out/f'{i}.jpg') as im:
                            im.verify()
                        diff=''
                        if ver=='327':
                            with (source/out.name/'clips.jsonl').open('rb') as src:
                                for _ in range(i+1):ref=src.readline()
                            a=metrics(i,json.loads(ref)[0])
                            d=compare(a,b)
                            (folder/f'{i}.json').write_text(json.dumps(d,indent=2))
                            diff=f'<a href="{i}.json">+{len(d["added"])} −{len(d["removed"])}</a>'
                        data.append((i,len(c['rows']),b[0],f'../{room.name}/{out.name}/{i}.jpg',diff))
                        offset=f.tell()
            publish(f'{ver} · {progress} · worker {child.pid} · {time.monotonic()-started:.0f} s',rows)
            if code==0:break
            time.sleep(5)
        assert len(data)==159 and sum(v[1] for v in data)==5935
        for key in ('mount.json','catalog.json'):
            assert (out/key).read_bytes()==(source/'pilotCloth326'/key).read_bytes()
    publish(f'兩版量測完成 · {time.monotonic()-started:.0f} s · 尚待目視確認，未採用',rows,True)
def guard():
    folder.mkdir()
    alert=ctypes.windll.user32.MessageBoxW
    publish('啟動中',{})
    with (folder/'queue.log').open('x') as log:
        child=subprocess.Popen([sys.executable,'-B','-u',__file__,'queue'],stdout=log,stderr=subprocess.STDOUT)
        (folder/'alarm.txt').write_text(f'Windows MessageBoxW ready. guard {os.getpid()} queue {child.pid}')
        try:
            while child.poll() is None:
                if time.time()-page.stat().st_mtime>120:raise TimeoutError('No monitor heartbeat')
                time.sleep(6)
            if child.returncode:raise RuntimeError('Queue stopped')
        except BaseException:
            msg=traceback.format_exc()
            (folder/'failed.txt').write_text(msg)
            publish(msg,{},True)
            alert(None,msg[-450:]+' See review326cloth/queue.log','Amemori 326 interrupted',0x10010)
            raise
if __name__=='__main__':
    if sys.argv[1]=='guard':guard()
    if sys.argv[1]=='queue':queue()
