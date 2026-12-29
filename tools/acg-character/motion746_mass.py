"""Projected balance and strike direction, computed from the currently bound geometry."""
from motion746_prop import *
import json
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2]/'Art/_incoming/motion746'
def estimate(k):
    x,_,idx=geometry(k)
    tri=x[idx]
    import motion746_prop
    source=motion746_prop.geometry(k)[0][idx]
    # Select by part identity before moving the upper assembly closer to the hands.
    head=tri[source[:,:,1].min(1)>.45-SHIFT]
    a,b,c=head.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    h=np.average(head.mean(1),axis=0,weights=area)
    # Stylized outer envelopes. Effective thickness describes the equivalent distributed metal.
    # Hollow steel head or cut-out forged double blade, hickory and a steel protective ferrule.
    t=.00058 if model(k)==shared.hammer else .00102
    m=7800*t*area.sum()
    top=tri[source[:,:,1].min(1)<.1-SHIFT,:,1].max()
    woodmass=(top-TAIL)*730*np.pi*GRIP**2
    capmass=(8*np.sin(np.pi/8)*R**2-np.pi*GRIP**2)*(CAP-TAIL)*7800
    def center(r=1,cm=capmass):
        return (h[1]*r*m+woodmass*.5*(top+TAIL)+cm*.5*(TAIL+CAP))/(r*m+woodmass+cm)
    com=center()
    return dict(head_area_m2=area.sum(),head_center_m=h.tolist(),steel_equivalent_mm=1000*t,head_kg=m,wood_kg=woodmass,top_m=top,cap_kg=capmass,total_kg=m+woodmass+capmass,tail_m=TAIL,rear_m=LEFT,front_m=RIGHT,spacing_m=WIDTH,axial_com_m=com,front_gap_mm=1000*(com-RIGHT),gap_20pct_head_mm=[1000*(center(r)-RIGHT)for r in (.8,1.2)],without_cap_gap_mm=1000*(center(cm=0)-RIGHT),fraction_from_butt=[(z-TAIL)/(h[1]-TAIL)for z in (LEFT,RIGHT,com)],sha256=sha256(x.tobytes()).hexdigest())
def report():
    masses={k:estimate(clip)for k,clip in [('hammer',FRONT),('axe',BLOCK)]}
    (ROOT/'mass.json').write_text(json.dumps(masses,indent=2))
    print(masses)
    records={}
    for sub in ('wide','wide742'):
        for file in (ROOT/sub/'body').glob('*.npz'):
            if 'root' in file.name:continue
            q=np.load(file)
            if len(q['time'])<90:continue
            k=file.stem.rsplit('_',1)[0]
            n=EVENT.get(k,{'chr_atk_melee_front':12,'chr_atk_melee_sweep':14,'chr_atk_melee_burst':18,'chr_atk_dash':12,'chr_atk_axe_hammer_2h_dash':15}.get(k))
            i=n*4
            M=q['rotation'];o=q['origin'];p=geometry(k)[0]
            strike=o+M@mark(k)
            lo=(M[:,1]@p.T).min(1)+o[:,1]
            v=(strike[i+1]-strike[i-1])*60
            records[k]=dict(event_key=n if k not in [IDLE,BLOCK] else None,display_key=n,
                shaft_axis=M[i,:,1].tolist(),mid_grip_m=o[i].tolist(),face_center_m=strike[i].tolist(),
                velocity_m_s=v.tolist(),face_alignment=float(v@M[i,:,2]/np.linalg.norm(v)) if k not in [IDLE,BLOCK] else None,
                floor_min_m=float(lo.min()),floor_min_frame=float(np.argmin(lo)/4),floor_event_m=float(lo[i]),
                sha256=sha256(file.read_bytes()).hexdigest())
            print(k,strike[i].round(3),v.round(3),round(lo.min(),4),round(v@M[i,:,2]/np.linalg.norm(v),3))
    (ROOT/'strikes.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':report()
