"""Compare named buffers independently of asynchronous traversal order."""

import sys
from motion812_stage import HOME, OUT, read, write


def compare(control, trial):
    a, b = (read(HOME / folder / "vertex.json") for folder in (control, trial))
    assert len(a) == len(b) == 37
    checks = ["i", "name", "meshes", "bones", "positions", "byName", "body", "done"]
    r = {k: sum(x[k] == y[k] for x, y in zip(a, b)) for k in checks}
    r.update(control=control, trial=trial, meshesPerTick=a[0]["meshes"])
    r["mismatches"] = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x["detail"] is not None:
            assert sorted(x["detail"]) == sorted(y["detail"]), i
        if x["bones"] != y["bones"] or x["byName"] != y["byName"]:
            r["mismatches"].append(i)
        for row in (x, y):
            assert row["i"] == i and row["body"] == i and row["done"] == [i + 1] * 3
            assert row["name"] == "chr_walk" and row["meshes"] == 439
    write(OUT / "parity.json", r)
    print(r)
    assert not r["mismatches"]


if __name__ == "__main__":
    compare(*sys.argv[1:])
