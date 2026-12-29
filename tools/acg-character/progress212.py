"""Report completed motions from the same append-only survey stream."""
from progress198 import Progress
from html import escape
import json


class MotionProgress(Progress):
    def __init__(self):
        super().__init__()
        self.motions={}
        self.assemblies={}

    def record(self,clip):
        if clip['id'] in self.motions:
            raise ValueError('Repeated action '+clip['id'])
        rows=clip['rows']
        for i,row in enumerate(rows):
            for key,values in row.get('assemblies',{}).items():
                peaks=self.assemblies.setdefault(key,[(0,'',0)]*4)
                for j,v in enumerate(values):
                    if v>peaks[j][0]:peaks[j]=(v,clip['name'],i)
        hits=sum(any(r['hits']) for r in rows)
        width=max((max(abs(lo),abs(hi)),i) for i,r in enumerate(rows) for lo,hi,_,_ in r['strain'])
        walls=[v for r in rows for v in r['walls']]
        self.motions[clip['id']]=(clip['name'],len(rows),hits,width,
                                   sum(v['thin'] for v in walls),sum(v['opposed'] for v in walls))

    def update(self,job):
        header=super().update(job)
        if not self.motions:
            return header
        if self.assemblies:
            header+='<h2>配件網格峰值（毫米）</h2><p>相對於同一姿勢套用配件擺動前的邊長，顯示最大伸長、縮短和頂點位移。模擬長度誤差另列。</p><table><tr><th>組別</th><th>伸長</th><th>縮短</th><th>位移</th><th>模擬長度誤差</th></tr>'
            for key,peaks in sorted(self.assemblies.items()):
                header+='<tr><td>'+escape(key)+'</td>'+''.join(f'<td>{v:.4f}<br><small>{escape(motion)} {i}</small></td>' for v,motion,i in peaks)+'</tr>'
            header+='</table>'
        html=[header,'<h2>已量測動作</h2><p>依最大橫向偏差排列。薄點和內外朝向相反均按三角形逐步累計，步數從 0 起算。</p>',
              '<div style="overflow:auto;max-height:55vh"><table style="width:100%;text-align:right"><thead style="position:sticky;top:0;background:#253849"><tr><th>動作</th><th>姿勢</th><th>穿臂姿勢</th><th>橫向偏差 mm</th><th>發生步數</th><th>薄點</th><th>朝向相反</th></tr></thead><tbody>']
        for name,count,hits,(width,step),thin,opposed in sorted(self.motions.values(),key=lambda r:-r[3][0]):
            color='#ffae92' if hits else '#e8f3fa'
            html.append(f'<tr style="color:{color}"><td style="text-align:left">{escape(name)}</td><td>{count}</td><td>{hits}</td><td>{width:.2f}</td><td>{step}</td><td>{thin}</td><td>{opposed}</td></tr>')
        return ''.join(html)+'</tbody></table></div>'


def verify_archive(job,data):
    source=job/'clips.jsonl'
    duplicate=job/'result.json'
    if not duplicate.is_file() or duplicate.resolve()!=duplicate.absolute():
        raise ValueError('Unexpected survey file')
    with source.open('rb') as lines:
        if any(json.loads(line)!=[clip] for line,clip in zip(lines,data,strict=True)):
            raise ValueError('Survey archive differs')
    duplicate.unlink()
