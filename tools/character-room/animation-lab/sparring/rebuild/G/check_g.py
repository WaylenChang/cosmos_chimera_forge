"""Read-only replay check for the G study. No running player needed unless --live."""
import argparse,json,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[6]/'tools/acg-character'))
from check_poles_handoff import LONG,PLAYER,G_PLAYER,H_PLAYER,I_PLAYER,J_PLAYER,K_PLAYER,L_PLAYER,Q_PLAYER,W_PLAYER,X_PLAYER,Y_PLAYER,Z_PLAYER,AA_PLAYER,AB_PLAYER,AC_PLAYER,AD_PLAYER,AE_PLAYER,AF_PLAYER,DATA,ROOM,ROOT,glb,digest,require,verify_live,check_routes,check_grip

def check(live):
    folder=DATA/'poles/G'
    served={url:ROOM/file for file,url in PLAYER.items()}
    controls={}
    for file,expected in G_PLAYER.items():
        actual=ROOM/file
        current=actual
        if file in AF_PLAYER and digest(current.read_bytes()) == AF_PLAYER[file]:
            current=DATA/"SingleAF/before"/file
            require(digest(current.read_bytes())==AE_PLAYER[file],file)
        if file in AE_PLAYER and digest(current.read_bytes()) == AE_PLAYER[file]:
            current=DATA/"SingleAE/before"/file
            require(digest(current.read_bytes())==AD_PLAYER[file],file)
        if file in AD_PLAYER and digest(current.read_bytes()) == AD_PLAYER[file]:
            current=DATA/"SingleAD/before"/file
            require(digest(current.read_bytes())==AC_PLAYER[file],file)
        if file in AC_PLAYER and digest(current.read_bytes()) == AC_PLAYER[file]:
            current=DATA/"SingleAC/before"/file
            require(digest(current.read_bytes())==AB_PLAYER[file],file)
        if file in AB_PLAYER and digest(current.read_bytes()) == AB_PLAYER[file]:
            current=DATA/"SingleAB/before"/file
            require(digest(current.read_bytes())==AA_PLAYER[file],file)
        if file in AA_PLAYER and digest(current.read_bytes()) == AA_PLAYER[file]:
            current=DATA/"SingleAA/before"/file
            require(digest(current.read_bytes())==Z_PLAYER[file],file)
        if file in Z_PLAYER and digest(current.read_bytes()) == Z_PLAYER[file]:
            current=DATA/"SingleZ/before"/file
            require(digest(current.read_bytes())==Y_PLAYER[file],file)
        if file in Y_PLAYER and digest(current.read_bytes()) == Y_PLAYER[file]:
            current=DATA/"SingleY/before"/file
            require(digest(current.read_bytes())==X_PLAYER[file],file)
        if file in X_PLAYER and digest(current.read_bytes()) == X_PLAYER[file]:
            current=DATA/"SingleX/before"/file
            require(digest(current.read_bytes())==W_PLAYER[file],file)
        if file in W_PLAYER and digest(current.read_bytes()) == W_PLAYER[file]:
            current=DATA/"SingleW/before"/file
            require(digest(current.read_bytes())==Q_PLAYER[file],file)
        if file in Q_PLAYER and digest(current.read_bytes()) == Q_PLAYER[file]:
            current=DATA/"SingleQ/before"/file
            require(digest(current.read_bytes())==L_PLAYER[file],file)
        if file in L_PLAYER and digest(current.read_bytes())==L_PLAYER[file]:
            current=DATA/'poles/L/before'/file
            require(digest(current.read_bytes())==K_PLAYER[file],file)
        if file in K_PLAYER and digest(current.read_bytes())==K_PLAYER[file]:
            current=DATA/'poles/K/before'/file
            require(digest(current.read_bytes())==J_PLAYER[file],file)
        if file in J_PLAYER and digest(current.read_bytes())==J_PLAYER[file]:
            current=DATA/'poles/J/before'/file
            require(digest(current.read_bytes())==I_PLAYER[file],file)
        if file in I_PLAYER and digest(current.read_bytes())==I_PLAYER[file]:
            current=DATA/'poles/I/before'/file
            require(digest(current.read_bytes())==H_PLAYER[file],file)
        if file in H_PLAYER and digest(current.read_bytes())==H_PLAYER[file]:
            controls[actual]=DATA/'poles/H/before'/file
        require(digest(controls.get(actual,actual).read_bytes())==expected,file)
    if controls:
        for actual in (Path(__file__).resolve(), ROOT/'tools/acg-character/check_poles_handoff.py'):
            controls[actual]=DATA/'poles/H/before'/actual.name
    with zipfile.ZipFile(folder/'G-local-review.zip') as archive:
        for name in archive.namelist():
            file=(ROOT/name).resolve()
            require(file.is_relative_to(ROOT) and controls.get(file,file).read_bytes()==archive.read(name),name)
    actors=json.loads((folder/'players.json').read_bytes())
    windows=json.loads((folder/'links.json').read_bytes())['windows']
    for stem,counts in LONG.items():
        evidence=json.loads((folder/(stem+'-audit.json')).read_bytes())
        for rev in ('F','O','G'):
            f=DATA/'B'/(stem+'_p'+rev+'.glb')
            served['/B/'+f.name]=f
            require(evidence['hashes'][rev]==digest(f.read_bytes()),f.name)
        doc=glb(f.read_bytes());meta=doc['asset']['extras']
        require(meta['stage']=='G' and meta['revision']==20 and meta['rate']==120 and meta['stem']==stem,stem)
        require(meta['motionParent']==evidence['hashes']['O'] and actors[stem]['digest']==evidence['hashes']['G'],stem)
        clips={a['name']:a['extras'] for a in doc['animations']}
        public={k:v for k,v in clips.items() if not v['transition']}
        attacks={k for k,v in public.items() if 'tick' in v['event']}
        require((len(public),len(attacks),len(clips)-len(public))==counts,stem)
        check_routes(clips,meta['combinations'],attacks)
        require(sum(windows[stem].values())==len(attacks)**2,stem)
        for key,c in clips.items():
            row=evidence['transitions'][key] if c['transition'] else evidence['public'][c['route']]
            require(row['samples']==2*c['frames']-1 and row['crossingSamples']==0,key)
            require(row['minWeaponMm']>0 and row['nativeGripMm']<.02,key)
            # Guard the reviewed export against the measured single-key flips.
            # These bounds describe regression coverage, not anatomical approval.
            require(row['movement']['native'][1]<30 and row['movement']['native'][2]<20,key)
        for k,c in public.items():
            r=evidence['public'][c['route']]
            require(r['id']==c['id'] and r['samples']==2*c['frames']-1 and r['fromFdeg']>0,k)
            check_grip(stem,c,r)
            if c.get('beats'):
                require(c['event']['tick'] in c['beats'],k)
                if stem in ('scythe','staff_2h'):
                    require('狂野亂舞' in c['label'] and '旋風' not in c['label'],k)
                    if c['route'].endswith('_loop'):
                        require(r['yawRangeDeg']<180 and r['pitchRangeDeg']>35 and len(c['beats'])>1,k)
            for src in c['motion']['tracks']:
                if 'entry' in src:continue
                base=folder/'sources' if src['pack']=='0 A.D.' else ROOT/'Art/_incoming/astraArt18/fitting/drive83/cache'
                require(digest((base/src['file']).read_bytes())==src['sha256'],src['file'])
            v=c['motion']['video']
            if v:require(digest((ROOT/'.local/pose-lab'/(v['clip']+'.mp4')).read_bytes())==v['sha256'],k)
        print(stem,counts,len(attacks)**2,'orders')
    if live:verify_live(served)
    print('Verified O/G inputs, package, clips, link graph and comparison pins.'+(' Served bytes match.' if live else ''))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--live',action='store_true')
    check(ap.parse_args().live)


