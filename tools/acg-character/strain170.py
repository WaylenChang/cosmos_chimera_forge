"""Compare the sleeve strain of each material panel at matched times."""
import json
from cloth170 import room, base
from paired166 import paired


def compare(previous, current):
    paired(previous, current)
    old, new = [json.loads((d / "result.json").read_bytes()) for d in (previous, current)]
    changes = []
    for a, b in zip(old, new, strict=True):
        for i, (x, y) in enumerate(zip(a["rows"], b["rows"], strict=True)):
            if x["bottoms"] != y["bottoms"]:
                raise ValueError("Skirt or cord changed")
            for j, (p, q) in enumerate(zip(x["strain"], y["strain"], strict=True)):
                if p == q:
                    continue
                changes.append(dict(clip=a["name"], step=i, panel=j, before=p, after=q,
                    areaDelta=abs(q[2])-abs(p[2]), widthDelta=max(map(abs,q[:2]))-max(map(abs,p[:2])),
                    reversalDelta=q[3]-p[3]))
    (current / "strain_changes.json").write_text(json.dumps(changes, indent=2))
    for k in ("areaDelta", "widthDelta", "reversalDelta"):
        for sign in (1,-1):
            rows=[r for r in changes if sign*r[k]>1e-6]
            if not rows:
                continue
            r=max(rows,key=lambda x:sign*x[k])
            print(k,len(rows),r["clip"],r["step"],r["panel"],round(r[k],3))
    print("Total changed panel samples", len(changes))


if __name__ == "__main__":
    compare(base / "fused", room / "compression")
