"""Check a 430-based in-memory append, FK, foot drift and skinned tool interference."""
import json
import struct
import hashlib
import base64

import numpy as np

from human_deformation import read
from motion429_expand import append_glb
from motion429_rig import require
import motion429_hands as h
from motion430_fist import deform
from motion430_axe import tool_hits
from motion433_guard import NAME, COUNT, solve, payload
from motion433_grip import OUT, SOURCE, SOURCE_DIGEST, screen


def decoded(raw, doc, clips):
    doc["animations"] = [a for a in doc["animations"] if a["name"]!=NAME]
    glb=append_glb(doc,raw,clips,expected_count=194,study="433 guard study")
    n=struct.unpack_from("<I",glb,12)[0]
    g=json.loads(glb[20:20+n])
    def acc(i,dim):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        require(a['count']==COUNT and a['componentType']==5126 and b['byteLength']==4*COUNT*dim,'Bad track')
        return np.frombuffer(glb,dtype='<f4',offset=28+n+b['byteOffset'],count=COUNT*dim).reshape(COUNT,dim)
    clip,=[a for a in g['animations'] if a['name']==NAME]
    tracks={}
    for c in clip['channels']:
        key=g['nodes'][c['target']['node']]['name'], c['target']['path']
        a=clip['samplers'][c['sampler']]
        require(np.array_equal(acc(a['input'],1)[:,0],clips[NAME][0]),'Bad time')
        values=acc(a['output'], 3 if key[1]=='translation' else 4)
        require(np.array_equal(values, clips[NAME][1] if key[1]=='translation' else clips[NAME][2][key[0]]),'Bad track')
        tracks[key]=values.copy()
    require(len(tracks)==54,'Missing tracks')
    return tracks


def surface(doc,arr):
    skin,=doc["skins"]
    names=np.array([doc["nodes"][i]["name"] for i in skin["joints"]])
    mesh,=[n for n in doc["nodes"] if n.get("name")=="Fitting surface"]
    prim,=doc["meshes"][mesh["mesh"]]["primitives"]
    w,j,x=[arr(prim["attributes"][k]) for k in ("WEIGHTS_0","JOINTS_0","POSITION")]
    faces=arr(prim["indices"]).reshape(-1,3)
    labels=names[j[np.arange(len(w)),w.argmax(1)]][faces[:,0]]
    groups={}
    for b in np.unique(j):
        weights=np.where(j==b,w,0.).sum(1)
        sub=np.where(weights>0)[0]
        if len(sub):
            groups[names[b]]=(sub,weights[sub,None]*np.column_stack((x[sub],np.ones(len(sub)))))
    return groups,len(x),faces,labels


def run():
    raw,doc,arr=read(SOURCE)
    require(hashlib.sha256(raw).hexdigest()==SOURCE_DIGEST,"Unexpected source")
    order,inv,_=h.rig(doc,arr)
    parents={j:i for i,node in enumerate(doc["nodes"]) for j in node.get("children",[])}
    def visit(i):
        node=doc["nodes"][i]
        if node["name"] in order:
            return
        parent=parents.get(i)
        if parent is not None:
            visit(parent)
        order[node["name"]]=(i, doc["nodes"][parent]["name"] if parent is not None else None)
    for i in doc["skins"][0]["joints"]:
        visit(i)
    props=payload(doc,arr)
    clips=solve(doc,arr)
    screen_results={s:screen(doc,arr,s) for s in props}
    tracks=decoded(raw,doc,clips)
    world=h.pose(doc["nodes"],order,tracks,COUNT)
    data=json.loads((OUT/'kinematics.json').read_bytes())
    err=max(np.abs(world[k][:,:3,3]-body).max() for k,body in data['body'].items())
    print('fk err',err,flush=True)
    require(err<1e-5,"FK mismatch")
    report=dict(name=NAME,source=SOURCE_DIGEST,keys=COUNT,channels=len(tracks),max_fk_error_m=float(err),
                max_local_step_deg=max(data['max_steps'].values()),neutral_wrist=screen_results,metrics={},crossings=[])
    surfaces={}
    for side,a in props.items():
        tool=world[side+'Hand']@np.reshape(a['mount'],(4,4)).T
        require(np.max(np.abs(tool-data['props'][side]))<1e-5,'Mount mismatch')
        pos=np.frombuffer(base64.b64decode(a['position']),dtype='<f4').reshape(-1,3)
        idx=np.frombuffer(base64.b64decode(a['index']),dtype='<u2').reshape(-1,3)
        x=pos@tool[:,:3,:3].transpose(0,2,1)+tool[:,None,:3,3]
        surfaces[side]=(x,idx)
        drift=max(np.linalg.norm(world[side+k][:,:3,3]-world[side+k][0,:3,3],axis=1).max() for k in ('Foot','Toes'))
        require(drift<1e-5,'Visible foot drift')
        m=dict(max_foot_toe_drift_m=float(drift),ground_clearance_m=float(x[:,:,1].min()))
        for key in ['wrist','elbow','knee','twist']:
            vals=[r[side][key] for r in data['joints']]
            m[key+'_deg']=[min(vals),max(vals)]
        m['direction_at_hit']=tool[6,:3,2 if side=='Left' else 1].tolist()
        report['metrics'][side]=m
    print(report['metrics'],flush=True)
    groups,count,faces,labels=surface(doc,arr)
    for i in range(COUNT):
        v=deform(groups,{k:m[i]@inv[k] for k,m in world.items()},count)
        xyz=v[faces]
        lo,hi=xyz.min(1),xyz.max(1)
        for side,(x,idx) in surfaces.items():
            near=((lo<=x[i].max(0)*1000)&(hi>=x[i].min(0)*1000)).all(1)
            hits=tool_hits(v,faces[near],labels[near],x[i],idx)
            if hits:
                report['crossings'].append((i,side,dict(hits)))
        p,j=surfaces["Left"]
        q,k=surfaces["Right"]
        if tool_hits(p[i]*1000,j,['shield']*len(j),q[i],k):
            report['crossings'].append((i,'prop_pair'))
    print(report['crossings'],flush=True)
    report["limits"]="Discrete keys only. Crossing screen excludes tangencies, coplanar overlaps and containment. No cloth, hair, body self-contact, player motion or visual approval."
    (OUT/'validation.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8')
    require(not report['crossings'],'Intersections')


if __name__=='__main__':
    run()
