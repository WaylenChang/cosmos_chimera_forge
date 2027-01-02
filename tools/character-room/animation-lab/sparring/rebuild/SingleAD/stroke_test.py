"""Local drive speed and point velocity reversal during the extraction."""
from audit_ad import *
from audit_ac import tracks as baseline

sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import csvout
def run():
    rows=[]
    for s in STEMS[:2]:
        for bank,reader in [('AC',baseline),('AD',tracks)]:
            clips,_,keys,_=reader(s,bank)
            for id,(x,c) in clips.items():
                for k,beat in c['event'].get('accents',{}).items():
                    i=215+10*keys.index(k)
                    z=x[:,i:i+7];axis=matrix(z[:,3:7])[:,:,1]
                    tip=z[:,:3]+length(k)*axis
                    vel=np.diff(tip,axis=0)*120
                    speed=vel@axis[beat]
                    row=dict(stem=s,stage=bank,slot=id,tool=k,beat=beat,launch=speed[beat-12:beat].max(),
                        through=speed[beat-1],withdraw=-speed[beat+6:beat+17].min(),
                        brake=np.argmin(abs(speed[beat+1:beat+11]))+1,
                        backtrack=max(0,-speed[beat-12:beat+4].min()),rebound=max(0,speed[beat+7:beat+16].max()))
                    rows.append(row)
    csvout('strokes.csv',rows)
    for b in ('AC','AD'):
        for k in ['launch','through','withdraw','brake','backtrack','rebound']:
            z=[r[k] for r in rows if r['stage']==b]
            print(b,k,np.round([min(z),np.median(z),max(z)],4))
if __name__=='__main__':
    for s in STEMS[:2]:capture(s)
    run()
