"""Check the measured fine grid in the same engine as the original capture."""
import mountedStudies as mounted_studies
import json
import subprocess
import sys
from pathlib import Path

from cloth199 import room, base, digest, here
from replay161 import build_replay


def verify(folder, output=room):
    shots = folder / "bowShots"
    served = json.loads((shots / "served.json").read_bytes())
    assert served["studio.js"] == digest(folder / "studio.js")
    assert served["amemori_sumiha-astra_fit.glb"] == "0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1"
    for key in ("served.json", "mount.json"):
        assert (shots / key).read_bytes() == (folder / "challenge" / key).read_bytes()
    program = build_replay(folder, "surface166.cjs")
    result = subprocess.run(
        ["node", here / "browserReplay200.cjs", shots / "result.json"],
        input=program.encode(), check=True, stdout=subprocess.PIPE, timeout=480,
    )
    report = json.loads(result.stdout)
    assert len(report["samples"]) == 13
    assert len({s["motion"] for s in report["samples"]}) == 13
    report["served"] = served
    # Store paired evidence in the study folder without modifying the control.
    target = output / ("browserReplay" + folder.name[-3:] + ".json")
    target.write_text(json.dumps(report, indent=2))
    print(folder.name, report["browser"], report["peakMM"], report["vertices"], flush=True)


if __name__ == "__main__":
    if len(sys.argv)==1:
        for folder in (room,base):
            verify(folder)
    else:
        import importlib
        if len(sys.argv)!=2 or sys.argv[1] not in {"200","201","202","203","204","205","206","207","208","209","210","211","212","213","214","215","217","223","227","231","237","238","240","242"} | mounted_studies.controls.keys():
            raise SystemExit("Expected a single supported room number")
        current=importlib.import_module("cloth"+sys.argv[1]).room
        verify(current,current)
