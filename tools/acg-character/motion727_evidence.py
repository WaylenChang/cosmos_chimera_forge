"""Read-only source-chain audit of the held clips in the 723 model."""
from pathlib import Path
import csv,json,re,hashlib
from collections import Counter,defaultdict
import numpy as np
from scipy.spatial.transform import Rotation as Rot,Slerp
from human_deformation import read

ROOT=Path(__file__).resolve().parents[2]
P=ROOT/"Art/_incoming"
DEST=P/"motion727"
def D(f):return json.loads((P/f"motion{f}.json").read_text("utf-8-sig"))
def C(f):
    with (P/f"motion{f}.csv").open(encoding="utf-8-sig") as fp:return list(csv.DictReader(fp))
E=C("645/evidence")
R={r["clip"]:r for r in C("438/register")}
SUP={r["clip"]:r for r in C("684/coverage")}
new={"chr_atk_harpoon_reel":"654","chr_atk_sword_1h_sweep":"691","chr_atk_cannon_2h_arc":"692",
     "chr_wpn_blowgun_idle":"694","chr_atk_blowgun_shot":"694","chr_sup_war_banner_plant":"695"}
joints=("shoulder","elbow","wrist")
def valid(v):
    if isinstance(v,dict):v=v.get("xy")
    if isinstance(v,str):v=re.findall(r"-?\d+(?:\.\d+)?",v)
    if not isinstance(v,(list,tuple)) or len(v)<2:return False
    try:return bool(np.isfinite(np.array(v[:2],float)).all())
    except ValueError:return False

def read_series(e,source):
    k=e["clip"]
    F=defaultdict(lambda:defaultdict(set))
    def add(group,f,points):
        r=F[str(group)][float(f)]
        for name,v in points.items():
            if not valid(v):continue
            name=name.lower().replace("_region","")
            for joint in joints:
                if name==joint or name.startswith(joint+"_") or name.endswith("_"+joint):
                    side=name.replace(joint,"").strip("_") or "unassigned"
                    if side in ("edge","center"):continue
                    r.add((side,joint))
    def line(group,z):
        for r in z:add(group,r["frame"],r.get("points",r))
    def table(group,z):
        for row in z["rows"]:add(group,row[0],dict(zip(z["keys"].split(),row)))
    def columns(group,r,frame):
        add(group,frame,{key[:-2]:[v,r.get(key[:-2]+"_y")]for key,v in r.items()if key.endswith("_x")})
    n=int(source)
    if n in [430,434]:
        for r in D("430/video/pose" if n==430 else "434/pose"):
            if n==430 and not 684<=r["frame"]<=716:continue
            points=r.get("image_xy_visibility_presence") or []
            add(n,r["frame"],{("left" if i%2 else "right")+"_"+joints[(i-11)//2]:points[i] for i in range(11,17) if len(points)>i and min(points[i][2:])>=.5})
    elif n==454:line(454,D("454/reference")["observations"])
    elif n==459:
        for g in D("459/observations")["records"]:
            if g["clip"]==k and g["shot"] in e["selection"].split(", "):line(g["shot"],g["observations"])
    elif n in (487,511):
        for i,g in enumerate(D(str(n)+"/observations")):
            if n==511 or g["id"]==k:table(i,g)
    elif n==519:
        for g in e["selection"].split(", "):table(g,D("519/observations")[g])
        if k=="chr_backpack_open":
            for r in C("558/return"):columns("return",r,r["frame"])
    elif n==561:line("shield",D("561/landmarks")["events"][k]["one_hand_shield"]["observations"])
    elif n==568:
        for r in C("568/placement"):columns(n,r,r["frame"])
    elif n==596:
        for r in C("596/observations"):
            if r["source"] in e["selection"].split(", "):add(r["source"],r["f30"],r)
    elif n in (611,617):
        x=D(str(n)+"/observations")
        if n==611:
            for f,v in x["profile"].items():add("profile",f,dict(zip(["hand","elbow","shoulder"],v)))
            for f,v in x["rear"].items():add("rear",f,dict(zip(["ha","hb","a_shoulder","b_shoulder"],v)))
        else:
            for f,v in x[k]["points"].items():add(k,f,dict(zip(["head","near_shoulder","near_elbow","near_wrist"],v)))
    elif n in (646,647,648,649,654,691,692,694,695):
        for r in C(("695/standoff" if n==695 else str(n))+"/observations"):
            if r.get("clip",k)!=k:continue
            g=r.get("source",r.get("url","sole"))
            f=next(r[x] for x in ["f30","frame30","frame","key"] if x in r)
            if n==646:
                tags={s:r[s+"_side"].strip("?") or "unassigned"+s for s in "AB"}
                add(g,f,{tags[s]+"_"+joint:r[s+"_"+joint[0].upper()]for s in "AB" for joint in joints})
            elif n==649:
                if k=="chr_perfect_block" and int(f)==34:continue
                add(g,f,{r["joint"]:[r["x"],r["y"]]} if min(float(r["presence"]),float(r["visibility"]))>=.5 else {})
            elif n in (648,654):columns(g,r,f)
            elif n==694:add(g,f,{r["side"]+"_"+j:r[j+"_region"] for j in joints})
            else:add(g,f,r)
    elif n not in (431,444,581,607,608,614,616):
        studies=D(str(n)+"/landmarks")["events"][k]
        for i,study in enumerate(studies if isinstance(studies,list)else [studies]):
            line(str(i)+" "+str(study.get("phase",study.get("source",""))),study.get("observations",study.get("samples",[])))
    return F

def stats(F):
    totals=Counter();runs=[];traces=[]
    for g,z in F.items():
        counts=Counter();last=Counter();prev=None;seq=Counter()
        for f,r in sorted(z.items()):
            totals["frames"]+=1
            full=set(s for s,j in r if all((s,u) in r for u in joints))
            distinct={j for s,j in r}
            totals["multi"]+=int(len(distinct)>=2)
            totals["two"]+=int(len(full)>=2)
            totals["chain"]+=bool(full)
            totals.update(distinct)
            for s in set(counts)|full:
                counts[s]=counts[s]+1 if s in full else 0
                seq[s]=seq[s]+1 if s in full and prev is not None and prev+1==f else int(s in full)
                runs.append((counts[s],seq[s],g,s))
            traces.append(dict(view=g,frame=f,visible=sorted(s+"."+j for s,j in r)))
            prev=f
    best=max(runs,default=(0,0,"",""))
    totals.update(longest=best[0],consecutive=max((r[1] for r in runs),default=0))
    return {k:totals[k] for k in ["frames",*joints,"multi","chain","two","longest","consecutive"]},traces

def tracked():
    source=P/"astraArt18/fitting/motion723/amemori_sumiha.glb"
    raw,d,a=read(source)
    rig={c["name"]:c for c in d["animations"]}
    targets={e["clip"] for e in E}
    assert len(targets)==119 and targets=={k for k,r in R.items() if not r["design"].startswith("bare")} and targets<=rig.keys()
    store=defaultdict(dict)
    arms=[s+b for s in ("Left","Right")for b in ("UpperArm","LowerArm","Hand")]
    core=arms+["Head","Neck","Spine","Chest","Hips","UpperChest"]+[s+b for s in ("Left","Right")for b in ("UpperLeg","LowerLeg","Foot","Shoulder")]
    for k in targets:
        clip=rig[k]
        for c in clip["channels"]:
            if c["target"]["path"]!="rotation":continue
            name=d["nodes"][c["target"]["node"]]["name"]
            if name not in core:continue
            q=clip["samplers"][c["sampler"]]
            t=a(q["input"]).ravel()
            store[k][name]=(t,Slerp(t,Rot.from_quat(a(q["output"]))))
    results=defaultdict(list)
    files=list(P.glob("motion*/body/chr*.npz"))
    for n in [672,692,694,695]:
        files+=list((P/f"motion{n}").glob("*/body/chr*.npz"))
    for n in [712,713]:
        files+=list((P/f"motion{n}").glob("**/body/chr*.npz"))
    for n in [438,441,452,457,579]:
        files+=list((P/f"motion{n}").glob("chr*.npz"))
    for f in sorted(set(files)):
        k=re.sub(r'_[0-9]+$','',f.stem)
        if k not in targets:continue
        with np.load(f,allow_pickle=False)as q:
            if "time" not in q:continue
            t=q["time"]
            dif={}
            for name,(u,spl) in store[k].items():
                if name not in q or abs(t[-1]-u[-1])>.0001:continue
                v=q[name]
                if v.shape!=(len(t),4):continue
                dif[name]=round(float(np.degrees((spl(np.clip(t,*u[[0,-1]]))*Rot.from_quat(v).inv()).magnitude().max())),4)
            if not dif:continue
            hits=[n for n in dif if dif[n]<=.03]
            results[k].append(dict(file=f.relative_to(P).as_posix(),tested=len(dif),matched=len(hits),
                                  arm_matches=len(set(hits)&set(arms)),keys=len(t),max_deg=dif))
    for k in targets:
        if results[k]:continue
        stage=R[k]["study"]
        f=P/f"astraArt18/fitting/motion{stage}/amemori_sumiha.glb"
        if not f.exists():continue
        _,old,arr=read(f)
        oldclip=next((x for x in old["animations"]if x["name"]==k),None)
        if not oldclip:continue
        dif={}
        for ch in oldclip["channels"]:
            name=old["nodes"][ch["target"]["node"]]["name"]
            if name not in store[k] or ch["target"]["path"]!="rotation":continue
            sam=oldclip["samplers"][ch["sampler"]]
            t=arr(sam["input"]).ravel()
            u,spl=store[k][name]
            if abs(t[-1]-u[-1])>.0001:continue
            dif[name]=round(float(np.degrees((spl(np.clip(t,*u[[0,-1]]))*Rot.from_quat(arr(sam["output"])).inv()).magnitude().max())),4)
        hits=[n for n in dif if dif[n]<=.03]
        results[k].append(dict(file=f.relative_to(P).as_posix(),tested=len(dif),matched=len(hits),
                 arm_matches=len(set(hits)&set(arms)),keys=len(t),max_deg=dif))
    return hashlib.sha256(raw).hexdigest(),results
new.update(chr_perfect_block="649",chr_atk_ranged_arc="647")
notes={
    "649":"653 paired the shield phase with detector estimates. Exclude f34 shoulder reversal. Right-side estimates do not resolve the left shield arm.",
    "654":"The active retraction and two-arm loading come from different studies. Neither gives a complete bilateral reel.",
    "672":"647 was compared to an original two-handed staff pose in 672/clearance. A cannon launch does not supply a staff grip.",
    "691":"The sword arm comes from a separate Zelda view. The shield side is a design choice.",
    "692":"Only the near arm has all three landmarks. Multiple launcher studies informed the stance.",
    "694":"Armour and sleeve regions approximate the visible arm. Spare hand, tube contact and depth are authored.",
    "695":"The brace uses side-view pole handling. The banner placement, target and release remain authored.",
}
def base_path(n):
    return "motion"+n+("/standoff" if n=="695" else "")+"/observations.csv"

def describe(e,files):
    k=e["clip"]
    base=e["reference"].replace("../","")
    old=e["reference"][9:12]
    obs=SUP.get(k)
    late=obs["supplement"].replace("../","") if obs else ""
    active=new.get(k,old)
    path=base_path(active) if k in new else base
    selected=max(files,key=lambda r:(r["arm_matches"],r["matched"],r["keys"]))
    assert selected["arm_matches"]==6
    lateonly=bool(obs and k not in new)
    measurement=late if lateonly else path
    primary,raw=stats(read_series(e,active))
    secondary,aux=stats(read_series(e,late[6:9])) if lateonly else (primary,[])
    original,prior=stats(read_series(e,old)) if k in new else (primary,[])
    if k in new:
        expected={"647":672,"649":653}.get(active,active)
        assert selected["file"].startswith("motion"+str(expected)+"/"),(k,selected)
    if k in new:use="redesign_linked"
    elif lateonly:use="supplement_unlinked"
    else:use="baseline_design"
    if lateonly:
        rank="P0" if secondary["longest"]<3 else "P1"
        action="Reacquire a clear working arm at contact before solving." if rank=="P0" else "Compare the newer marks with the active grip and event, then document the solve or rebuild."
    elif not primary["multi"]:
        rank="P0"
        action="Capture the working shoulder, elbow and wrist in the same shot around use and recovery."
    elif not primary["chain"]:
        rank="P1"
        action="Complete the missing link on the working arm at the action event."
    elif primary["longest"]<3:
        rank="P1"
        action="Add same-side observations on both sides of the action event."
    elif primary["consecutive"]<3 or primary["two"]<3:
        rank="P2"
        action="Check unsampled intervals and support-side contact. Preserve the timing of the existing take."
    else:
        rank="P3"
        action="Review camera depth, grip and event alignment before use."
    note=notes.get("672" if active=="647" else active,e["limitations"])
    if lateonly:note+=" "+obs["design_comparison"]+" Later points are comparison evidence only."
    if old in ("430","434"):note+=" Detector points require visibility and presence at least 0.5. Inspect occluded fingers separately."
    if old=="487" and k=="chr_mine_pick":note+=" Shoulder edge is excluded from joint counts."
    if k=="chr_gather_chop":note+=" Only the adopted f684–716 window is counted."
    if k=="chr_perfect_block":rank="P0";action="Obtain a visible shield-side arm at the block. Keep the right-side detector points as context."
    if k=="chr_atk_harpoon_reel":action="Find one view with both arm chains taking load on the actual reel."
    label=("consecutive_chain" if secondary["consecutive"]>=3 else "sparse_chain" if secondary["longest"]>=3
           else "isolated_chain" if secondary["chain"] else "partial" if secondary["multi"] else "single_joint" if
           sum(secondary[t] for t in joints) else "no_retained_arm")
    bestbody=max(files,key=lambda r:(r["matched"]-r["arm_matches"],r["keys"]))
    if lateonly and measurement.startswith("motion646"):
        note+=" Tentative L/R tags are followed across A/B slot swaps. Check the original view."
    if measurement.startswith("motion647"):
        note+=" A/B roles refer to the source view. The design side may be mirrored."
    if k in ("chr_bow_2h_draw","chr_atk_bow_cone"):
        note+=" The 709 arm patch matches all six tracks. The earlier right shoulder does not match 723."
    outcome=dict(clip=k,priority=rank,evidence=label,measured=measurement,applied=path,
        usage=use,arm_file=selected["file"],arm_keys=selected["keys"],arm_matches=selected["arm_matches"],
        arm_max_deg=max(v for name,v in selected["max_deg"].items() if "Arm" in name or "Hand" in name),
        body_file=bestbody["file"],body_matches=bestbody["matched"]-bestbody["arm_matches"],
        baseline=base,baseline_selection=e["selection"],supplement=late,design=R[k]["design"],
        **secondary,**{"applied_"+n:v for n,v in primary.items()},baseline_chain=original["chain"],
        limitations=note,next_step=action)
    return outcome,dict(measured=aux or raw,design_basis=raw if aux else "see measured",
                        prior=prior if prior else "see design_basis")

def main():
    pin,records=tracked()
    DEST.mkdir(exist_ok=True)
    (DEST/"tracks.json").write_text(json.dumps({"sha256":pin,"clips":records},indent=1))
    rows=[];traces={}
    for e in E:
        row,series=describe(e,records[e["clip"]])
        for f in [row["applied"],row["measured"]]:
            for item in f.split(" | "):assert (P/item).is_file(),item
        rows.append(row)
        traces[row["clip"]]=series
    assert len(rows)==119==len(traces)
    rows.sort(key=lambda r:(r["priority"],r["clip"]))
    summary={k:dict(Counter(row[k]for row in rows))for k in ("priority","usage","evidence")}
    for n in ["multi","chain","two","longest","consecutive"]:
        limit=3 if n in ("longest","consecutive") else 1
        summary[n]={prefix or "measured":sum(row[prefix+n]>=limit for row in rows) for prefix in ("","applied_")}
    (DEST/"coverage.json").write_text(json.dumps(dict(stage=723,sha256=pin,counts=summary,clips=rows),indent=2),encoding="utf8")
    (DEST/"frames.json").write_text(json.dumps(traces,indent=1),encoding="utf8")
    with (DEST/"coverage.csv").open("w",encoding="utf8",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(summary)
    print("P0",[r['clip'] for r in rows if r["priority"]=="P0"])
if __name__=="__main__":main()
