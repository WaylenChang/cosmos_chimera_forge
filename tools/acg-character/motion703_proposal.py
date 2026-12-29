"""Build the independent 703 extension proposal. A local preview, never a Data replacement."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter
import numpy as np
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
import human_deformation as hd
from motion703_intents import ALIASES, TURNS, MODES, intents

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "Art/_incoming"
OUT = P / "motion703"
SOURCE = P / "motion700/branches.json"
ADAPTER = P / "motion630/667/gear/game-adapter.json"
GLB = P / "astraArt18/fitting/motion698/amemori_sumiha.glb"
FORGE = ROOT / "Data/character-anims/character-anims.json"
SCHEMA = ROOT / "Data/schemas/character-anim.schema.json"
COMMON = SCHEMA.with_name("common.schema.json")
REGISTER = P / "motion438/register.csv"


def read(p):
    return json.loads(p.read_text("utf-8-sig"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(ok, what):
    if not ok:
        raise ValueError(what)


def ms(f):
    return round(1000 * f / 30)


def cue(f, name):
    return dict(name=name, frame=f, time_ms=ms(f))


def inspect(animation, array):
    clocks = [array(s["input"]).ravel().astype(float) for s in animation["samplers"]]
    t = clocks[0]
    key = animation["name"]
    frames = round(t[-1] * 30)
    check(frames > 0 and abs(frames - t[-1]*30) < 0.0001, key)
    hz = 120 if key == "chr_gather_chop" else 30
    check(len(t) == frames*(hz//30)+1 and np.allclose(t,np.arange(len(t))/hz,atol=1e-6,rtol=0), key)
    check(all(np.array_equal(t,c) for c in clocks), "track clock disagreement "+key)
    angle, travel = 0., 0.
    for c in animation["channels"]:
        a = array(animation["samplers"][c["sampler"]]["output"]).astype(float)
        check(len(a)==len(t) and np.isfinite(a).all(), "invalid channel "+key)
        if c["target"]["path"]=="rotation":
            q = a[[0,-1]]
            q /= np.linalg.norm(q,axis=1,keepdims=True)
            angle = max(angle, float(2*np.degrees(np.arccos(min(abs(q[0]@q[1]),1.)))))
        elif c["target"]["path"]=="translation":
            travel = max(travel,float(np.linalg.norm(a[-1]-a[0])*1000))
    return dict(frames=frames,duration_ms=ms(frames),seconds=float(t[-1]),sample_hz=hz,
                samples=len(t),max_end_rotation_deg=round(angle,4),max_end_translation_mm=round(travel,4))


def official_check(snapshot, adapter):
    check(snapshot["blob"]==adapter["game_blob"] and sha(SOURCE)==adapter["projection_sha256"],
          "game projection mismatch")
    check(snapshot["fields"]==["action_id","loop","root_motion","frames","duration_ms","hand","events"],"projection layout")
    expected={("chr_"+action,mode):(bool(loop),bool(root),n,dt,hand,events)
              for mode,values in snapshot["modes"].items()
              for action,loop,root,n,dt,hand,events in values}
    check(len(expected)==sum(map(len,snapshot["modes"].values()))==370 and
          len(set(k[0] for k in expected))==158,"re-check official baseline")
    actual={}
    for a in adapter["clips"]:
        check(a["bound"]==bool(a["branches"]),a["clip"])
        for b in a["branches"]:
            k = (a["clip"],b["mode"])
            check(k in expected and k not in actual, "unexpected branch "+str(k))
            loop,rm,n,dt,hand,events=expected[k]
            check((loop,rm,n,dt,hand)==tuple(b[t] for t in ("loop","root_motion","frames","duration_ms","hand")), k)
            check(" | ".join(f"{name}@{frame}" for name,frame,time in events)==b["events"],k)
            actual[k]=True
    check(set(actual)==set(expected),"missing official branches")
    return set(k[0] for k in expected)


def configure(defs):
    def study(s):
        return read(P/("motion"+s+".json"))
    pair=study("467/body/pair")
    for role in "ab":
        k="coop_pass_drink_"+role
        actor=pair["actors"]["chr_"+k]
        a,b=pair["support_overlap_keys"]
        owner=pair["owner_change_key"]
        defs[k]["scene"].update(actor_offset_m=actor["offset_m"],yaw_degrees=actor["yaw_degrees"],
                               ownership_authority="shared_pair",transfer_frame=owner,prop_count=1)
        defs[k]["cues"]=[(a,"shared_grip_start"),(owner,"shared_owner_switch"),(b,"shared_grip_last")]
    cup=study("462/body/contracts")
    for key in ("pickup_table","pickup_kneeling","putdown"):
        row=cup["chr_"+key]
        a,b=row["held_inclusive"]
        elevated=row["positive_elevation_keys"]
        defs[key]["cues"]=[(elevated[-1]+1,"table_contact"),(b,"last_closed_grip")] if key=="putdown" else [
            (a,"grip_closed"),(elevated[0],"lift_start")]
        defs[key]["scene"]["held_inclusive"]=[a,b]
    cut=study("477/body/edge")["support"]
    defs["cook_chop_prep"]["cues"]=[(f,"knife_contact") for f,_,_ in cut]
    defs["cook_chop_prep"]["scene"]["blade_contacts_m"]=cut
    flow=study("465/validation")["flow"]
    defs["craft_water"]["cues"]=sorted((f,tag+suffix) for tag in ("release","soil_contact")
        for f,suffix in zip(flow[tag],("_start","_last")))
    defs["craft_mix_alchemy"]["scene"]["turns"]=study("479/validation")["turns"]
    axe=study("437/contact/grip")
    defs["gather_chop"]["evidence"]="motion437/contact/grip.json"
    defs["gather_chop"]["scene"]["impact_m"]=axe["impact"]
    check(axe["impact_key"]==23,"impact time changed")
    seed=study("472/body/events")
    defs["farm_plant"]["evidence"]="motion472/body/events.json"
    check([seed["release"],seed["land"],*seed["sweep"]]==[37,41,47,53],"seed timing")
    bow=study("443/body/events")
    check(bow["chr_bow_2h_release"]["target_keys"]==[78,102],"bow release window")


def sockets(hand):
    slots=["Socket_Head_Armor","Socket_Hands_Armor"]
    if hand in ("both","right"):
        slots.append("Socket_HandR_Prop")
    if hand in ("both","left","off_shield"):
        slots.append("Socket_HandL_Prop")
    return slots


def candidate_row(c):
    row = {k:c[k] for k in ("action_id","category","hand","frames","duration_ms","loop","root_motion",
                            "active_sockets","events")}
    row.update(description=c["purpose"],weapon_distance="ranged" if c["category"]=="ranged" else "any",
               motion_notes="Local 703 proposal. "+c["condition"]+". "+c["limitations"])
    if c["equipment"]=="longbow":
        row.update(weapon_anim_group="bow_shield_offhand",weapon_type="longbow")
    return row


def make():
    snapshot, adapter = read(SOURCE),read(ADAPTER)
    official=official_check(snapshot,adapter)
    extras={c["clip"]:c for c in adapter["clips"] if not c["bound"]}
    definitions=intents()
    configure(definitions)
    with REGISTER.open(encoding="utf-8-sig") as f:
        reg={r["clip"]:r for r in csv.DictReader(f)}
    _,doc,array=hd.read(GLB)
    anims={a["name"]:a for a in doc["animations"]}
    check(len(anims)==len(doc["animations"])==len(reg)==len(adapter["clips"])==213 and
          set(reg)==set(anims)==official|set(extras) and
          set(extras)=={"chr_"+k for k in definitions}==set(anims)-official,"coverage")
    rows=[]
    for clip,a in sorted(extras.items()):
        k=clip[4:]
        intent=definitions[k]
        variant=k in ALIASES
        check((reg[clip]["batch"]=="M1-alt")==variant and a["batch"]==reg[clip]["batch"],clip)
        controller=a.get("controller",{})
        if k=="vault_obstacle":
            intent["cues"]=[(controller["support_frames"][0],"right_palm_start"),
                            (controller["support_frames"][1],"right_palm_last")]
        if k=="ledge_climb_up":
            intent["cues"]=sorted((controller[n],n) for n in ("left_release","right_foot_stable","left_foot_stable"))
        timing=inspect(anims[clip],array)
        check(abs(a["seconds"]-timing["seconds"])<1e-5,"adapter duration "+clip)
        for m in ("events","cues"):
            intent[m]=[cue(f,name) for f,name in intent[m]]
        if intent["loop"]:
            intent["limitations"]+=" Check the measured end seam in a repeated cycle."
        rows.append(dict(clip=clip,action_id=k,batch=a["batch"],kind="variant" if variant else "candidate",
                         variant_of="chr_"+ALIASES[k] if variant else None,controller=controller,
                         active_sockets=sockets(intent["hand"]),root_motion=False,
                         study=a["study"],scene_tested_in_unity=False,adopted=False,
                         **timing,**intent))
    profiles=read(FORGE)
    for g in profiles:
        g["clips"]=[candidate_row(c) for c in rows if g["grip_mode"] in c["modes"]]
    return dict(status="Local extension proposal only. No registered gameplay dispatch.",
                source=dict(game_url=snapshot["source"],game_blob=snapshot["blob"],
                inputs={p.relative_to(ROOT).as_posix():sha(p) for p in (GLB,SOURCE,ADAPTER,REGISTER,FORGE,SCHEMA,COMMON)},
                adapter_model_sha256=adapter["glb_sha256"],
                scope="698 clocks and endpoints, gear adapter controller metadata only, Forge schema and profile headers"),
                counts=dict(official_ids=len(official),extension_assets=len(rows),candidate_ids=sum(c["kind"]=="candidate" for c in rows),
                    variants=sum(c["kind"]=="variant" for c in rows),
                    candidate_branches=sum(len(g["clips"]) for g in profiles),
                    by_gate=dict(Counter(c["gate"] for c in rows)),
                    by_mode={g["grip_mode"]:len(g["clips"]) for g in profiles}),
                clips=rows),profiles

def validate(bundle,profiles):
    registry=Registry().with_resource(read(COMMON)["$id"],Resource.from_contents(read(COMMON)))
    Draft202012Validator(read(SCHEMA),registry=registry).validate(profiles)
    rows=bundle["clips"]
    indexed={c["clip"]:c for c in rows}
    check(len(rows)==len(indexed)==55,"55 separate clips required")
    check({g["grip_mode"] for g in profiles}==set(MODES),"mode groups")
    check(len([c for c in rows if c["kind"]=="candidate"])==51,"51 canonical")
    for c in rows:
        k=c["action_id"]
        check("chr_"+k==c["clip"] and not c["adopted"] and not c["scene_tested_in_unity"],"independent preview")
        check(c["frames"]==round(c["seconds"]*30) and c["duration_ms"]==ms(c["frames"]) and
              c["samples"]-1==round(c["seconds"]*c["sample_hz"]),"clock "+k)
        if k in ALIASES:
            check(c["kind"]=="variant" and not c["modes"] and c["variant_of"]=="chr_"+ALIASES[k]
                  and c["variant_of"] in indexed,"variant "+k)
        else:
            check(c["kind"]=="candidate" and not c["variant_of"] and bool(c["modes"]),"candidate "+k)
        for group in ("events","cues"):
            check(all(type(e["frame"]) is int and 0<=e["frame"]<c["frames"] and
                      e["time_ms"]==ms(e["frame"]) for e in c[group]),"time "+k)
            check(c[group]==sorted(c[group],key=lambda e:e["frame"]),"ordering "+k)
        check(all(e["frame"] in {q["frame"] for q in c["cues"]} for e in c["events"]),"ungrounded event "+k)
        check(c["active_sockets"]==sockets(c["hand"]) and c["condition"] and c["limitations"],k)
        if k in TURNS:
            check(c["controller"]["hips_yaw_degrees"]==TURNS[k] and
                  c["controller"]["add_controller_yaw"] is False,"turn "+k)
    pair=[indexed["chr_coop_pass_drink_"+k] for k in "ab"]
    check(pair[0]["cues"]==pair[1]["cues"] and pair[0]["frames"]==pair[1]["frames"] and
          all(c["scene"]["transfer_frame"]==118 and c["scene"]["prop_count"]==1 and not c["events"] for c in pair),
          "one shared ownership switch")
    check(indexed["chr_land_heavy"]["controller"]["hips_owns_terminal_drop"] and
          not indexed["chr_ledge_climb_up"]["controller"]["add_controller_displacement"] and
          indexed["chr_vault_obstacle"]["controller"]["support_frames"]==[6,9],"scene")
    check({c["action_id"]:c["events"] for c in rows if c["events"]}==
          {"gather_chop":[cue(23,"ev_hit")],"farm_plant":[cue(37,"ev_release")]},"event proposals")
    for g in profiles:
        mode=g["grip_mode"]
        check(g["clips"]==[candidate_row(c) for c in rows if mode in c["modes"]],"schema projection")
        check(g["fps"]==30,"fps")
        groups={r["group_id"]:r["weapon_types"] for r in g["weapon_anim_groups"]}
        for row in g["clips"]:
            if "weapon_type" in row:
                check(row["weapon_type"] in groups[row["weapon_anim_group"]],"weapon type")
    check(bundle["counts"]["by_mode"]=={"two_handed":50,"dual_wield":45,"one_hand_shield":46},"mode policy")


def main():
    bundle,profiles=make()
    validate(bundle,profiles)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in (("character-anims.proposal.json",profiles),("proposal.json",bundle)):
        (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf8")
    with (OUT/"coverage.csv").open("w",encoding="utf8",newline="") as f:
        cols=list(bundle["clips"][0])
        w=csv.DictWriter(f,fieldnames=cols)
        w.writeheader()
        for c in bundle["clips"]:
            w.writerow({k:json.dumps(v,ensure_ascii=False) if type(v) in (dict,list) else v for k,v in c.items()})
    validate(read(OUT/"proposal.json"),read(OUT/"character-anims.proposal.json"))
    print(json.dumps(bundle["counts"]))


if __name__=="__main__":
    main()
