"""Local low-pass on excessive elbow roll with both grip sockets held in world space."""
from repair_i import *
from arm_screen import FILTER,sosfiltfilt
from build_h import store,save_sword
import csv
def frequency(y):
    p=points(y);local=mul(transpose(y[1][:,4])[:,None],p[:,[13,14,36,37]]-p[:,None,4])
    return np.mean(norm(sosfiltfilt(FILTER,local,axis=0,padlen=10))**2)**.5*1000
def resolve(w,x,e,peak):
    before,_=measure(w,x,e);best=x
    p=points(x);swings=[]
    for j,s in HANDS:
        u=unit(p[:,j]-p[:,j-2]);b=project(p[:,j-1]-p[:,j-2],u)
        swings.append(winding(u,b))
    def objective(row,f):
        return 30*f+row['step']*.85+max(0,row['elbow']-135)*.35+row['armJerkMm']*.22+row['crossings']*1.3
    score=objective(before,peak)
    for sigma in [2.8,4.6,6.5,8.1]:
        y=copy7(x)
        for (j,_),angle in zip(HANDS,swings):
            bend(y,j,fit(angle,sigma)-angle)
        f=frequency(y)
        if f>peak+.012:continue
        now,_=measure(w,y,e)
        if now['crossings']>before['crossings']+1 or now['step']>before['step']+.35:continue
        if now['elbow']>max(145,before['elbow']+1):continue
        value=objective(now,f)
        if value<score:
            score=value;best=y
    return best
def update(stem):
    w=config(stem);dest=path(stem,'I')
    data=json.loads((ROOT_I/'support'/(stem+'.json')).read_bytes())
    assert data['hash']==sha(dest)
    rows=[r for r in csv.DictReader((ROOT_I/'support/arm-screen.csv').open(encoding='utf-8-sig')) if r['stem']==stem and r['kind']=='combo']
    changes={}
    for r in rows:
        k=r['name'];row=data['cases'][k]['after']
        if float(r['deltaMm'])<=.1 and row['elbow']<=155 and row['step']<=16:continue
        x,e=read(w,k,True)
        y=resolve(w,x,e,float(r['highRmsMm']))
        if x is y:continue
        z,_=measure(w,y,e)
        print(stem,k,'delta',round(frequency(y)-float(r['H_highRmsMm']),3),'wrist',round(z['step'],1),'swivel',round(z['elbow'],1),'cross',z['crossings'],flush=True)
        changes[k]=y
    if not changes or '--write' not in sys.argv:return
    a=load(dest)
    doc=Asset();doc.add_prop(w.prop);doc.doc['asset']['extras']=a['asset']['extras']
    for anim in a['animations']:
        k=anim['name'];e=anim['extras']
        x=changes[k] if k in changes else read(w,k,True)[0]
        store(doc,w,k,x,e);e['revision']=22
    backup=ROOT_I/(sha(dest)[:16]+'-'+dest.name)
    if not backup.exists():backup.write_bytes(dest.read_bytes())
    w.save(doc,'I')
if __name__=='__main__':update(sys.argv[1])

