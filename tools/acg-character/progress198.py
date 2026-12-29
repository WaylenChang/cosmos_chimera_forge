"""Read complete append-only browser records without parsing old frames twice."""
from pathlib import Path
import json,time


class Progress:
    def __init__(self):
        self.offset=self.frames=self.affected=self.hits=self.clips=0
        self.width=self.grain=self.gap=0.
        self.started=time.time()

    def record(self,clip):
        pass

    def update(self,job):
        path=job/'clips.jsonl'
        if path.exists():
            with path.open('rb') as f:
                f.seek(self.offset)
                for line in f:
                    if not line.endswith(b'\n'):break
                    for clip in json.loads(line):
                        self.record(clip)
                        self.clips+=1
                        for row in clip['rows']:
                            self.frames+=1
                            hits=sum(map(len,row['hits']))
                            self.hits+=hits
                            self.affected+=int(hits>0)
                            for low,high,area,folds in row['strain']:
                                self.width=max(self.width,abs(low),abs(high))
                            for rim,length,lo,hi,gap,column in row['panels']:
                                self.grain=max(self.grain,length)
                                self.gap=max(self.gap,gap)
                    self.offset+=len(line)
        eta=''
        if 100<=self.frames<5935:
            remaining=(time.time()-self.started)*(5935/self.frames-1)
            eta=f' · 估計尚需 {remaining/60:.0f} 分鐘'
        return f"""<p>{self.clips} / 159 個動作 · {self.frames:,} / 5,935 個姿勢{eta}</p>
<progress style="width:100%" max="5935" value="{self.frames}"></progress>
<p>穿臂姿勢 {self.affected} · 相交三角形 {self.hits}</p>
<p>目前最大偏差（毫米）　縱向 {self.grain:.3f}　橫向 {self.width:.2f}　內外層配對間距 {self.gap:.6f}</p>"""
