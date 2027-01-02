from pathlib import Path
import sys
XDIR=Path(__file__).resolve().parent
sys.path.insert(0,str(XDIR.parent/'SingleW'))
from refine_w import *
X=OUT/'SingleX'
if __name__=='__main__':
 for s in STEMS:
    capture(s)
    src=load(pathq(s,'W'))
    print(s,[(k,length(k)) for k in src['asset']['extras']['props']])
    for a in src['animations']:
        c=a['extras'];e=c['event'];i=a['name']
        if s=='dual' or e and (s!='sword_shield_guard'):
            print(i,c['route'],c['label'],c['frames'],e.get('tick'),e.get('accents'),[tuple(round(v,2) for v in [f[0],max(f),f[-1]]) for k,f in c['turns'].items() if dagger(k)])
    t,p,q,it,c=get('B',name(s,'W'),'attack')
    k=list(it)[0];t0=c['event']['tick']
    print('attack shoulder elbow hand grip axis',np.round([*p[t0,35:38],it[k][t0,:3],matrix(it[k][:,3:7])[t0,:,1]],2))
    print('relative',np.round((transpose(q[:,37])@matrix(it[k][:,3:7]))[[0,t0]],2))
