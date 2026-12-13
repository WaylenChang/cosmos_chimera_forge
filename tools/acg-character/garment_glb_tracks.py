"""Write only sleeve weights into existing glTF clips; facial morphs stay independently controllable."""
import json
import struct
from pathlib import Path

import numpy as np


def add_review_variant(doc, node_index, mesh_index, name):
    """Place a second wardrobe mesh on the same rig and animation tracks for paired QA."""
    nodes = doc["nodes"]
    source = nodes[node_index]
    meshes = doc["meshes"]
    sizes = {len(part.get("targets", ())) for mesh in (source["mesh"], mesh_index)
             for part in meshes[mesh]["primitives"]}
    if len(sizes) != 1:
        raise ValueError(f"{name}: incompatible primitive morph target counts")
    owners = [node["children"] for node in nodes if node_index in node.get("children", ())]
    owners.extend(scene["nodes"] for scene in doc["scenes"] if node_index in scene.get("nodes", ()))
    if not owners:
        raise ValueError(f"{name}: source node is detached")
    index = len(nodes)
    nodes.append(dict(source, name=name, mesh=mesh_index))
    for children in owners:
        children.append(index)
    for animation in doc.get("animations", ()):
        channels = animation["channels"]
        # The runtime swaps geometry on the original animated node. A QA copy
        # needs the same samplers for both morph weights and local transforms.
        channels.extend([dict(channel, target=dict(channel["target"], node=index))
                         for channel in channels if channel["target"].get("node") == node_index])
    return index


def preskin_offsets(linear, displacement, *, damping):
    """Invert blended skin matrices with damping near folded joints.

    Matrices map local column vectors into the measurement frame. Damping
    limits amplification at the cost of residual error. Recheck the actual
    skinned geometry and interpolated poses before accepting the correction.
    """
    matrix = np.asarray(linear, dtype=np.float64)
    delta = np.asarray(displacement, dtype=np.float64)
    if (delta.ndim < 1 or delta.shape[-1] != 3 or not delta.size
            or matrix.shape != (*delta.shape, 3)
            or not np.isfinite(matrix).all() or not np.isfinite(delta).all()):
        raise ValueError("expected matching finite (..., 3, 3) matrices and (..., 3) offsets")
    if not np.isscalar(damping) or not np.isfinite(damping) or damping <= 0:
        raise ValueError("damping must be positive and finite")
    transpose = matrix.swapaxes(-1, -2)
    normal = transpose @ matrix + damping ** 2 * np.eye(3)
    result = np.linalg.solve(normal, transpose @ delta[..., None])[..., 0]
    if not np.isfinite(result).all():
        raise ValueError("non-finite pre-skin correction")
    return result



def contact_morph_basis(samples, tolerance):
    """Represent sampled pre-skin offsets as glTF morph targets with weights in [0, 1]."""
    arr = np.asarray(samples, dtype=np.float32)
    if (arr.ndim != 3 or arr.shape[2] != 3 or not arr.shape[0] or not arr.shape[1]
            or not np.isfinite(arr).all() or not np.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("expected finite frame-by-vertex XYZ samples and a positive tolerance")
    shape = arr.shape
    active = np.linalg.norm(arr, axis=2).max(0) > min(.000001, tolerance / 2)
    if not active.any():
        return np.zeros((1, *shape[1:]), dtype="f"), np.ones((len(arr), 1), dtype="f")
    offsets = arr[:, active].reshape(len(arr), -1)
    mean = offsets.mean(0)
    centered = offsets - mean
    left, singular, right = np.linalg.svd(centered, full_matrices=False)
    reconstructed = np.zeros_like(centered)
    for start in range(0, len(singular), 4):
        rank = min(start + 4, len(singular))
        reconstructed += (left[:, start:rank] * singular[start:rank]) @ right[start:rank]
        residual = (centered - reconstructed).reshape(len(arr), -1, 3)
        if np.linalg.norm(residual, axis=2).max() < tolerance:
            break
    coefficients = left[:, :rank] * singular[:rank]
    lower = coefficients.min(0)
    span = coefficients.max(0) - lower
    varying = span > 1e-10
    basis = right[:rank][varying]
    lower, span = lower[varying], span[varying]
    # A constant corrective preserves the authored rest mesh and allows unsigned weights.
    modes = np.concatenate([(mean + lower @ basis)[None, :], span[:, None] * basis])
    weights = np.column_stack([np.ones(len(arr), dtype="f"), (coefficients[:, varying] - lower) / span])
    targets = np.zeros((len(modes), *shape[1:]), dtype="f")
    targets[:, active] = modes.reshape(len(modes), -1, 3)
    return targets, weights


def write_sleeve_tracks(path, samples, fps):
    raw=path.read_bytes()
    length=struct.unpack_from("<I",raw,12)[0]
    doc=json.loads(raw[20:20+length])
    payload=bytearray(raw[28+length:28+length+doc["buffers"][0]["byteLength"]])
    def accessor(values):
        payload.extend(bytes((-len(payload))%4))
        offset=len(payload);values=np.asarray(values,dtype="<f4").ravel()
        payload.extend(values.tobytes())
        view=len(doc["bufferViews"])
        doc["bufferViews"].append(dict(buffer=0,byteOffset=offset,byteLength=values.nbytes))
        doc["accessors"].append(dict(bufferView=view,componentType=5126,count=len(values),
            type="SCALAR",min=[float(values.min())],max=[float(values.max())]))
        return len(doc["accessors"])-1
    hair=isinstance(samples,dict)
    parts=("TiedHair",) if hair else ("L_KimonoSleeve","R_KimonoSleeve")
    sleeves=[(i,doc["meshes"][n["mesh"]]["extras"]["targetNames"])
             for i,n in enumerate(doc["nodes"]) if n["name"] in parts]
    assert len(sleeves)==len(parts)
    for a in doc["animations"]:
        levels=samples.get(a["name"],[]) if hair else []
        frames=list(enumerate(range(len(levels)))) if hair else [(i+10,f) for i,(clip,f) in enumerate(samples) if clip==a["name"]]
        if frames:
            times=[(f-frames[0][1])/fps for _,f in frames]
            duration=max(doc["accessors"][s["input"]]["max"][0] for s in a["samplers"])
            assert abs(duration-times[-1]) < 1e-4,(a["name"],duration,times)
        else:
            frames=[(-100,0)];times=[0.]
        time=accessor(times)
        for node,keys in sleeves:
            if hair:
                assert keys==["Garment clearance"]
                values=levels or [0.]
            else:
                assert all(k.startswith("Clearance_") for k in keys)
                indices={int(k.split("_")[1]):i for i,k in enumerate(keys)}
                values=np.zeros((len(frames),len(keys)),dtype="f")
                for i,(code,_) in enumerate(frames):
                    if code in indices:values[i,indices[code]]=1
            si=len(a["samplers"])
            a["samplers"].append(dict(input=time,output=accessor(values),interpolation="LINEAR"))
            a["channels"].append(dict(sampler=si,target=dict(node=node,path="weights")))
    doc["buffers"][0]["byteLength"]=len(payload)
    body=json.dumps(doc,separators=(",",":")).encode()
    body+=b" "*((-len(body))%4);payload.extend(bytes((-len(payload))%4))
    size=28+len(body)+len(payload)
    staged=path.with_suffix(".tmp")
    staged.write_bytes(struct.pack("<4sIII4s",b"glTF",2,size,len(body),b"JSON")+body+
                       struct.pack("<I4s",len(payload),b"BIN\0")+payload)
    staged.replace(path)
