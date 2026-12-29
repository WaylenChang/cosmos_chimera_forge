"""Verify the mounted model and detailed path lengths for the wardrobe sweep."""
from cloth294 import room,digest,ROOT
from survey242 import probe as previous,runner
from probe214 import change
from pathlib import Path
from progress242 import MountedProgress
from html import escape
import gzip,json,math
player='261e703366afa68b540da708c6b3f3d8155f279376b15e3e973e8612ffc83473'


def inputs(room=room,player=player):
    h=json.loads(gzip.decompress((room/'lower289/chr_run/walls.json.gz').read_bytes()))
    assert h['summary']==[0,1,5]
    assert h['served']['studio.js']==player==digest(room/'studio.js')
    assert h['served']['amemori_sumiha-astra_fit.glb']==digest(room/'amemori_sumiha.glb')
    return {'served.json':h['served'],'mount.json':json.loads((ROOT/'rain82cloth283/challenge/mount.json').read_bytes())}


def probe():
    marker=' for(const [id,c] of clips.slice(first,last)){'
    code=change(previous(),marker,Path(__file__).with_name('waistSurvey294.js').read_text()+marker)
    return change(code,'bottoms:bottomMetrics(bottoms)','bottoms:bottomMetrics(bottoms),waist:waist294(bottoms)')


def verify(stage=False,room=room,player=player,port=19094):
    inputs(room,player)
    target=runner().replace('19042/',f'{port}/')
    assert f'{port}/' in target
    for name,text in [('coverage.cjs',target),('coverage.js',probe())]:
        if stage:(room/name).write_bytes(text.encode())
        assert (room/name).read_text()==text


def readings(row):
    values=row['waist']
    if set(values)!={k for k in row['bottoms'] if not k.startswith('Waist_sling')}:
        raise ValueError('Missing lower layer')
    for k,r in values.items():
        if len(r)!=7 or any(not math.isfinite(x) or x<0 for x in r):
            raise ValueError('Invalid detailed waist measurement')
        if abs(r[0]-row['bottoms'][k][0])>1e-6 or r[6]!=row['bottoms'][k][2]:
            raise ValueError('Inconsistent material count or warp')
        yield k,r


class WaistProgress(MountedProgress):
    def __init__(self):
        super().__init__()
        self.waist={}

    def record(self,clip):
        super().record(clip)
        for i,row in enumerate(clip['rows']):
            for k,r in readings(row):
                for name,x in zip(['外層布長 mm','內襯布長 mm','外層布寬 mm','內襯布寬 mm','內襯反向面數','內外面對折數'],r):
                    if name not in self.waist or x>self.waist[name][0]:
                        self.waist[name]=(x,k,clip['name'],i)

    def update(self,job):
        page=super().update(job)
        if not self.waist:return page
        rows=['<h2>裙裝與垂掛布片</h2><table><tr><th>最大誤差或面數</th><th>數值</th><th>部件</th><th>動作與步數</th></tr>']
        for key,(x,part,clip,i) in self.waist.items():
            rows.append(f'<tr><td>{key}</td><td>{x:.4f}</td><td>{escape(part)}</td><td>{escape(clip)} · {i}</td></tr>')
        return page+''.join(rows)+'</table>'

if __name__=='__main__':verify(True)
