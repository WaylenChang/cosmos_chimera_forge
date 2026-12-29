"""Exercise the actual gait buttons during a timed 1x interval."""

from unittest.mock import patch
import stage427
import time415
import measure328
from measure328 import read


def live():
    def run(candidate, parity, room, strip, paired):
        def inject(code, probe, out):
            src = paired(code, probe, out)

            def once(old, new):
                nonlocal src
                assert src.count(old) == 1, old
                src = src.replace(old, new)

            once("clip!==v.clip", "!['chr_run','chr_walk'].includes(v.clip.name)")
            once("let last=0;", "let last=0,next=60;const inputs=[];")
            once(
                "marks.push({now,",
                """if(marks.length===next){
              const id=v.clip.name==='chr_walk'?'run':'walk';
              const btn=buttons['motion-'+id];
              if(!btn)throw Error('Missing gait '+id);
              btn.click();
              if(views[0]!==v||v.clip.name!=='chr_'+id||!v.gait427)throw Error('Gait rebuilt');
              inputs.push([marks.length,id]);next+=60;
            }marks.push({now,gait:v.clip.name,weight:v.gait427?.weight??0,""".replace(
                    "\n", " "
                ),
            )
            once(
                "return {marks,warmInfo,start,end:snapshot()",
                "return {inputs,marks,warmInfo,start,end:snapshot()",
            )
            return src

        return measure328.run(candidate, parity, room, strip, inject)

    with patch.object(time415, "run", run), patch.object(time415, "summary", summary):
        return time415.measure(stage427.ROOM, "walk", 20000, 96, insets=True)


def summary(folder, action="walk", *, insets=True):
    """Separate zero-time UI redraws from renders with a new simulation tick."""
    import json

    assert read(folder, "served")["studio.js"] == stage427.release.digest(
        stage427.ROOM / "studio.js"
    )
    r = read(folder, "result")
    assert r["view"] == [1160, 820, 1] and r["clip"] == "chr_" + action
    assert read(folder, "mount") == read(
        stage427.base.ROOM / "match1798255181689677700", "mount"
    )
    marks = r["marks"]
    a, b = marks[0], marks[-1]
    seconds = (b["now"] - a["now"]) / 1000
    triggers = dict(r["inputs"])
    assert len(triggers) >= 2
    by_step = {}
    redraws = []
    intervals = []
    last = a
    for i, (x, y) in enumerate(zip(marks, marks[1:])):
        advance = y["steps"] - x["steps"]
        assert y["paints"] == x["paints"] + 1 and y["initial"] == x["initial"]
        assert advance in (0, 1) and abs((y["t"] - x["t"]) * 30 - advance) < 1e-6
        assert y["now"] > x["now"]
        if not advance:
            assert i in triggers and y["weight"] == x["weight"]
            redraws.append(i)
        else:
            intervals.append(y["now"] - last["now"])
            last = y
        by_step[y["steps"]] = y
    completed = []
    for i, name in triggers.items():
        target = marks[i]["steps"] + 9
        if target <= b["steps"]:
            assert abs(by_step[target]["weight"] - int(name == "run")) < 1e-6
            completed.append(i)
    count = b["steps"] - a["steps"]
    assert len(intervals) == count and b["body"] - a["body"] == count
    assert set(r["end"]) == {"Left", "Right", "waist"}
    for k, v in r["end"].items():
        assert (
            v["errors"] == 0
            and v["done"] == v["sent"]
            and v["done"] - r["start"][k]["done"] == count
        )
    result = dict(
        seconds=seconds,
        steps=count,
        distinctFPS=count / seconds,
        redraws=redraws,
        completed=completed,
        requests=r["inputs"],
        start=a["debt"],
        end=b["debt"],
        peak=max(t["debt"] for t in marks),
        worstMs=max(intervals),
        strictOneStepPerPaint=not redraws,
    )
    print(folder, result)
    (folder / "timing427.json").write_text(json.dumps(result, indent=2))
    return folder


if __name__ == "__main__":
    import sys

    if sys.argv[1:]:
        summary(stage427.ROOM / sys.argv[1])
    else:
        live()
