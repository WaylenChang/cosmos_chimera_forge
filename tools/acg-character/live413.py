"""One live interval through the unchanged 412 timing harness."""
import json
from measure328 import read, run
from perf407 import score
from stage413 import ROOM, check, release


def counters(code, probe, out):
    hook = "const metrics=()=>({"
    release.require(probe.count(hook) == 1, "Timing probe drift")
    return code.replace(hook, hook + "transfer:{...window.transfer413},stage412:{...window.fitStats412},")


def measure(room, cameras):
    path = run(True, False, room, True, counters)
    return summarize(path, cameras)


def summarize(path, cameras):
    marks = read(path, "result")["marks"]
    a, b = marks[0], marks[-1]
    result = score(path, cameras)
    for field in ("lowerStart413", "sleeveStart", "waist350", "material350", "sleeveJoin", "skirt", "render"):
        result[field] = (b.get(field, 0) - a.get(field, 0)) / result["count"]
    for key in ("transfer", "worker", "finish", "stage412", "thigh"):
        result[key] = {k: (v - a[key][k]) / result["count"] for k, v in b[key].items()}
    print(json.dumps(result), flush=True)
    return result


if __name__ == "__main__":
    check(live=True)
    measure(ROOM, {})
