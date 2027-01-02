import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from poles_audit import *
ROOT_H=WORKP/'H'
BASES={**{k:k+'_p'+('C' if k.startswith('axe') else 'G') for k in PROFILES},'sword_2h':'sword_2h_r10'}
def inspect(stem):
 name=BASES[stem];d=load(OUT/'B'/(name+'.glb'));root=d['asset']['extras']
 clips={a['name']:a['extras'] for a in d['animations']}
 print(stem,root.get('physics'),root['props'],len(clips))
 pair=next(x for x in clips.values() if x.get('combo'))
 print('combo',[(k,v) for k,v in pair.items() if k in ['attack','target','depart','resume','frames','delta','start','end']])
 for k,e in clips.items():
  if e.get('transition') or 'whirlwind' not in e['route']:continue
  t,p,q,it,m=get('B',name,k)
  a=next(iter(it.values()));M=matrix(a[:,3:7]);y=root.get('physics',{}).get('workingPoint',[0,1.4,0])
  tip=mul(M,y)+a[:,:3]
  v=norm(np.diff(tip,axis=0))*120
  print(k,e['route'],len(t),e['start'],e['end'],e['event'].get('tick'),e.get('beats'),np.round(v[[0,1,4,-5,-2,-1]],2),round(v.max(),1))
 print('spin',root['transitions'].get('spin',{}))
 if stem in ('sword_2h','staff_2h'):
  print('actor',list(root),list(clips['attack']),list(clips['attack']['event']))
  print('props',[(j,x['name']) for j,x in enumerate(d['nodes']) if j>=53][:3])
  print('prefix',[(k,e['entry']) for k,e in clips.items() if e.get('entry')][:2])
  print('pair',[(k,e['depart'],e['resume'],e['frames']) for k,e in clips.items() if e.get('combo') and 'whirlwind' in k][:6])
if __name__=='__main__':
 for stem in BASES:inspect(stem)

