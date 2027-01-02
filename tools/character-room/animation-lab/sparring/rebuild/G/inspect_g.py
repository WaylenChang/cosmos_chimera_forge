from sources import *
def inspect():
    for stem in FAMILIES:
        prev=json.loads((WORKP/'F'/(stem+'-audit.json')).read_bytes())
        data=json.loads((G/(stem+'-audit.json')).read_bytes())
        print(stem)
        for group in ('public','transitions'):
            a=data[group];b=prev[group]
            print(group,len(a),'cross',sum(v['crossingSamples'] for v in a.values()),'below',min(v['minWeaponMm'] for v in a.values()))
            print('issues',[(k,r['crossingSamples'],list(r['contacts']),round(r['minWeaponMm'],2)) for k,r in a.items() if r['crossingSamples'] or r['minWeaponMm']<0][:18])
            for name,measure in [('travel',lambda r:max(i['actualMm'] for i in r['shoes'].values())),('step',lambda r:max(r['movement'][i]['localStepDeg'] for i in ('left','right'))),('wrist',lambda r:max(r['wristDeg'])),('grip',lambda r:r['midGripMm'])]:
                entries=sorted([(measure(r),k,measure(b[k])) for k,r in a.items()],reverse=True)
                print(name,'mean',np.round(np.mean([[x,y] for x,k,y in entries],0),2),'peaks',[(round(x,1),k,round(y,1)) for x,k,y in entries[:3]])
            print('elbow',sorted([(round(max(i['swivelDeg'] for i in r['bend']),2),k) for k,r in a.items()],reverse=True)[:3])
        for k in ('atk_front','atk_reap','atk_dash','atk_roll_backward'):
            if k in data['public']:
                r=data['public'][k];print(k,[round(i['actualMm'],1) for i in r['shoes'].values()],{k:round(v,2) for k,v in r['newHit'].items()})
if __name__=='__main__':inspect()

