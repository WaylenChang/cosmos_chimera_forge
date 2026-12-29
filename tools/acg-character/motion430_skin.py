"""Render isolated Amemori skin with anatomical diagnostic colors, one CPU thread."""

# ruff: noqa: E402 -- set worker thread limits before loading numerical libraries.
import os

for key in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[key] = "1"

import argparse
import csv
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from human_deformation import read
import motion429_hands as h

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion430/skin"
FIT = ART / "astraArt18/fitting"
TRIAL = FIT / "motion430/amemori_sumiha.glb"
COLORS = np.array(
    [
        [192, 203, 219],
        [250, 158, 70],
        [73, 191, 248],
        [88, 211, 163],
        [202, 143, 242],
        [250, 126, 152],
    ]
)
W, H = 336, 196
BACKGROUND = (19, 28, 43)
# Single-threaded CPU z-buffer. Per-vertex attributes belong to a temporary readback.
C = r"""
typedef struct { float x,y,z,r,g,b; } Point;
int boot(void *a,int b,void *c){return 1;}
static float edge(Point a, Point b, float x, float y){return (b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x);}
static int lower(int a,int b) {return a<b?a:b;}
static int upper(int a,int b) {return a>b?a:b;}
__declspec(dllexport) void draw(unsigned char *image,float *z,int w,int h,Point *p,int *tri,int count){
 for (int i=0;i<count;i++){
  Point a=p[tri[3*i]],b=p[tri[3*i+1]],c=p[tri[3*i+2]];
  float det=edge(a,b,c.x,c.y);
  if(det<.001f && det>-.001f)continue;
  int x0=upper(0,lower(a.x,lower(b.x,c.x))),x1=lower(w-1,upper(a.x,upper(b.x,c.x))+1);
  int y0=upper(0,lower(a.y,lower(b.y,c.y))),y1=lower(h-1,upper(a.y,upper(b.y,c.y))+1);
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float u=edge(b,c,x+.5f,y+.5f)/det,v=edge(c,a,x+.5f,y+.5f)/det,k=1-u-v;
   if(u<0||v<0||k<0)continue;
   float depth=u*a.z+v*b.z+k*c.z;
   int j=y*w+x;
   if(depth<z[j])continue;
   z[j]=depth; image[3*j]=u*a.r+v*b.r+k*c.r;
   image[3*j+1]=u*a.g+v*b.g+k*c.g; image[3*j+2]=u*a.b+v*b.b+k*c.b;
  }
 }
}
"""


def renderer():
    name = "raster_" + sha256(C.encode()).hexdigest()[:12]
    cache = ART / "motion430/skin"
    src, dll = cache / (name + ".c"), cache / (name + ".dll")
    if not src.is_file():
        src.write_text(C)
    if not dll.is_file():
        zig = FIT / "zig97/ziglang/zig.exe"
        subprocess.run(
            [
                zig,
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
            cwd=cache,
            check=True,
        )
    raster = ctypes.CDLL(str(dll)).draw
    ptr, i = ctypes.c_void_p, ctypes.c_int
    raster.argtypes = [ptr, ptr, i, i, ptr, ptr, i]
    raster.restype = None
    return raster


def unit(v):
    return v / np.maximum(1e-11, np.linalg.norm(v, axis=-1, keepdims=True))


def surface(doc, arr, side):
    nodes = doc["nodes"]
    names = [nodes[j]["name"] for j in doc["skins"][0]["joints"]]
    mesh = next(n for n in nodes if n.get("name") == "Fitting surface")
    (prim,) = doc["meshes"][mesh["mesh"]]["primitives"]
    points, lookup, weights = [
        arr(prim["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")
    ]
    labels = np.array(
        [s.removeprefix(side) if s.startswith(side) else "" for s in names]
    )
    allowed = ["LowerArm", "UpperArm", "Hand"] + [
        d + link for d in h.DIGITS for link in h.LINKS
    ]
    owner = lookup[np.arange(len(lookup)), weights.argmax(axis=1)]
    mask = np.isin(labels[owner], allowed)
    faces = arr(prim["indices"]).reshape(-1, 3)
    ids, inverse = np.unique(faces[mask[faces].all(axis=1)], return_inverse=True)
    faces = np.ascontiguousarray(inverse.reshape(-1, 3), dtype=np.int32)
    groups = {}
    x = points[ids]
    for i in np.unique(lookup[ids]):
        w = (weights[ids] * (lookup[ids] == i)).sum(1)
        active = np.flatnonzero(w)
        if len(active):
            groups[names[i]] = (
                active,
                np.column_stack((x[active], np.ones(len(active)))) * w[active, None],
            )
    color = COLORS[
        [
            next((j + 1 for j, d in enumerate(h.DIGITS) if name.startswith(d)), 0)
            for name in labels[owner[ids]]
        ]
    ].astype(float)
    # Longitudinal guides turn with the actual bound skin, including blends at the wrist.
    arm = abs(x[:, 0]) < 0.517
    color[arm & (abs(x[:, 2]) < 0.005) & (x[:, 1] < 1.322)] = [59, 193, 220]
    color[arm & (abs(x[:, 2]) < 0.005) & (x[:, 1] > 1.322)] = [236, 144, 59]
    color[arm & (abs(x[:, 1] - 1.322) < 0.005) & (x[:, 2] > 0)] = [128, 125, 215]
    color[~arm & (labels[owner[ids]] == "Hand") & (x[:, 1] < 1.317)] = [121, 192, 202]
    return groups, faces, color, x


def posed(part, world, inv, key):
    groups, faces, color, x = part
    xyz = np.zeros_like(x, dtype=float)
    for n, (ids, vertices) in groups.items():
        xyz[ids] += vertices @ (world[n][key] @ inv[n])[:3].T
    a, b, c = [xyz[k] for k in faces.T]
    cross = np.cross(b - a, c - a)
    norm = np.column_stack(
        [
            np.bincount(faces.ravel(), weights=np.repeat(v, 3), minlength=len(x))
            for v in cross.T
        ]
    )
    edges = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    lo, hi = edges.T
    rest = np.linalg.norm(x[lo] - x[hi], axis=1)
    active = (rest > 0.001) & (abs(x[lo, 0]) > 0.30) & (abs(x[hi, 0]) < 0.544)
    ratio = np.linalg.norm(xyz[lo] - xyz[hi], axis=1)[active] / rest[active]
    return xyz, unit(norm), float(np.percentile(ratio, 99)), float(ratio.max())


def tile(raster, xyz, normals, part, right, front, target, width):
    z = unit(np.array(front, dtype=float))
    y = unit(np.cross(z, right))
    x = np.cross(y, z)
    axes = np.stack((x, -y, z), axis=1)
    uv = (xyz - target) @ axes
    scale = 2 * W / width
    uv[:, :2] = uv[:, :2] * scale + [W, H]
    normal = normals @ axes
    light = np.clip(normal @ [-0.41, -0.56, 0.72], 0, 1)
    shade = 0.44 + 0.49 * light + 0.10 * abs(normal[:, 2])
    data = np.ascontiguousarray(
        np.column_stack((uv, np.clip(part[2] * shade[:, None], 0, 255))),
        dtype=np.float32,
    )
    rgb = np.empty((2 * H, 2 * W, 3), dtype=np.uint8)
    rgb[:] = BACKGROUND
    depth = np.full((2 * H, 2 * W), -100, dtype=np.float32)
    faces = part[1]
    raster(
        rgb.ctypes.data,
        depth.ctypes.data,
        2 * W,
        2 * H,
        data.ctypes.data,
        faces.ctypes.data,
        len(faces),
    )
    return Image.fromarray(rgb).resize((W, H), Image.Resampling.LANCZOS)


def sample(raster, part, world, inv, side, key):
    sign = 1 if side == "Left" else -1
    hand = side + "Hand"
    elbow = side + "LowerArm"
    xyz, normals, p99, worst = posed(part, world, inv, key)
    wrist = world[hand][key, :3, 3]
    base = world[elbow][key, :3, 3]
    up = world[side + "UpperArm"][key, :3, 3]
    rot = (world[hand][key] @ inv[hand])[:3, :3]
    reach = rot[:, 0] * sign
    normal = -rot[:, 1]
    thumb = rot[:, 2]
    axis = unit(wrist - base)
    upper = unit(up - base)
    radial = np.cross(axis, upper)
    if np.linalg.norm(radial) < 0.03:
        radial = thumb
    cluster = xyz[abs(part[3][:, 0]) > 0.475]
    center = (cluster.min(0) + cluster.max(0)) / 2
    images = []
    args = (raster, xyz, normals, part)
    images.append(
        tile(*args, axis, unit(radial) + 0.14 * axis, wrist - 0.043 * axis, 0.452)
    )
    images.append(tile(*args, reach, normal + 0.18 * thumb, center, 0.292))
    images.append(tile(*args, reach, 0.95 * thumb - 0.47 * normal, center, 0.304))
    return images, p99, worst, normal


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/consola.ttf", size)


def build(raster, parts, name, times, world, inv, label, folder):
    cols = np.rint(np.linspace(0, len(times) - 1, 5)).astype(int)
    stride = W + 4
    sheet = Image.new("RGB", (126 + 5 * stride, 116 + 6 * (H + 4)), (11, 18, 30))
    pen = ImageDraw.Draw(sheet)
    pen.text((16, 10), name + "    /    " + label, font=font(23), fill="white")
    for j, (digit, color) in enumerate(zip(h.DIGITS, COLORS[1:])):
        pen.text((1040 + j * 149, 13), digit, fill=tuple(color), font=font(19))
    pen.text(
        (16, 44),
        "Arm skin   |   native bind guides    cyan: palm    orange: back    violet: thumb side    |    isolated LBS, no player modifiers",
        fill="#9fb4ca",
        font=font(16),
    )
    rows = []
    for i, k in enumerate(cols):
        pen.text(
            (126 + i * stride, 76),
            f"key {k:03d}   {times[k]:.3f}s",
            fill="#d7e3f7",
            font=font(17),
        )
        for s, side in enumerate(h.SIDES):
            views, p99, worst, normal = sample(raster, parts[side], world, inv, side, k)
            rows.append(
                dict(
                    clip=name,
                    side=side,
                    key=int(k),
                    seconds=float(times[k]),
                    p99_edge_ratio=p99,
                    max_edge_ratio=worst,
                    palm_x=normal[0],
                    palm_y=normal[1],
                    palm_z=normal[2],
                )
            )
            for j, (kind, view) in enumerate(zip(("ELBOW", "PALM", "RADIAL"), views)):
                y = 107 + (3 * s + j) * (H + 4)
                sheet.paste(view, (126 + i * stride, y))
                if i == 0:
                    pen.text((12, y + 70), side.upper(), fill="#dfebfc", font=font(20))
                    pen.text((12, y + 100), kind, fill="#86acbc", font=font(17))
    sheet.save(folder / (name + ".jpg"), quality=92, subsampling=0)
    return rows


def sheets(index):
    folder = OUT / "contact"
    folder.mkdir(exist_ok=True)
    for group in sorted({row["group"] for row in index}):
        names = sorted(row["clip"] for row in index if row["group"] == group)
        for offset in range(0, len(names), 6):
            clips = names[offset : offset + 6]
            sheet = Image.new("RGB", (1480, 282 * len(clips)), (9, 15, 24))
            pen = ImageDraw.Draw(sheet)
            for j, name in enumerate(clips):
                y = 282 * j
                pen.text((5, y + 2), "L   " + name, fill="#f2cf82", font=font(17))
                pen.text((750, y + 2), "R   " + name, fill="#76e1f8", font=font(17))
                with Image.open(OUT / "views" / (name + ".jpg")) as frame:
                    for side in range(2):
                        top = 107 + 600 * side
                        view = frame.crop((126, top, 1826, top + 600))
                        sheet.paste(
                            view.resize((731, 258), Image.Resampling.LANCZOS),
                            (749 * side, y + 23),
                        )
            sheet.save(
                folder / f"{group}_{offset // 6 + 1:02d}.jpg", quality=92, subsampling=0
            )


def main():
    global TRIAL, OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", default=[])
    parser.add_argument(
        "--sheets",
        action="store_true",
        help="Repack existing full diagnostic views only.",
    )
    parser.add_argument("--study", choices=["430", "432"], default="430")
    options = parser.parse_args()
    TRIAL = FIT / ("motion" + options.study) / "amemori_sumiha.glb"
    OUT = ART / ("motion" + options.study) / "skin"
    OUT.mkdir(exist_ok=True, parents=True)
    index = json.loads((OUT.parent / "trial.json").read_bytes())
    labels = {row["clip"]: row for row in index}
    if len(index) != 93 or len(labels) != 93 or not all(r["trial"] for r in index):
        raise ValueError("Invalid skin selection")
    wanted = set(options.only or labels)
    if not wanted <= labels.keys():
        raise ValueError(wanted - labels.keys())
    raw, doc, arr = read(TRIAL)
    digest = sha256(raw).hexdigest()
    if (
        digest
        != json.loads((TRIAL.parent / (options.study + ".json")).read_bytes())[
            "inputs"
        ][TRIAL.name]
    ):
        raise ValueError("Manifest drift")
    if options.sheets:
        if (
            options.only
            or json.loads((OUT / "summary.json").read_bytes())["model_sha256"] != digest
        ):
            raise ValueError("Run the complete render first")
        sheets(index)
        return
    raster = renderer()
    parts = {side: surface(doc, arr, side) for side in h.SIDES}
    order, inv, _ = h.rig(doc, arr)
    nodes = doc["nodes"]
    parent = {j: i for i, n in enumerate(nodes) for j in n.get("children", [])}

    def include(i):
        if i in parent:
            include(parent[i])
        key = nodes[i]["name"]
        order[key] = (i, nodes[parent[i]]["name"] if i in parent else None)

    for i in doc["skins"][0]["joints"]:
        if any(nodes[i]["name"] in part[0] for part in parts.values()):
            include(i)
    folder = OUT / ("probe" if options.only else "views")
    folder.mkdir(exist_ok=True)
    start = time.monotonic()
    records = []
    done = set()
    for name, t, data in h.clips(doc, arr, order):
        if name not in wanted:
            continue
        if name in done or len(t) != labels[name]["keys"]:
            raise ValueError(name)
        world = h.pose(doc["nodes"], order, data, len(t))
        records.extend(
            build(
                raster,
                parts,
                name,
                t,
                world,
                inv,
                options.study + " " + labels[name]["group"],
                folder,
            )
        )
        done.add(name)
        if len(done) % 10 == 0 or len(done) == 1:
            print(
                len(done),
                len(wanted),
                name,
                round(time.monotonic() - start, 1),
                flush=True,
            )
    if wanted != done:
        raise ValueError(wanted - done)
    with (folder.parent / ("probe.csv" if options.only else "samples.csv")).open(
        "w", encoding="utf8", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    summary = dict(
        model_sha256=digest,
        clips=len(done),
        samples=len(records),
        seconds=round(time.monotonic() - start, 1),
        isolated=True,
        player_overlays=False,
    )
    (folder.parent / ("probe.json" if options.only else "summary.json")).write_text(
        json.dumps(summary, indent=2)
    )
    if not options.only:
        sheets(index)
    print(summary)


if __name__ == "__main__":
    main()
