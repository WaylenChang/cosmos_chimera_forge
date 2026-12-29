"""Retarget the two 623 reaches to the mounted rig, retaining their torso and footwork."""
import json
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

# Wrist targets relative to the glenohumeral joint in metres. X points out
# from the body. The supporting hand releases before the load goes behind.
REACH = {
    "belt": [[.07,-.31,.07],[.105,-.32,-.055],[.135,-.295,-.065],[.17,-.235,.08],[.145,-.17,.225]],
    "back": [[.07,-.31,.07],[.145,-.075,.17],[.14,.072,.044],[.18,.11,.098],[.174,-.022,.24]],
    "sling": [[.07,-.31,.07],[.145,-.145,.155],[.143,-.035,.063],[.174,-.066,.166],[.108,-.15,.245]],
    "assist": [[.07,-.31,.07],[.11,-.29,.11],[.126,-.235,.134],[.115,-.195,.203],[.052,-.145,.28]],
    "shield": [[.07,-.31,.07],[.156,-.235,.09],[.21,-.153,-.005],[.193,-.146,.117],[.138,-.155,.23]],
}


def normalize(x):
    lengths = np.linalg.norm(x, axis=-1, keepdims=True)
    if lengths.min() < 1e-6:
        raise ValueError("Degenerate elbow plane")
    return x / lengths


def frames(model):
    with model.open("rb") as stream:
        stream.seek(12)
        size, _ = struct.unpack("<II", stream.read(8))
        doc = json.loads(stream.read(size))
        stream.read(8)
        base = stream.tell()

        def values(clip, bone):
            channel = next(c for c in clip["channels"] if c["target"]["path"] == "rotation"
                           and doc["nodes"][c["target"]["node"]]["name"] == bone)
            a = doc["accessors"][clip["samplers"][channel["sampler"]]["output"]]
            view = doc["bufferViews"][a["bufferView"]]
            if a["count"] != 69 or a["type"] != "VEC4" or a["componentType"] != 5126:
                raise ValueError("Unexpected shoulder animation layout")
            stream.seek(base + view["byteOffset"] + a.get("byteOffset", 0))
            return Rotation.from_quat(np.frombuffer(stream.read(69*16), "<f4").reshape(69,4)).as_matrix()

        nodes = {node.get("name"): node for node in doc["nodes"]}
        result = {}
        for action in ("draw", "sheathe"):
            clip = next(c for c in doc["animations"] if c["name"] == "chr_weapon_"+action)
            phase = np.linspace(0, 1, 69)
            if action == "sheathe":
                phase = 1-phase
            torso = np.eye(3)
            for bone in ("Root","Hips","Spine","Chest","UpperChest"):
                torso = torso @ values(clip, bone)
            data = result[action] = {}
            for side, sign in [("Right",-1),("Left",1)]:
                shoulder = torso @ values(clip, side+"Shoulder")
                a,b = [np.linalg.norm(nodes[side+k]["translation"]) for k in ("LowerArm","Hand")]
                for reach, keys in REACH.items():
                    w = PchipInterpolator([0,.25,.40,.66,1], keys)(phase)
                    w[:,0] *= sign
                    r = np.linalg.norm(w,axis=1,keepdims=True)
                    if r.max() >= a+b or r.min() <= abs(a-b):
                        raise ValueError("Unreachable "+reach)
                    aim = w/r
                    pole = np.array([sign,-.88,-.52])
                    radius = (a*a - b*b + r*r)/(2*r)
                    offset = normalize(pole - (aim @ pole)[:,None]*aim)
                    elbow = radius*aim + np.sqrt(a*a-radius*radius)*offset
                    up, fore = normalize(elbow), normalize(w-elbow)
                    bend = normalize(np.cross(up,fore))
                    z = -sign*bend
                    upper = np.stack([np.cross(up,z),up,z],axis=2)
                    roll = .38 if reach=="back" else .72
                    x = -np.cos(roll)*bend - sign*np.sin(roll)*np.cross(fore,bend)
                    lower = np.stack([x,fore,np.cross(x,fore)],axis=2)
                    # The forearm bone's rest offset is not quite parallel to Y.
                    y = normalize(np.array(nodes[side+"Hand"]["translation"]))
                    correction = Rotation.from_rotvec([np.arctan2(-y[2],y[1]),0,0]).as_matrix()
                    lower = lower @ correction
                    for name, mat in [("UpperArm",shoulder.transpose(0,2,1)@upper),
                                      ("LowerArm",upper.transpose(0,2,1)@lower)]:
                        q = Rotation.from_matrix(mat).as_quat()
                        delta = np.abs(np.sum(q[1:]*q[:-1],axis=1))
                        if np.min(delta) < np.cos(np.deg2rad(5)):
                            raise ValueError(f"Discontinuous {side} {reach} {name}: {np.min(delta)}")
                        data.setdefault(reach,{})[side+name] = q.round(7).ravel().tolist()
        return result
