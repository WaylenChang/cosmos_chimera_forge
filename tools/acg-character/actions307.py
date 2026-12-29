"""Summarize whole motions from the active append-only surveys without driving Chrome."""
import ctypes,os,sys,time,traceback,psutil
from html import escape
from progress198 import Progress
from survey294 import readings
from cloth307 import room

target=room/'actions.html'
names={'chr_atk_axe_1h_dash':'單手斧衝刺','chr_atk_axe_1h_front':'單手斧正劈','chr_atk_axe_1h_sweep':'單手斧橫掃',
       'chr_atk_axe_hammer_2h_dash':'雙手斧錘衝刺','chr_atk_axe_hammer_2h_front':'雙手斧錘正劈','chr_atk_axe_hammer_2h_sweep':'雙手斧錘橫掃'}

class Archive(Progress):
    def __init__(self,v):
        super().__init__()
        self.v=v
        self.job=room.parent/f'rain82cloth{v}'/f'survey{v}'
        self.items={}
        self.started=(self.job/'supervisor.pid').stat().st_mtime

    def record(self,c):
        rows=c['rows']
        assert c['id'] not in self.items and rows[0]['t']==0 and abs(rows[-1]['t']-c['duration'])<1e-7
        assert all(0<b['t']-a['t']<=1/30+1e-7 for a,b in zip(rows,rows[1:]))
        values=[x for r in rows for _,x in readings(r)]
        flags=[sum(x[k] for x in values) for k in (4,5)]+[sum(len(g) for r in rows for g in r['hits'])]
        maxima=[max(x[k] for x in values) for k in (0,1,2,3)]
        self.items[c['id']]=(c['name'],len(rows),flags,maxima)

    def render(self):
        self.update(self.job)
        terminal=(self.job/'complete.json').exists() or (self.job/'failure.txt').exists()
        if terminal:self.update(self.job)
        heartbeat=(self.job/'status.html').stat().st_mtime
        state='量測完成' if (self.job/'complete.json').exists() else '中斷' if terminal else '量測中'
        if not terminal and (time.time()-heartbeat>120 or not psutil.pid_exists(int((self.job/'supervisor.pid').read_text()))):
            state='監督程序無回應'
            terminal=True
        count=sum(not any(x[2]) for x in self.items.values())
        stamp=time.strftime('%H:%M:%S',time.localtime(heartbeat))
        latest=time.strftime('%H:%M:%S',time.localtime((self.job/'clips.jsonl').stat().st_mtime))
        out=[f'<h2>{self.v} 版　{state}　{self.clips} / 159 個動作　{self.frames:,} / 5,935 個姿勢</h2>',
             f'<progress value="{self.frames}" max="5935"></progress><p>三項皆零 <b>{count}</b>　最近寫入 {latest}　監督更新 {stamp}　<a href="../rain82cloth{self.v}/survey{self.v}/status.html">詳細狀態</a></p>',
             '<table><tr><th>動作（最新在上）</th><th>姿勢數</th><th>翻面</th><th>對折</th><th>袖穿臂</th><th>外層長</th><th>內襯長</th><th>外層寬</th><th>內襯寬</th></tr>']
        for key,n,flags,maxima in reversed(self.items.values()):
            label=names.get(key,'')
            cells=''.join(f'<td class="{"warn" if x else "ok"}">{x}</td>' for x in flags)
            cells+=''.join(f'<td>{x:.4f}</td>' if i==0 else f'<td>{x:.2f}</td>' for i,x in enumerate(maxima))
            out.append(f'<tr><td>{label} <small>{escape(key)}</small></td><td>{n}</td>{cells}</tr>')
        return ''.join(out)+'</table>',terminal

def main():
    surveys=[Archive(307),Archive(294)]
    while True:
        parts=[s.render() for s in surveys]
        done=all(x[1] for x in parts)
        refresh='' if done else '<meta http-equiv="refresh" content="15">'
        page=f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{refresh}<title>雨森 · 逐動作量測</title>
<style>body{{max-width:1240px;margin:36px auto;padding:0 20px;background:#101b2a;color:#e5ecf5;font:16px/1.55 system-ui}}progress,table{{width:100%;accent-color:#5fcac0}}table{{font-variant-numeric:tabular-nums;border-collapse:collapse}}th,td{{text-align:right;padding:8px;border-bottom:1px solid #31445d}}th{{background:#24384e;position:sticky;top:0}}td:first-child,th:first-child{{text-align:left}}small{{color:#bacbdd}}a,.ok,b{{color:#77e3cb}}.warn{{color:#ffb46a}}</style>
<h1>雨森 · 逐動作量測</h1><p>每個動作從起點算到結束才列入。三項皆零指裙裝翻面、內外層對折及袖子穿臂的累計三角面數都是零。仍需檢查拉伸、腿部接觸和連續畫面，才能驗收。</p>
<p>長、寬欄為裙裝及垂掛布片的最大絕對誤差（毫米）。每 15 秒更新，兩版分開計算。<a href="lower289/index.html">固定姿勢對照</a></p>"""
        tmp=target.with_suffix('.tmp')
        tmp.write_text(page+''.join(x[0] for x in parts)+'</html>',encoding='utf8')
        tmp.replace(target)
        if done or '--once' in sys.argv:return
        time.sleep(15)

if __name__=='__main__':
    try:main()
    except Exception:
        (room/'actions-error.txt').write_text(traceback.format_exc(),encoding='utf8')
        if '--once' not in sys.argv:ctypes.windll.user32.MessageBoxW(None,str(room/'actions-error.txt'),'Amemori report stopped',0x10010)
        raise
