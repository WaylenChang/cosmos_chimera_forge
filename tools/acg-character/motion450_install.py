"""Validate and stage whole-clip experiments without altering an installed room."""

import json
import shutil
import subprocess
from motion430_stage import MODEL, ENTRY, release, room, require
from motion450_replace import verify
from motion446_window import in_window


def install(prev, stage, out, metadata, meta, glb, clips, js, test, port):
    STAGE, OUT, META = stage, out, metadata
    PORT = port
    URL = f"http://127.0.0.1:{PORT}"
    if test:
        import tempfile

        with tempfile.TemporaryDirectory(dir=OUT) as folder:
            from pathlib import Path

            tmp = Path(folder)
            (tmp / MODEL).write_bytes(glb)
            verify(tmp / MODEL, prev.STAGE / MODEL, clips)
            (tmp / "studio.js").write_bytes(js)
            subprocess.run(["node", "--check", str(tmp / "studio.js")], check=True)
        return

    def populate(folder):
        for k in meta["inputs"]:
            dst = folder / k
            if k == MODEL:
                dst.write_bytes(glb)
            elif k == "studio.js":
                dst.write_bytes(js)
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif k == "verify.cjs":
                probe = (
                    (prev.STAGE / k).read_text().replace(f":{prev.PORT}/", f":{PORT}/")
                )
                if "newWindow:true" not in probe:
                    probe = in_window(probe)
                require(
                    probe.count("newWindow:true") == 1 and URL in probe,
                    "wrong test harness",
                )
                dst.write_bytes(probe.encode())
            else:
                shutil.copyfile(prev.STAGE / k, dst)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: release.digest(folder / k) for k in meta["inputs"]}, generated={}
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require(
            (folder / MODEL).read_bytes() == glb
            and (folder / "studio.js").read_bytes() == js,
            "existing trial differs",
        )
        verify(folder / MODEL, prev.STAGE / MODEL, clips)
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
