"""Verify or serve the selected fitting Release without editing historical rooms."""
import argparse
import hashlib
import json

from check_astra22 import ROOT, ROLES, require, sha
from check_fitting_release import RECEIPT, fingerprint
from stage_astra22 import room

BASE = ROOT / "Art/_incoming/astraArt18/fitting"
DEST = BASE / "release-paint-20261220"
PORT = 18375
PIN = ROOT / "docs/pipeline/characters/paint-release.json"


def inputs():
    require(fingerprint() == json.loads(RECEIPT.read_bytes()), "Shared room or rollback drift")
    expected = json.loads(PIN.read_bytes())
    source = BASE / "review33"
    for role in ROLES:
        require(sha(source / (role + ".glb")) == expected[role + "-astra_fit.glb"], role)
    # Reproduce the approved Windows concatenation independently of checkout EOLs.
    script = (source / "studio.js").read_text(encoding="utf8")
    script += (ROOT / "tools/character-room/paint-preview.js").read_text(encoding="utf8")
    approved = script.replace("\n", "\r\n").encode()
    require(hashlib.sha256(approved).hexdigest() == expected["studio.js"], "Approved shader drift")
    label = "垂袖與薄布帽 33"
    require(script.count(label) == 1, "Unexpected version selector")
    script = script.replace(label, "Release · 手繪柔光")
    script += """
const originalSourceNote = sourceNote;
sourceNote = function(text) {
  originalSourceNote(text === '本機候選' && currentKey?.endsWith(':astra_fit') ? '本機 Release' : text);
};
"""
    require(hashlib.sha256(script.encode()).hexdigest() == expected["releaseStudio"], "Release UI drift")
    runner = (source / "verify.cjs").read_text(encoding="utf8")
    require(runner.count("127.0.0.1:18363/") == 1, "Unexpected test route")
    return {
        "studio.js": script.encode(),
        "stage.json": json.dumps(dict(port=PORT)).encode(),
        "verify.cjs": runner.replace("127.0.0.1:18363/", f"127.0.0.1:{PORT}/").encode(),
        "probe32.js": (source / "probe32.js").read_bytes(),
        **{role + ".glb": (source / (role + ".glb")).read_bytes() for role in ROLES},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    files = inputs()
    if args.serve and not DEST.exists():
        DEST.mkdir()
        for name, data in files.items():
            with (DEST / name).open("xb") as output:
                output.write(data)
    for name, data in files.items():
        require((DEST / name).read_bytes() == data, "Release drift: " + name)
    print("Verified paint Release and shared room inputs", flush=True)
    if args.serve:
        with room(DEST) as server:
            print(f"http://127.0.0.1:{PORT}/", flush=True)
            server.serve_forever()
