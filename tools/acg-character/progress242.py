"""Keep per-clip strap extrema alongside the garment and contact history."""
from progress212 import MotionProgress
from html import escape


class MountedProgress(MotionProgress):
    def __init__(self):
        super().__init__()
        self.bands={}
        self.shifts=[0,0]

    def record(self,clip):
        super().record(clip)
        for i,row in enumerate(clip['rows']):
            for side,x in enumerate(row['webbing']['shifts']):
                self.shifts[side]=max(self.shifts[side],x)
            for name,(lo,hi,step) in row['webbing']['readings'].items():
                band=self.bands.setdefault(name,[lo,hi,-1,'',0])
                band[0]=min(lo,band[0])
                band[1]=max(hi,band[1])
                if step>band[2]:
                    band[2:]=step,clip['name'],i

    def update(self,job):
        page=super().update(job)
        if not self.bands:return page
        rows=['<h2>肩帶與肩墊</h2>',f'<p>右、左肩帶受力位移峰值 {self.shifts[0]:.3f}、{self.shifts[1]:.3f} 毫米。內外層間距取兩側邊緣與中央，單步位移以胸口為基準。</p>',
              '<table><tr><th>部件</th><th>間距範圍 mm</th><th>單步峰值 mm</th><th>動作與步數</th></tr>']
        for key,(lo,hi,step,clip,i) in sorted(self.bands.items()):
            rows.append(f'<tr><td>{escape(key)}</td><td>{lo:.3f}–{hi:.3f}</td><td>{step:.3f}</td><td>{escape(clip)} · {i}</td></tr>')
        return page+''.join(rows)+'</table>'
