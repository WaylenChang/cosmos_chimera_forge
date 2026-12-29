"""Independent 746 designs for 428. The driving source samples are listed in inputs.json."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import csv,json,sys
from hashlib import sha256
from unittest.mock import patch
from scipy.interpolate import CubicSpline
import numpy as np
import motion610_body as body
from motion429_hands import BASE,SRC,MODEL,read
import motion712_melee as solver
import motion746_prop as prop
from motion746_prop import FRONT as F,SWEEP as S,IDLE as I,BLOCK as B,EVENT
from motion746_arm import arms
OUT=BASE/'motion746'/'wide'
def design():
    refs={}
    for k in EVENT:
        name='motion583' if k==B else 'motion486'
        doc=json.loads((BASE/name/'landmarks.json').read_bytes())
        series=doc['events'][k][0]
        game=doc['catalog'][k]['game']
        assert game['hand']=='both' and not game['root_motion']
        if k in (S,F):assert game['events'][0]['frame']==EVENT[k]
        else:assert not game['events']
        refs[k]=dict(file=name+'/landmarks.json',url=series['url'],poses={q['frame']:{b:z['xy'] for b,z in q['points'].items() if z and 'xy' in z}for q in series['observations']},keys=game['frames'])
    with open(BASE/'motion733/observations.csv',encoding='utf-8-sig') as f:
        tracks={int(r['frame']):{k:list(map(int,r[k].split('/')))for k in ('A_shoulder','A_elbow','A_wrist','belt')} for r in csv.DictReader(f) if r['clip']==S and r['chain_A']=='1' and r['url']==refs[S]['url']}
    refs[S]['new_motion733']=tracks
    a,b,c=[refs[k]['poses']for k in (F,I,B)]
    fall=(a[65]['near_wrist'][1]-a[57]['near_wrist'][1])*.00063
    sink=(a[65]['pelvis'][1]-a[57]['pelvis'][1])*.00066
    roll=(tracks[72]['A_wrist'][0]-tracks[83]['A_wrist'][0])*.00112
    load=(tracks[46]['belt'][1]-tracks[72]['belt'][1])*.00065
    hold=np.mean([x['right_wrist'][1]-x['right_elbow'][1] for x in b.values()])
    low=np.degrees(np.arctan2(*(np.array(b[9]['tool_end'])-b[9]['grip_area'])[::-1]))
    rise=(c[14]['right_elbow'][1]-c[29]['right_elbow'][1])*.00185
    down=(c[29]['pelvis'][1]-c[14]['pelvis'][1])*.0024
    # World X is actor left. Load the right side, set the front hand under the head.
    ready=[-.094,1.00-.001*hold,.315,-35,-93-low,-24,-17,12,.796,-.008,-.009,6,3]
    raised=[-.05,1.096,.319,-24,-33,-27,-16,9,.81,-.005,-.006,3,4]
    key={
      F:{0:ready,4:[-.117,1.135,.29,-35,-42,-25,-25,10,.782,-.02,-.021,2,6],
        8:[-.052,1.435,.286,-12,22,-11,-18,4,.812,-.02,-.019,-2,20],
        11:[-.021,1.504,.303,-3,27,-6,-8,3,.823,-.01,-.01,-3,23],
        13:[-.016,1.413,.359,2,-4,-2,-1,10,.808,.005,0,4,17],
        16:[.009,1.141-fall,.43,3,-80,1,9,26,.81-sink,.027,.019,13,11],
        18.5:[.018,.887,.394,7,-107,4,14,33,.742,.025,.026,17,1],
        21:[.016,.899,.366,8,-104,5,13,32,.751,.023,.021,17,2],
        26:[-.043,1.053,.343,-9,-67,-14,-4,18,.787,.004,.006,8,6],
        30:[-.081,1.013,.315,-30,-60,-21,-15,12,.805,-.004,-.004,5,3],33:ready},
      S:{0:ready,5:[-.124,1.02,.3,-43,-73,-23,-24,12,.78,-.015,-.017,6,3],
        10:[-roll,1.077,.272,-53,-78,-24,-36,15,.78+load,-.017,-.033,5,4],
        13:[-.141,1.058,.304,-49,-83,-17,-33,17,.797,-.009,-.03,6,5],
        16:[-.069,1.026,.367,-22,-87,-6,-13,20,.778,.007,-.015,8,6],
        18:[.009,1.036,.389,1,-86,0,6,19,.775,.019,.011,9,6],
        22:[roll,1.129,.315,45,-77,18,36,12,.794,.009,.036,5,5],
        25:[.143,1.166,.302,41,-66,19,35,11,.805,.003,.029,3,5],
        30:[.011,1.119,.343,0,-41,-6,4,11,.807,-.002,.005,3,5],35:ready},
      I:{0:ready,14:[-.09,ready[1]+.008,.316,-34,-93-low+.8,-23,-16,11,.799,-.007,-.006,5,3.7],
         32:[-.085,ready[1]-.006,.314,-34,-93-low-.4,-23,-16,12,.793,-.005,-.004,6,2.8],
         47:[-.092,ready[1]+.004,.315,-35,-93-low+.6,-24,-17,11.5,.797,-.008,-.008,5,3.5],59:ready},
      B:{0:raised,5:[-.054,1.12,.329,-23,-28,-32,-16,10,.802,-.007,-.009,3,5],
         10:[-.012,1.132+rise,.361,-11,-23,-39,-10,13,.79,.005,-.011,5,8],
         13:[.032,1.19+rise,.392,1,-15,-31,-3,13,.786,.013,.009,5,10],
         15:[.06,1.159+rise,.367,5,-14,-32,6,16,.785-down,-.004,.025,7,9],
         18:[.064,1.152+rise,.332,7,-14,-34,7,17,.778-down,-.012,.032,8,8],
         22:[.045,1.178+rise,.366,4,-12,-35,3,14,.77,.004,.018,5,10],
         28:[-.025,1.151,.34,-12,-20,-31,-9,10,.79,.001,-.001,4,6],33:raised}}
    for k,v in key.items():assert max(v)+1==refs[k]['keys']
    (OUT/'inputs.json').write_text(json.dumps(refs,indent=1))
    return key

def study(k):
    v=body.KEY[k]
    return CubicSpline(list(v),list(v.values()),bc_type='clamped')(np.arange(4*max(v)+1)/4)

support=body.support
def feet(k,f,s,*args):
    if k in (I,B):
        return support(k,0*f,s,*args)
    if k==F and s==-1:
        f=np.interp(f,[0,4,11,14,17,33],[0,4,14,19,30,33])
    return support(k,f,s,*args)

def main():
    (OUT/'body').mkdir(parents=True,exist_ok=True)
    clips=tuple(EVENT)
    with patch.multiple(body,OUT=OUT/'body',KEY=design(),CLIPS=clips,EVENT=EVENT,
                        prop=prop,arms=arms,FRONT=F,SWEEP=S,study=study,support=feet):
        if 'check' in sys.argv:
            import motion742_check as check
            with patch.multiple(check,OUT=OUT,prop=prop):check.run(clips)
            return
        raw,d,a=read(SRC/'amemori_sumiha.glb')
        assert sha256(raw).hexdigest()==MODEL
        # Distinct stances need independent start/end elbow solutions.
        for k in clips:
            if len(sys.argv)==1 or k in sys.argv:
                with patch.object(body,'CLIPS',(k,)):body.solve(d,a,solver.elbow_cost)
        solver.measure(d,a)
if __name__=='__main__':main()
