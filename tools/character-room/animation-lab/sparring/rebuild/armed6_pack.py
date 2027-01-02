"""Deliver ID-named take tracks, motion comparison links and verification receipts."""
from armed6_check import *
import csv,zipfile
from collections import Counter

def pack():
    file=OUT/'B'/(SLOT6+'.glb')
    receipt=json.loads((WORK/'r6-validation.json').read_bytes())
    player=json.loads((WORK/'r6-player.json').read_bytes())
    limbs=json.loads((WORK/'r6-limbs.json').read_bytes())
    assert sha(file)==receipt['sha256']==player['fight']['sha']==limbs['sha256']
    assert set(player['ids'])==set(bank)
    doc,b,off=filedata('B',SLOT6)
    doc=copy.deepcopy(doc)
    manifest=WORK/'r6-catalog.csv'
    names=Counter()
    with manifest.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerow(['ID','動作','播放器代號','秒數','幀數','斬點秒數','左手接觸','銜接來源','來源起始格 30Hz','共用長度 30Hz','握點最大偏差 mm','劍刃角度偏差 °','武器交叉','肢體交叉','比較網址'])
        for a in doc['animations']:
            info=a['extras'];k=info['route'];row=receipt['clips'][k]
            url='http://127.0.0.1:19831/compare?weapon=sword_2h&view=library&role='+info['id']
            source=info.get('entry',['','',''])
            out.writerow([info['id'],info['label'],a['name'],round(info['duration'],4),info['frames'],info['event'].get('at',''),'劍面' if k in defence else '柄尾',*source,max(row['gripMm']),row['edgeDeg'],','.join(row['contacts']),','.join(limbs['clips'][k]),url])
            a['name']=info['id'];names[k.split('_')[0]]+=1
    glb=WORK/'greatsword-R6.glb'
    package=Asset();package.doc=doc;package.bin=bytearray(b[off:]);package.save(glb)
    exported=load(glb)
    assert {a['name'] for a in exported['animations']}==set(bank)
    assert glb.read_bytes().endswith(b[off:])
    check={}
    for name,(mv,ofs,end) in prefix.items():
        x=read6(name,False);y=read6(mv,False)
        a=4*ofs;b=4*end+1
        shift=y[1][a,1]-x[1][0,1]
        gaps=[abs(x[1][:b,1:]+shift-y[1][a:a+b,1:]).max(),abs(x[2][:b]-y[2][a:a+b]).max(),abs(x[3][:b]+shift-y[3][a:a+b]).max(),abs(x[4][:b]-y[4][a:a+b]).max()]
        assert max(gaps)<2.e-6,(name,gaps)
        check[name]=dict(move=mv,offset=ofs,ticks=end,originShift=shift.tolist(),maxError=max(gaps))
    for l,r in [('atk_whirlwind_start','atk_whirlwind_loop'),('atk_whirlwind_loop','atk_whirlwind_finish'),*[(k,k) for k in sorted(gaits|{'atk_whirlwind_loop','adv_watch','adv_crouch','def_guard','wpn_idle'})]]:
        x=read6(l,False);y=read6(r,False)
        shift=y[1][0,1]-x[1][-1,1]
        gap=max(abs(x[2][-1]-y[2][0]).max(),abs(x[3][-1]+shift-y[3][0]).max(),abs(x[4][-1]-y[4][0]).max())
        assert gap<2.e-6,(l,r,gap)
        check[l+' -> '+r]=dict(maxError=gap,originShift=shift.tolist())
    (WORK/'r6-branches.json').write_text(json.dumps(check,indent=2),encoding='utf8')
    output=WORK/'greatsword-R6.zip'
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in [glb,manifest,WORK/'r6-branches.json',WORK/'r6-validation.json',WORK/'r6-limbs.json',WORK/'r6-player.json',WORK/'R6-poses.jpg',HERE/'armed6.md']:
            archive.write(path,path.name)
    with zipfile.ZipFile(output) as z:assert z.testzip() is None
    print(names,len(check),output,sha(glb),flush=True)
if __name__=='__main__':pack()

