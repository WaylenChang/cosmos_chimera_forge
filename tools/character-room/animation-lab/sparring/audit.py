"""Audit published clips without changing any lab picks, ranges or estimates."""
from rig import *
from PIL import Image,ImageDraw
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
cache=ROOT/'.local/pose-lab'
src=json.loads((HERE.parent/'sources.json').read_bytes())
EXTRA='takeGuard takeJump soloArc takeBoom takeCatch takeTrap takePort soloHip soloBow soloSmg soloBlast soloShot takeSweep takeBolt takeFrost takeSprint soloStaff soloFan takeShard'.split()
def window(ts,flags):
    best=(0,0,0);start=0
    for i,flag in enumerate(flags):
        if not flag:start=i+1
        elif i-start+1>best[0]:best=(i-start+1,ts[start],ts[i])
    return best
def test(k):
    s=src[k];p=cache/(k+'.json')
    o=json.loads(p.read_bytes());frames=o['frames'];layers=o.get('pose3d',{}).get('layers',{})
    ts=[j[0] for j in frames];n=len(ts)
    scores={}
    for name,l in layers.items():
        if name not in 'ABCDEF' or len(l)!=n:continue
        ok=[]
        for j,r in enumerate(l):
            # Reject missing landmarks. Require hips, wrists, knees, ankles and head in this estimator.
            required=sum(1<<i for i in (0,1,2,3,4,5,6,10,11,12,13,14,15,16))
            good=bool(r and r[0] and r[1]&required==required)
            if good and j and l[j-1] and l[j-1][0]:
                a,b=(np.array(row[2]).reshape(17,3) for row in [r,l[j-1]])
                if np.max(np.linalg.norm(a-b,axis=1))>.38:good=False
            ok.append(good)
        scores[name]=window(ts,ok)
    best=max(scores,key=lambda name:scores[name][0],default='-')
    border=0;missing=0;vis=[]
    for t,pose in frames:
        if len(pose)!=15:missing+=1;vis.append(False);continue
        a=np.asarray(pose)
        edge=bool(np.any((a[:13,:2]<.015)|(a[:13,:2]>.985)))
        border+=int(edge)
        vis.append(not edge and bool((a[:13,2]>.35).all()))
    result=dict(key=k,title=s[0],source=s[1],coverage=s[3],duration=s[4],samples=n,
        hashOK=sha(cache/(k+'.mp4'))==o.get('sha256'),missing=missing,border=border,visible=window(ts,vis),
        best=best,runs=scores,prior=s[6].get('note','') if len(s)>6 else '')
    return result
def strip(k):
    path=cache/(k+'.mp4');w,h=140,82
    rate=max(.4,min(12,10/src[k][4]))
    b=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),'-vf',
       f'fps={rate},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2','-frames:v','12','-pix_fmt','rgb24','-f','rawvideo','-'])
    a=np.frombuffer(b,'u1').reshape(-1,h,w,3)
    tile=Image.new('RGB',(w*4+58,h+2),'#0c141c')
    draw=ImageDraw.Draw(tile);draw.text((3,h//2-5),k,fill='white')
    for j,t in enumerate([.04,.36,.64,.96]):
        tile.paste(Image.fromarray(a[round(t*(len(a)-1))]),(58+j*w,0))
    return tile
def main():
    records=[test(k) for k in src]
    weak=[k for k,v in src.items() if v[3]<80 or k in EXTRA or len(next(r for r in records if r['key']==k)['runs'])>1]
    print('checked',len(records),'review',len(weak),'hash',sum(r['hashOK'] for r in records),flush=True)
    (OUT/'screen.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
    with ThreadPoolExecutor(4) as pool:
        for i in range(0,len(weak),24):
            sheet=Image.new('RGB',(1236,1008))
            for n,tile in enumerate(pool.map(strip,weak[i:i+24])):
                sheet.paste(tile,(n%2*618,n//2*84))
            sheet.save(OUT/f'weak{i//24}.jpg',quality=90)
            print('screen',i//24,flush=True)
if __name__=='__main__':main()

