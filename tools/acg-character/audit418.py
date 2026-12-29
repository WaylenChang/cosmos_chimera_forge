"""Record mounted action events and continuous bone positions in the shared CDP."""

import base64
import json
import sys
from stage418 import HERE, ROOM, catalog
from measure328 import run, read


def scan(filters):
    def edit(code, probe, folder):
        expr = (HERE / "scan418.js").read_text(encoding="utf8")
        expr = expr.replace("CATALOG", json.dumps(catalog())).replace(
            "FILTER", json.dumps(filters)
        )
        print(folder, flush=True)
        return (
            code.replace("360000", "900000")
            .replace(
                "const v=JSON.parse(e.data);",
                """const v=JSON.parse(e.data);
 if(v.method==='Runtime.consoleAPICalled'&&v.params.args[0]?.value==='audit417')
  fs.appendFileSync(process.env.OUT+'/progress.log',v.params.args[1].value+'\\n');""",
            )
            .replace(json.dumps(probe), json.dumps(expr))
        )

    folder = run(True, True, ROOM, False, edit)
    data = read(folder, "result")
    for i, image in enumerate(data.pop("full")):
        (folder / f"sheet{i}.jpg").write_bytes(base64.b64decode(image.split(",")[1]))
    for i, image in enumerate(data.pop("images")):
        (folder / f"grip{i}.jpg").write_bytes(base64.b64decode(image.split(",")[1]))
    (folder / "trace.json").write_text(json.dumps(data))
    print(folder.name, data["summary"])
    return folder


if __name__ == "__main__":
    scan(sys.argv[1:])
