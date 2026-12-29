"""Compare contact samples on identical times, model, and outfit."""

import json
from cloth166 import room, base, digest


def paired(previous, current):
    def read(d, name):
        return json.loads((d / name).read_bytes())

    for d in (previous, current):
        files = read(d, "served.json")
        if files["studio.js"] != digest(d / "studio.js"):
            raise ValueError(d)
        if files["amemori_sumiha-astra_fit.glb"] != digest(room / "amemori_sumiha.glb"):
            raise ValueError("Model drift")
    if read(previous, "mount.json") != read(current, "mount.json"):
        raise ValueError("Outfit drift")
    results = {}
    for before, after in zip(
        read(previous, "result.json"), read(current, "result.json"), strict=True
    ):
        if before["id"] != after["id"]:
            raise ValueError("Clip mismatch")
        changes = []
        for i, (x, y) in enumerate(zip(before["rows"], after["rows"], strict=True)):
            if x["t"] != y["t"]:
                raise ValueError("Clock mismatch")
            for panel, (a, b) in enumerate(zip(x["hits"], y["hits"], strict=True)):
                if a or b:
                    changes.append(
                        dict(step=i, panel=panel, before=len(a), after=len(b))
                    )
        results[before["name"]] = changes
        print(
            before["name"],
            [(r["step"], r["panel"], r["before"], r["after"]) for r in changes],
        )
    (current / "paired.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    paired(base / "arc", room / "axial")
