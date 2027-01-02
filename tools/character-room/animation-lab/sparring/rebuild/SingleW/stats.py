from pathlib import Path
import json
W=Path(__file__).resolve().parents[6]/'.local/rebuild40/SingleW'
for f in W.glob('*.json'):
 d=json.loads(f.read_bytes())
 if 'paths' not in d:continue
 if 'W' not in d:continue
 print(f.stem)
 for b in ['V','W','edges']:
  a=d[b]
  print(b,len(a),'sum',*[round(sum(v.get(k,0) for v in a.values()),1) for k in ['cross','slide','over14','lost','fingerFrames']])
  print(*[(k,round(v,2),i) for k in ['peakSlide','grip','jerk','wrist','elbow','pinchGap','inset'] for v,i in [(min if k=='inset' else max)((v.get(k,0),i) for i,v in a.items())]])
 print('cross',[(i,r['cross']) for i,r in d['edges'].items() if r['cross']][:10])
 for k in ['reach','speed','arc','extent']:
  print(k,min((r[k]-d['V'][i][k],i) for i,r in d['W'].items() if k in r),end=' ')
 print()


