"""Independent Amemori 431 and 435 wood axe / character mesh audit. No playback writes."""

# ruff: noqa: E402 -- set worker thread limits before loading numerical libraries.
import os

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import base64
import csv
import ctypes
import json
import subprocess
from hashlib import sha256
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as skin
import motion429_hands as h
from human_deformation import read

CACHE = skin.ART / "motion431/contact"
OUT = CACHE
STAGE = skin.FIT / "motion431"
MODEL = STAGE / "amemori_sumiha.glb"
VIEW = OUT.parent / "chop/views/chr_gather_chop.json"

REVISION = 431
DIVISIONS = 2


def inputs():
    raw, doc, arr = read(MODEL)
    js = (STAGE / "studio.js").read_bytes()
    meta = json.loads((STAGE / "431.json").read_bytes())["inputs"]
    if sha256(js).hexdigest() != meta["studio.js"]:
        raise ValueError("431 player drift")
    digest = sha256(raw).hexdigest()
    if REVISION == 431 and digest != meta[MODEL.name]:
        raise ValueError("431 asset drift")
    prop = json.loads(js.split(b"const axeData431=")[1].split(b";", 1)[0])
    points = (
        np.frombuffer(base64.b64decode(prop["position"]), dtype="<f4")
        .reshape(-1, 3)
        .astype(float)
    )
    faces = (
        np.frombuffer(base64.b64decode(prop["index"]), dtype="<u2")
        .reshape(-1, 3)
        .astype(np.int32)
    )
    colors = np.frombuffer(base64.b64decode(prop["color"]), dtype="<f4").reshape(-1, 3)
    steel = colors[faces][:, :, 2].mean(axis=1) > 0.3
    if not np.array_equal(np.where(steel)[0], np.arange(120, 168)):
        raise ValueError("Axe face groups changed")
    frames = json.loads(VIEW.read_bytes())["frames"] if REVISION == 431 else []
    mount = np.array(prop["mount"]).reshape(4, 4).T
    order, inv, tips = h.rig(doc, arr)
    nodes = doc["nodes"]
    parents = {j: i for i, n in enumerate(nodes) for j in n.get("children", [])}

    def include(i):
        if i in parents:
            include(parents[i])
        order[nodes[i]["name"]] = (
            i,
            nodes[parents[i]]["name"] if i in parents else None,
        )

    for j in doc["skins"][0]["joints"]:
        include(j)
    name, t, data = next(
        row for row in h.clips(doc, arr, order) if row[0] == "chr_gather_chop"
    )
    if len(t) not in (33, 129) or not np.allclose(
        t, np.linspace(0, 32 / 30, len(t)), atol=1e-7
    ):
        raise ValueError("Unexpected chop timing")
    if REVISION == 431 and (
        len(t) != 33
        or len(frames) != 32
        or not np.allclose(t[:-1], [r["time"] for r in frames])
    ):
        raise ValueError("Reference capture timing mismatch")
    grid = np.interp(
        np.linspace(0, len(t) - 1, 32 * DIVISIONS + 1), np.arange(len(t)), t
    )
    for key, val in list(data.items()):
        if key[1] == "rotation":
            data[key] = Slerp(t, R.from_quat(val))(grid).as_quat()
        else:
            data[key] = np.stack([np.interp(grid, t, v) for v in val.T], axis=1)
    world = h.pose(nodes, order, data, len(grid))
    axe = world["RightHand"] @ mount
    errors = {}
    for key, mat in [
        ("axe", axe),
        ("left", world["LeftHand"]),
        ("right", world["RightHand"]),
    ]:
        if frames:
            player = (
                np.array([r[key] for r in frames]).reshape(-1, 4, 4).transpose(0, 2, 1)
            )
            errors[key] = float(abs(player - mat[:-1:DIVISIONS]).max())
    if errors and max(errors.values()) > 1e-5:
        raise ValueError("431 viewer matrix mismatch")
    print(
        "GLB", digest, "samples", len(grid), "player matrix errors", errors, flush=True
    )
    metrics = h.measure(name, grid, data, world, order, inv, tips, {})
    joints = [nodes[i]["name"] for i in doc["skins"][0]["joints"]]
    return (
        doc,
        arr,
        world,
        inv,
        grid,
        joints,
        parents,
        axe,
        points,
        faces,
        metrics,
        errors,
        digest,
    )


# Triangle distance over both sets of vertices, both sets of crossing edges and
# all nine edge pairs. Exact distance to the closed triangles within float64 error.
C = r"""
int boot(void *a,int b,void *c){return 1;}
typedef struct {double x,y,z;} V;
typedef struct {V a,b,c;} Tri;
typedef struct {V lo,hi;} Box;
static double minv(double x,double y){return x<y?x:y;}
static double maxv(double x,double y){return x>y?x:y;}
static double clip(double x){return minv(1,maxv(0,x));}
static V sub(V a,V b){ return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static V add(V a,V b,double k){ return (V){a.x+k*b.x,a.y+k*b.y,a.z+k*b.z};}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cross(V a,V b){return (V){a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-b.x*a.y};}
static V lo(V a,V b){return (V){minv(a.x,b.x),minv(a.y,b.y),minv(a.z,b.z)};}
static V hi(V a,V b){return (V){maxv(a.x,b.x),maxv(a.y,b.y),maxv(a.z,b.z)};}
static Box bounds(Tri t){return (Box){lo(t.a,lo(t.b,t.c)),hi(t.a,hi(t.b,t.c))};}
static double dist(Box a,Box b){
 V d=hi((V){0,0,0},hi(sub(a.lo,b.hi),sub(b.lo,a.hi)));
 return dot(d,d);
}
static double seg(V a,V b,V c,V d){
 V u=sub(b,a),v=sub(d,c),r=sub(a,c);
 double m=dot(u,u),n=dot(v,v),h=dot(u,v),j=dot(u,r),k=dot(v,r),den=m*n-h*h;
 double s=den>0?clip((h*k-j*n)/den):0,t=n>0?clip((h*s+k)/n):0;
 if(m>0)s=clip((h*t-j)/m);
 V z=add(add(r,u,s),v,-t);return dot(z,z);
}
static double projected(V a,Tri t){
 V u=sub(t.b,t.a),v=sub(t.c,t.a),r=sub(a,t.a),z=cross(u,v);
 double h=dot(z,z),x=dot(cross(r,v),z),y=dot(cross(u,r),z);
 if(h<=0||x<0||y<0||x+y>h)return 1e10;
 double k=dot(z,r);return k*k/h;
}
static int pierce(V a,V b,Tri t){
 V u=sub(t.b,t.a),v=sub(t.c,t.a),r=sub(a,t.a),d=sub(b,a),p=cross(d,v),q=cross(r,u);
 double det=dot(u,p);
 if(det==0)return 0;
 double x=dot(r,p)/det,y=dot(d,q)/det,k=dot(v,q)/det;
 return x>=0&&y>=0&&x+y<=1&&k>=0&&k<=1;
}
static double tri(Tri a,Tri b){
 V p[4]={a.a,a.b,a.c,a.a},q[4]={b.a,b.b,b.c,b.a};
 double best=1e10;
 for(int i=0;i<3;i++){
  if(pierce(p[i],p[i+1],b)||pierce(q[i],q[i+1],a))return 0;
  best=minv(best,minv(projected(p[i],b),projected(q[i],a)));
  for(int j=0;j<3;j++)best=minv(best,seg(p[i],p[i+1],q[j],q[j+1]));
 }
 return best;
}
__declspec(dllexport) void measure(V *p,int *ix,int *id,int n,Tri *tool,int count,double *out){
 Box boxes[168],all=bounds(tool[0]);
 for(int i=0;i<count;i++){
  boxes[i]=bounds(tool[i]);
  all.lo=lo(all.lo,boxes[i].lo);all.hi=hi(all.hi,boxes[i].hi);
 }
 for(int i=0;i<n;i++){
  double *row=out+4*id[i];
  Tri t={p[ix[3*i]],p[ix[3*i+1]],p[ix[3*i+2]]};
  Box b=bounds(t);
  if(dist(b,all)>row[0])continue;
  for(int j=0;j<count;j++){
   if(dist(b,boxes[j])>row[0])continue;
   double d=tri(t,tool[j]);
   if(d<row[0]){row[0]=d;row[1]=i;row[2]=j;}
   if(d<=1e-20){row[3]++;break;}
  }
 }
}
"""


def binary():
    CACHE.mkdir(exist_ok=True, parents=True)
    base = CACHE / ("distance_" + sha256(C.encode()).hexdigest()[:12])
    src, dll = base.with_suffix(".c"), base.with_suffix(".dll")
    if not dll.exists():
        src.write_text(C)
        subprocess.run(
            [
                skin.FIT / "zig97/ziglang/zig.exe",
                "cc",
                "-shared",
                "-nostdlib",
                "-O3",
                "-fno-stack-protector",
                "-Wl,--entry,boot",
                src,
                "-o",
                dll,
            ],
            check=True,
            cwd=CACHE,
        )
    check = ctypes.CDLL(str(dll)).measure
    p, i = ctypes.c_void_p, ctypes.c_int
    check.argtypes = [p, p, p, i, p, i, p]
    check.restype = None

    def measure(points, faces, group, tool, n):
        assert (
            points.flags.c_contiguous
            and points.dtype == np.float64
            and points.shape[1] == 3
        )
        assert (
            faces.flags.c_contiguous and faces.dtype == np.int32 and faces.shape[1] == 3
        )
        assert (
            group.flags.c_contiguous
            and group.dtype == np.int32
            and len(group) == len(faces)
        )
        assert 1 <= len(tool) <= 168 and tool.shape[1:] == (3, 3)
        tool = np.ascontiguousarray(tool, dtype=float)
        out = np.zeros((n, 4))
        out[:, 0] = 1e6
        check(
            points.ctypes.data,
            faces.ctypes.data,
            group.ctypes.data,
            len(faces),
            tool.ctypes.data,
            len(tool),
            out.ctypes.data,
        )
        return out

    points = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    for off, d in [([0, 0, 0.4], 0.4), ([1.3, 0, 0], 0.3), ([0, 0, 0], 0), (None, 0)]:
        tool = (
            points + off
            if off
            else np.array([[0.3, 0.2, -0.5], [0.3, 0.2, 0.5], [0.7, 0.2, 0.5]])
        )
        metric = measure(
            points,
            np.array([[0, 1, 2]], np.int32),
            np.zeros(1, np.int32),
            tool[None],
            1,
        )
        assert np.isclose(metric[0, 0], d * d)
    return measure


GROUPS = [
    "Head",
    "Shoulders",
    "UpperArm",
    "Forearm",
    "LeftHand",
    "RightHand",
    "Body",
    "Face",
    "Hair",
    "Ornament",
    "Top",
    "Sleeves",
    "GlovesWatch",
    "Sash",
    "Skirt",
    "Gear",
    "Legs",
    "Boots",
    "Pack",
    "Harness",
    "Finish",
]


def classify(joint):
    if joint in ("Head", "Neck"):
        return 0
    if "Shoulder" in joint:
        return 1
    if "UpperArm" in joint:
        return 2
    if "LowerArm" in joint or "ArmSection" in joint:
        return 3
    if any(d in joint for d in (*h.DIGITS, "Hand")):
        return 4 if joint.startswith("Left") else 5
    return 6


def mesh(doc, arr, joints, parents):
    coords, weights, indices, faces, group, owner = [], [], [], [], [], []
    lut = np.array([classify(k) for k in joints])
    count = 0
    for i, node in enumerate(doc["nodes"]):
        if "mesh" not in node:
            continue
        assert node["skin"] == 0
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            pt, w, j = [
                arr(p["attributes"][attr])
                for attr in ("POSITION", "WEIGHTS_0", "JOINTS_0")
            ]
            f = arr(p["indices"]).reshape(-1, 3).astype(np.int32)
            if node["name"] == "Fitting surface":
                labels = lut[j[np.arange(len(j)), w.argmax(axis=1)]]
                # Include the proximal upper-arm skin and deltoid cap in the shoulder zone.
                labels[
                    (np.abs(pt[:, 0]) < 0.186)
                    & (np.abs(pt[:, 0]) > 0.102)
                    & (pt[:, 1] > 1.238)
                    & (pt[:, 1] < 1.404)
                ] = 1
                dominant = labels[f]
                ids = np.where(
                    dominant[:, 1] == dominant[:, 2], dominant[:, 1], dominant[:, 0]
                )
            else:
                parent = doc["nodes"][parents[i]]["name"]
                ids = np.full(len(f), int(parent[:2]) + 6)
            coords.append(pt)
            weights.append(w)
            indices.append(j)
            group.append(ids)
            owner.append(np.full(len(f), i))
            faces.append(f + count)
            count += len(pt)
    x = np.concatenate(coords).astype(float)
    w = np.concatenate(weights)
    ix = np.concatenate(indices)
    order = np.argsort(ix.ravel())
    influences = []
    for ids in np.split(order, np.flatnonzero(np.diff(ix.ravel()[order])) + 1):
        joint = joints[ix.ravel()[ids[0]]]
        ids = ids[w.ravel()[ids] > 0]
        if len(ids):
            vid = ids // w.shape[1]
            q = np.column_stack((x[vid], np.ones(len(vid)))) * w.ravel()[ids, None]
            if len(np.unique(vid)) != len(vid):
                raise ValueError("Duplicate weights")
            influences.append((joint, vid, q))

    def transform(mats):
        out = np.zeros_like(x)
        for name, vid, q in influences:
            out[vid] += q @ mats[name][:3].T
        return out

    f, g, own = (
        np.concatenate(faces),
        np.concatenate(group).astype(np.int32),
        np.concatenate(owner),
    )
    print("mesh", f.shape, count, f.min(), f.max(), np.bincount(g), flush=True)
    assert f.max() < count and f.min() >= 0 and set(g) == set(range(len(GROUPS)))
    return transform, f, g, own


def reverse(doc, arr, world, inv, axe, x, ix, transform, f, g, own, worst):
    # Use the same local diagnostic libraries for both revisions.
    skin.OUT = CACHE
    raster = skin.renderer()
    palette = np.array(
        [
            [248, 196, 177],
            [255, 144, 112],
            [243, 193, 159],
            [242, 180, 159],
            [96, 212, 239],
            [146, 232, 185],
            [239, 196, 170],
            [214, 138, 123],
            [140, 106, 171],
            [248, 112, 157],
            [139, 158, 206],
            [203, 193, 177],
            [98, 137, 181],
            [169, 90, 123],
            [154, 104, 157],
            [115, 142, 158],
            [172, 141, 165],
            [132, 156, 183],
            [146, 107, 96],
            [208, 149, 97],
            [167, 113, 95],
        ]
    )
    handparts = {side: skin.surface(doc, arr, side) for side in h.SIDES}

    def prep(p, faces, c):
        edges = np.cross(
            p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]]
        )
        n = np.column_stack(
            [
                np.bincount(faces.ravel(), weights=np.repeat(q, 3), minlength=len(p))
                for q in edges.T
            ]
        )
        return p, skin.unit(n), (None, np.ascontiguousarray(faces, dtype=np.int32), c)

    def shot(pos, faces, groups, k):
        tool = x @ axe[k, :3, :3].T + axe[k, :3, 3]
        ids, ind = np.unique(faces, return_inverse=True)
        c = np.zeros((len(ids), 3))
        c[ind.ravel()] = np.repeat(palette[groups], 3, axis=0)
        c = np.vstack(
            (c, np.repeat([[249, 172, 56], [134, 239, 250]], [360, 144], axis=0))
        )
        return prep(
            np.concatenate([pos[ids], tool]),
            np.concatenate([ind.reshape(-1, 3), ix + len(ids)]),
            c,
        )

    keys = sorted(set([0, 9, 14.5, 17, 20, 23, 31]))
    sheet = Image.new("RGB", (5 * 340, len(keys) * 221), (10, 16, 26))
    pen = ImageDraw.Draw(sheet)
    # Body-only crop preserves the wrists. Dressed crop includes accessories at their GLB skin pose.
    use = (g >= 1) & (g <= 5)
    for row, frame in enumerate(keys):
        k = int(frame * DIVISIONS)
        pos = transform({b: world[b][k] @ inv[b] for b in inv})
        dressed = shot(pos, f, g, k)
        bare = shot(pos, f[use], g[use], k)
        head = world["Head"][k, :3, 3]
        hands = (world["LeftHand"][k, :3, 3] + world["RightHand"][k, :3, 3]) * 0.5
        focus = 0.56 * head + 0.44 * hands
        grip = axe[k, :3, :3]
        normal = grip[:, 0]
        direction = grip[:, 1]
        front = np.array([-0.8, 0.3, -1])
        args = [
            ("Reverse", dressed, np.cross([0, 1, 0], front), front, focus, 2.12),
            ("Opposite side", dressed, [0, 0, 1], [-1, 0, 0], focus, 1.86),
            ("Overhead", dressed, [1, 0, 0], [0, 1, 0], focus, 1.5),
            (
                "Face clearance",
                dressed,
                [0, 0, 1],
                [-1, 0.26, -0.19],
                head + [0, 0.04, 0.03],
                0.88,
            ),
            ("Bare grip", bare, direction, normal, hands, 0.72),
        ]
        for col, (label, piece, right, front, center, w) in enumerate(args):
            tile = skin.tile(
                raster, *piece, np.asarray(right, dtype=float), front, center, w
            )
            pen.text(
                (340 * col + 4, row * 221 + 3),
                f"k{frame:g}   {label}",
                font=skin.font(16),
                fill="white",
            )
            sheet.paste(tile, (340 * col, row * 221 + 23))
    sheet.save(OUT / "reverse.jpg", quality=94, subsampling=0)
    folder = OUT / "wrists"
    folder.mkdir(exist_ok=True)
    for subset in [[0, 16, 32, 40, 46], [32, 36, 40, 42, 44]]:
        t = np.array(subset)
        reduced = {bone: mat[t * (DIVISIONS // 2)] for bone, mat in world.items()}
        skin.build(
            raster,
            handparts,
            "chop_keys_" + "_".join(str(i // 2) for i in subset),
            t / 60,
            reduced,
            inv,
            f"{REVISION} isolated skin",
            folder,
        )


def wrist_components(world, inv, grid):
    # Positive palm flexion and positive thumb-side deviation in the forearm bind frame.
    rows = []
    for side, sign in zip(h.SIDES, (1, -1)):
        hand, fore = side + "Hand", side + "LowerArm"
        relative = np.linalg.inv(world[fore] @ inv[fore]) @ (world[hand] @ inv[hand])
        reach = relative[:, :3, 0] * sign
        flex = np.rad2deg(np.arctan2(-reach[:, 1], sign * reach[:, 0]))
        radial = np.rad2deg(
            np.arctan2(reach[:, 2], np.linalg.norm(reach[:, :2], axis=1))
        )
        for i, t in enumerate(grid):
            rows.append(
                dict(
                    key=i / DIVISIONS,
                    seconds=t,
                    side=side,
                    palmar_deg=flex[i],
                    radial_deg=radial[i],
                )
            )
    with (OUT / "wrist_components.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--wrist-only", action="store_true", help="Write wrist angle components only."
    )
    parser.add_argument(
        "--views", action="store_true", help="Refresh views after contact measurements"
    )
    global OUT, MODEL, REVISION, DIVISIONS
    parser.add_argument("--revision", choices=[431, 435], type=int, default=431)
    parser.add_argument("--divisions", choices=[2, 4, 8], type=int)
    parser.add_argument("--metrics-only", action="store_true")
    options = parser.parse_args()
    REVISION = options.revision
    if REVISION == 435:
        MODEL = skin.ART / "motion435/chop/character.glb"
    DIVISIONS = options.divisions or (2 if REVISION == 431 else 4)
    if REVISION == 435 and DIVISIONS < 4:
        parser.error("435 requires at least four subdivisions.")
    OUT = skin.ART / f"motion{REVISION}/contact"
    if DIVISIONS != (2 if REVISION == 431 else 4):
        OUT = OUT / f"divisions{DIVISIONS}"
    OUT.mkdir(parents=True, exist_ok=True)
    doc, arr, world, inv, grid, joints, parents, axe, x, ix, metrics, errors, digest = (
        inputs()
    )
    wrist_components(world, inv, grid)
    if options.wrist_only:
        return
    measure = binary()
    transform, f, g, own = mesh(doc, arr, joints, parents)
    if options.views:
        summary = json.loads((OUT / "summary.json").read_bytes())
        if (
            summary.get("model_sha256", digest if REVISION == 431 else None) != digest
            or summary["samples"] != len(grid)
            or summary["manifest"]
            != json.loads((STAGE / "431.json").read_bytes())["inputs"]
        ):
            raise ValueError("Recompute changed 431 contacts first")
        reverse(
            doc, arr, world, inv, axe, x, ix, transform, f, g, own, summary["closest"]
        )
        return
    inverse = np.linalg.inv(axe)
    mats = {k: inverse @ world[k] @ inv[k] for k in joints}
    rows = []
    reuse = {}
    if REVISION == 435 and DIVISIONS == 8:
        prior = OUT.parent / "summary.json"
        if prior.exists():
            meta = json.loads(prior.read_bytes())
            if (
                meta.get("model_sha256") == digest
                and meta.get("divisions") == 4
                and meta.get("manifest")
                == json.loads((STAGE / "431.json").read_bytes())["inputs"]
            ):
                with (prior.parent / "contacts.csv").open(
                    encoding="utf-8-sig", newline=""
                ) as fp:
                    for r in csv.DictReader(fp):
                        for field in ["key", "seconds", "min_mm"]:
                            r[field] = float(r[field])
                        for field in ["character_tri", "axe_tri", "touch_faces"]:
                            r[field] = int(r[field])
                        reuse.setdefault(int(round(r["key"] * 8)), []).append(r)
    for key, t in enumerate(grid):
        if key in reuse and key % 2 == 0:
            cached = reuse[key]
            assert len(cached) == 2 * len(GROUPS)
            assert all(
                abs(r["seconds"] - t) < 1e-8 and r["key"] == key / 8 for r in cached
            )
            rows.extend(cached)
            if key % 32 == 0:
                print(
                    key,
                    "of",
                    len(grid) - 1,
                    "including matched 120 Hz sample cache",
                    flush=True,
                )
            continue
        pos = transform({name: m[key] for name, m in mats.items()})
        for what, tri, off in [("Handle", ix[:120], 0), ("Head", ix[120:], 120)]:
            values = measure(pos, f, g, x[tri], len(GROUPS))
            for group, (dist, face, tid, hits) in zip(GROUPS, values):
                rows.append(
                    dict(
                        key=key / DIVISIONS,
                        seconds=t,
                        axe=what,
                        group=group,
                        min_mm=round(float(np.sqrt(dist)) * 1000, 5),
                        touch_faces=int(hits),
                        node=doc["nodes"][own[int(face)]]["name"],
                        character_tri=int(face),
                        axe_tri=int(tid) + off,
                    )
                )
        if key % 16 == 0:
            print(key, "of", len(grid) - 1, flush=True)
    with (OUT / "contacts.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    worst = []
    for group in GROUPS:
        for what in ["Handle", "Head"]:
            subset = [r for r in rows if r["group"] == group and r["axe"] == what]
            a = min(subset, key=lambda r: (r["min_mm"], -r["touch_faces"]))
            worst.append(
                dict(a, samples_with_contact=sum(r["touch_faces"] > 0 for r in subset))
            )
            print(group, what, a["key"], a["min_mm"], a["touch_faces"], a["node"])
    wrist = [
        {k: v for k, v in row.items() if k.startswith(("wrist", "forearm", "side"))}
        for row in metrics
    ]
    (OUT / "summary.json").write_text(
        json.dumps(
            dict(
                closest=worst,
                wrists=wrist,
                errors=errors,
                triangles=len(f),
                samples=len(grid),
                model_sha256=digest,
                revision=REVISION,
                divisions=DIVISIONS,
                manifest=json.loads((STAGE / "431.json").read_bytes())["inputs"],
            ),
            indent=2,
            default=float,
        ),
        encoding="utf8",
    )
    if not options.metrics_only:
        reverse(doc, arr, world, inv, axe, x, ix, transform, f, g, own, worst)


if __name__ == "__main__":
    main()
