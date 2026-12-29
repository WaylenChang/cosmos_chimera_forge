"""Compare the selected 486 frame hashes and inspect silent crops in memory."""
from pathlib import Path
import subprocess
import hashlib
import json
import re,csv

from itertools import chain

P=Path(__file__).resolve().parents[2]/'Art/_incoming'
OLD=json.loads((P/'motion486/landmarks.json').read_bytes())
OUT=P/'motion733'
# Rectangles are native pixels, top-left origin. Unlabelled context is excluded.
ROIS={92:(245,470,315,420),33:(365,195,270,285),105:(275,477,300,345)}
BLOCKS={92:[(3,10),(24,27),(41,44),(56,59),(69,72),(79,82),(95,98)],
        33:[(14,19),(22,35)],105:[(46,49),(54,57),(69,72),(76,89),(99,102),(111,114)]}


def study(n):
    key='video_'+str(n)
    info=OLD["sources"][key]
    k=next(k for k,v in OLD["events"].items() if v[0]['source']==key)
    ids=sorted(set(info["frames"])|set(chain.from_iterable(range(a,b+1)for a,b in BLOCKS[n])))
    sel='select='+'+'.join(f'eq(n\\,{f})'for f in ids)
    task=subprocess.run(['ffmpeg','-nostdin','-v','info','-threads','2','-discard:a','all','-i',info['url'],
                         '-map','0:v:0','-an','-vf',sel+',showinfo','-fps_mode','passthrough','-frames:v',str(len(ids)),
                         '-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True,timeout=45)
    if task.returncode:raise RuntimeError(task.stderr[-480:].decode(errors="replace"))
    pts=[float(t)for t in re.findall(rb"\bpts_time:([0-9.eE+-]+)",task.stderr)][:len(ids)]
    w,h=info["resolution"]
    step=w*h*3
    assert len(task.stdout)==step*len(ids) and len(pts)==len(ids)
    times=dict(zip(ids,pts))
    raw=memoryview(task.stdout)
    frames={v:raw[i*step:(i+1)*step]for i,v in enumerate(ids)}
    check=hashlib.sha256()
    for f in info["frames"]:
        check.update(frames[f])
        assert abs(times[f]-info["pts"][str(f)])<1e-6
    assert check.hexdigest()==info["sample_rgb_sha256"]
    return k,info,times,frames

from motion733_rows import WINDOWS
from collections import Counter
import numpy as np

NAMES="head thorax belt A_shoulder A_elbow A_wrist B_shoulder B_elbow B_wrist screen_left_knee screen_left_ankle screen_right_knee screen_right_ankle".split()
TARGETS={92:"Opponent above and to screen right in preparation. Sword rises, crosses above head, then falls in front. The bright contact cue at 81 does not locate the target in depth.",
33:"No exposed target. Blade extends to screen left through 28, crosses in a blur at 29, extends right at 30-31 then lowers.",
105:"Opponent ahead in the high part of the rear view. Hammer extends right then crosses to screen left around 83-85. Flash already present by 76. No claim that 88 is impact."}

def export():
    OUT.mkdir(exist_ok=True)
    rows=[];proof={}
    for n in (92,33,105):
        k,info,times,frames=study(n)
        old=OLD["events"][k][0]
        block=[]
        for src,(x,y),phase,side_a,side_b,limit,points in WINDOWS:
            if src!=n:continue
            for row in points.strip().splitlines():
                key,*vals=row.split()
                assert len(vals)==len(NAMES),(key,vals)
                f=int(key)
                def coord(v):
                    if v=="-":return ""
                    u,w=map(int,v.split("/"))
                    return f"{x+u}/{y+w}"
                p=dict(zip(NAMES,map(coord,vals)))
                if n==105 and f in (83,84):phase_now="head crosses torso, arm identity uncertain"
                elif n==105 and f>=111:phase_now="return to low set"
                else:phase_now=phase
                a=all(p["A_"+j] for j in ["shoulder","elbow","wrist"])
                b=all(p["B_"+j] for j in ["shoulder","elbow","wrist"])
                delta=""
                if f-1 in frames:
                    def pixels(i):
                        W,H=info["resolution"];r,s,w,h=ROIS[n]
                        return np.frombuffer(frames[i],np.uint8).reshape(H,W,3)[s:s+h,r:r+w].astype(float)
                    delta=round(float(np.abs(pixels(f)-pixels(f-1)).mean()),3)
                block.append(dict(clip=k,frame=f,seconds=times[f],phase=phase_now,side_A=side_a,side_B=side_b,
                                  **p,chain_A=int(a),chain_B=int(b),region_uncertainty_px=old["uncertainty_px"],
                                  limits=limit,roi_rgb_mad_prev=delta,rgb_sha256=hashlib.sha256(frames[f]).hexdigest(),
                                  url=info["url"]))
        assert len({r["frame"] for r in block})==len(block)
        assert set(info["frames"])<=set(r["frame"] for r in block)
        proof[k]=dict(id=n,page=old["page"],url=info["url"],resolution=info["resolution"],nominal_fps=info["nominal_fps"],
                      matched_486_frames=info["frames"],matched_486_pts=info["pts"],matched_486_rgb_sha256=info["sample_rgb_sha256"],
                      direction_and_target=TARGETS[n],rows=len(block),roi_for_mad=ROIS[n],
                      chain_A=sum(r['chain_A'] for r in block),chain_B=sum(r['chain_B'] for r in block))
        print(k,len(block),proof[k]["chain_A"],proof[k]["chain_B"],flush=True)
        rows.extend(block)
    with (OUT/"observations.csv").open("w",encoding="utf8",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    (OUT/"sources.json").write_text(json.dumps(proof,indent=2),encoding="utf8")

if __name__=="__main__":export()
