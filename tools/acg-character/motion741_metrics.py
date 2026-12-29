"""741 checks on fitted soles, individual fingers, and contact direction."""
from motion741_body import K,OUT,np,json,prop,setup,contact,fk
from motion445_skin import skin_mesh,deform_blocks
from motion620_verify import surface_distance
from motion429_hands import DIGITS

def run():
    d,a=setup()
    q=dict(np.load(OUT/'body'/(K+'_133.npz')))
    m,delta=fk(d,a,q)
    names,x,n,c,f,j,w=skin_mesh(d,a)
    label=np.asarray(names)[j[np.arange(len(j)),w.argmax(1)]]
    fingers={s+dig:np.flatnonzero(np.char.startswith(label,s+dig))for s in ("Left","Right")for dig in DIGITS}
    core=np.isin(label,["Hips","Spine","Chest","UpperChest","Head","Neck","LeftUpperLeg","RightUpperLeg"])
    part,_,idx=prop.geometry()
    o,M=q["origin"],q["rotation"]
    target=np.array(contact()["point_m"])
    local=np.einsum("ni,nij->nj",target-o,M)
    distance=surface_distance(local,part[idx],1.5)
    edge=o+M@np.array(contact()["local_m"])
    result=dict(blade_surface_min_frame_120=int(np.argmin(distance)),distance_at_68_mm=1000*distance[68],
        next_nearest_key_mm=1000*np.sort(distance)[1],blade_path_m=edge[[52,68,85,96]].tolist(),
        estimated_428_height_m=float(np.ptp(x[:,1])),min_tool_height_m=float(((M[:,1]@part.T)+o[:,1:2]).min()))
    summary=[]
    for i in range(len(o)):
        mats=np.stack([delta[bone][i,:3,:] for bone in names])
        v=deform_blocks(mats,j,w,x)
        loc=(v-o[i])@M[i]
        heel=loc[core]
        heel[:,1]-=heel[:,1].clip(-.217,-.19)
        row={key:1000*(np.linalg.norm(loc[ids][:,[0,2]],axis=1).min()-prop.GRIP)for key,ids in fingers.items()}
        row["heel_core_vertex_bound"]=1000*(np.linalg.norm(heel,axis=1).min()-.021)
        row["body_low"]=1000*v[:,1].min()
        row["shaft_core_vertex_bound"]=1000*(np.linalg.norm(loc[core][:,[0,2]],axis=1).min()-prop.GRIP)
        summary.append(row)
    result["ranges_mm"]={k:[float(min(v[k] for v in summary)),float(max(v[k]for v in summary))]for k in summary[0]}
    print(result,flush=True)
    (OUT/"metrics.json").write_text(json.dumps(result,indent=2))
    assert result["blade_surface_min_frame_120"]==68 and distance[68]<.001
    assert result["min_tool_height_m"]>.10
    assert result["ranges_mm"]["heel_core_vertex_bound"][0]>0
if __name__=="__main__":run()
