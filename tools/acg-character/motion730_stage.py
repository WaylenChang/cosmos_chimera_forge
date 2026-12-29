"""Validate a 723 sibling with a load-bearing right leg and consistent spear palm stations."""
import json
from hashlib import sha256
import sys
import struct
import numpy as np
import motion723_stage as prev
import motion675_skin as skin
import motion569_digits as digits
from motion656_stage import patch
from motion429_preview import capture
from motion445_skin import skin_mesh,analyze
from motion670_parity import compare
from motion457_stage import assemble
from motion430_stage import ENTRY, MODEL, room, require, encode
from motion683_stage import detail
from motion715_stage import camera,object_delta
from motion702_body import cases,apply
from human_deformation import read

OUT=prev.OUT.with_name("motion730")
STAGE=prev.STAGE.with_name("motion730")
META=STAGE/"730.json"
PORT=19542
URL=f"http://127.0.0.1:{PORT}"
IDLE="chr_wpn_spear_2h_idle"
BLOCK="chr_wpn_spear_2h_block"
SOURCES={k:OUT.parent/f"motion729/F/body/{k}.npz" for k in cases}
SOURCES.update({k:OUT.parent/f"motion728/native/{k}.npz" for k in (IDLE,BLOCK)})

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def dense():
    OUT.mkdir(exist_ok=True)
    skin.PACK=skin.PACK/"weapons"
    skin.setup()
    for k in cases:
        p=SOURCES[k]
        q=dict(np.load(p))
        require(set(q)=={"time","RightUpperLeg","RightLowerLeg","RightFoot"},"lower body")
        def install(base,t):
            require(np.allclose(q["time"],t,atol=1.e-7),k+" time")
            base.update(apply(base,q))
        rep=skin.solve(k,120,install)
        rep.update(source=digest(p))
        (OUT/(k+"-120.json")).write_text(json.dumps(rep,indent=2))
        require(not rep["hits"],k+" contact")
        print(k,rep["keys"],flush=True)

def build():
    meta=json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE,True,meta,prev.URL,ENTRY)
    raw,d,a=read(prev.STAGE/MODEL)
    binary=bytearray(raw[28+struct.unpack_from("<I",raw,12)[0]:])
    trial=[]
    for k,p in SOURCES.items():
        if k in cases:
            proof=json.loads((OUT/(k+"-120.json")).read_bytes())
            require(proof["source"]==digest(p) and not proof["hits"],k+" skin")
        q=dict(np.load(p))
        if k not in cases:
            require(set(q)-{"time"}=={s+b for s in ("Left","Right") for b in ("UpperArm","LowerArm","Hand")},k+" arms")
        trial.append(dict(patch(d,a,binary,k,q),source=digest(p)))
    js=(prev.STAGE/"studio.js").read_bytes()
    label="723 · 兵器命中點".encode()
    require(js.count(label)==2,"owner")
    js=js.replace(label,"730 · 翻滾支撐與長矛握姿".encode())
    assemble(prev,STAGE,OUT,META,PORT,meta,encode(d,binary),js,[],replacements=list(SOURCES),compact=True)
    (OUT/"trial.json").write_text(json.dumps(trial,indent=2))

def preview():
    _,d,a=read(STAGE/MODEL)
    parts=skin_mesh(d,a)
    dst=OUT/"audit.json"
    report=json.loads(dst.read_bytes()) if dst.exists() else {}
    for row in json.loads((OUT/"trial.json").read_bytes()):
        k=row["clip"]
        require(row["source"]==digest(SOURCES[k]),k)
        tag=529 if k==IDLE else 585
        path=OUT/"views"/(k+".json")
        if not path.exists():
            capture(k,root=OUT,stage=STAGE,manifest=META,transform=detail if k in cases else camera(tag))
        if k in report and report[k]["receipt"]==digest(path):continue
        data=json.loads(path.read_bytes())
        frames=data["frames"]
        c=next(c for c in d["animations"] if c["name"]==k)
        err=compare(d,a,c,frames)
        peak=max(x.max() for x in err.values())
        require(len(err)==53 and peak<.01,k+" live playback")
        delta=object_delta(k,tag,frames) if k not in cases else None
        report[k]=dict(peak_deg=float(peak),tool_delta=delta,skin=analyze(d,a,parts,path),receipt=digest(path))
        digits.OUT=OUT
        digits.confirm("730",k)
        dst.write_text(json.dumps(report,indent=2))
        print(k,peak,delta,flush=True)
if __name__=="__main__":
    if "--dense" in sys.argv:dense()
    elif "--preview" in sys.argv:preview()
    else:build()
