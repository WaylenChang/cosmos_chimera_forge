"""Screen-space observations -> one measured 428 body. No animation samplers."""
import json, numpy as np
from motion785_stage import OUT as parent, STAGE, m
from motion431_legs import profile
from motion429_hands import rig
from motion495_prop import palm,shape
import motion607_prop as dual
import motion757_prop as hammer
OUT=parent.with_name("motion787")
# Coordinates relative to the review crop. Far-side joints and depth stay unknown.
# head, belt, near shoulder, elbow, cuff, knee, ankle, tool end. Anonymous visible limbs.
SCREEN={
'sword':([110,206],'rear oblique, upper centre then left, torso of wyvern',{
2:[106,107,94,161,105,132,111,149,130,155,120,187,113,208,218,181],
13:[98,108,98,162,100,127,116,149,135,148,126,185,114,218,None,None],
20:[83,109,97,160,90,130,101,148,None,None,128,185,114,217,4,182],
27:[82,96,92,135,83,108,None,None,None,None,125,154,129,185,None,None],
34:[87,83,106,125,86,97,None,None,82,58,124,115,148,137,15,22],
38:[86,117,112,145,84,122,73,103,80,83,89,173,86,213,None,None],
49:[76,173,101,159,79,168,None,None,None,None,71,190,66,218,None,None]}),
'slam':([170,100],'profile, head to screen right',{
38:[138,141,150,181,157,143,171,132,175,111,128,208,None,None,193,100],
46:[132,124,147,170,139,135,146,115,135,99,131,200,None,None,48,47],
52:[141,121,149,165,144,132,147,110,132,92,182,166,215,151,40,93],
57:[135,105,142,155,136,119,144,91,124,77,178,164,209,175,74,46],
60:[147,136,140,163,149,143,None,None,176,103,176,180,203,206,194,43],
62:[134,137,137,183,149,152,170,150,184,128,183,194,172,222,None,None],
67:[105,129,133,192,123,146,146,155,151,142,177,199,172,224,167,106]}),
'sweep':([100,204],'rear, creature above centre',{
28:[119,92,108,146,113,107,124,127,147,131,88,179,90,208,188,140],
34:[120,84,113,143,119,106,None,None,131,118,None,None,94,205,119,149],
38:[116,97,108,149,102,111,None,None,None,None,89,176,90,211,191,142],
43:[109,92,101,148,110,110,127,129,117,141,83,178,80,213,66,135]}),
'dual':([446,364],'high rear, head of monster above and slightly right',{
1:[104,75,109,132,72,80,51,100,54,121,None,None,None,None,None,None],
6:[125,52,115,127,102,69,80,77,62,86,88,157,None,None,6,126],
9:[97,51,108,119,117,67,135,60,153,41,None,None,None,None,205,32],
14:[97,90,104,144,75,95,68,114,None,None,None,None,None,None,None,None],
19:[91,93,115,158,78,109,None,None,100,144,None,None,None,None,89,194],
24:[146,70,114,143,127,101,109,116,106,143,None,None,None,None,173,155],
28:[145,76,115,144,127,100,108,118,94,139,None,None,None,None,41,144],
34:[95,75,110,145,76,81,58,97,33,102,None,None,None,None,None,None]}),
'guard':([180,100],'rear, approaching centre, guard crosses torso',{
5:[148,124,143,171,132,134,None,None,None,None,None,None,None,None,112,194],
18:[151,123,149,175,164,135,172,130,177,121,None,None,None,None,85,199],
26:[142,121,148,180,162,135,171,135,181,115,None,None,None,None,76,190],
38:[143,108,151,179,167,125,180,121,195,105,None,None,None,None,67,200]})}
def bind():
 _,doc,a=m.read(STAGE/m.MODEL)
 B=profile(doc,a)
 _,inv,_=rig(doc,a)
 desc=json.loads((OUT.parent/'motion429/rig.json').read_bytes())
 parents={k:v['parent'] for k,v in desc['bones'].items()}
 for k in desc['core']:
    assert np.linalg.norm(B[k][:3,3]-desc['bones'][k]['origin_m'])<1e-6
 return B,inv,parents,desc['core']
def fit():
 B,inv,parents,core=bind()
 length={k:float(np.linalg.norm(B[k][:3,3]-B[parents[k]][:3,3])) for k in core if parents[k]}
 span=np.linalg.norm(B['Head'][:3,3]-B['Hips'][:3,3])
 signals={}
 for name,(offset,facing,points) in SCREEN.items():
    raw=json.loads((OUT/(name+'.json')).read_bytes())
    samples={}
    for i,row in points.items():
        xy=np.array(row,float).reshape(-1,2)
        d=xy[0]-xy[1]
        assert -d[1]>0 or (name=='sword' and i==49)
        unit=span/np.linalg.norm(d)
        sample={'pixel':row,'lean':float(np.rad2deg(np.arctan2(d[0],-d[1]))),'rgb':raw['observations'].get(str(i),{}).get('rgb')}
        # Reproject visible segment directions with one set of recipient lengths.
        for j,bone in [(2,'LowerArm'),(3,'Hand'),(5,'Foot')]:
            v=xy[j+1]-xy[j]
            if np.isfinite(v).all():sample[bone]=(v*length['Left'+bone]/np.linalg.norm(v)).tolist()
        sample['head_to_belt_scale']=unit
        samples[i]=sample
    signals[name]=dict(offset=offset,view=facing,samples=samples)
 grips={}
 for side,s in [('Left',1),('Right',-1)]:
    P,C,Q,M=dual.spec(side,inv)
    for label,(c,r),q in [('sword',palm(s,False),shape(inv,side,False)),('hammer',hammer.palm(s),hammer.shape(inv,side)),('dual',(C,P),Q)]:
        assert len(q)==15 and np.linalg.det(r)>.999
        if label=='hammer' and s<0:c[1]=.081
        grips.setdefault(label,{})[side]=dict(center=c.tolist(),frame=r.tolist(),digits={k:np.asarray(v).tolist() for k,v in q.items()})
 result=dict(model=m.digest(STAGE/m.MODEL),axes='metres, +X actor left, +Y up, +Z forward',length=length,signals=signals,grips=grips)
 (OUT/'fit.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':fit()
