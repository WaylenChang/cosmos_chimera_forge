"""Check the 429 catalog and a fixed-step motion in an existing test session."""

import json
import sys
from pathlib import Path


from measure328 import run, read
from motion429_expand import EXP, STAGE, MANIFEST, require

HERE = Path(__file__).resolve().parent


def capture(
    name, *, root=EXP, stage=STAGE, manifest=MANIFEST, transform=None, menu=False
):
    startup = "chr_climb_move" if menu else name
    expected = [r["clip"] for r in read(root, "trial") if r["trial"]]
    require(name in expected, "preview route")
    probe = (HERE / "motion429_views.js").read_text()
    if transform is not None:
        probe = transform(probe)
    probe = probe.replace("CLIP429", json.dumps(name)).replace("EVENT429", "null")
    probe = probe.replace(
        "const frames=[],clip=",
        "const available="
        + json.dumps(expected)
        + """;
 const options=[...$('clipSelect').options].map(o=>o.value);
 const missing=available.filter(k=>!keys.has(k)||!options.includes(keys.get(k)));
 if(missing.length)throw Error('Missing '+missing.join(','));
 const entry=views[0].clip.name;
 const frames=[],clip=""",
    ).replace("return {clip,frames", "return {available,entry,clip,frames")

    def edit(code, old, folder):
        code = code.replace(json.dumps(old), json.dumps(probe))
        code = code.replace(
            "result.summary||[result.marks[0].steps,result.marks.at(-1).steps]",
            "result.clip",
        )
        code = code.replace("&gait=climb_move", "&gait=" + startup[4:]).replace(
            "!=='chr_climb_move'", "!==" + json.dumps(startup)
        )
        code = code.replace("retry<900", "retry<200").replace(
            "if(retry===899)throw Error('Fitting mount failed: '+r);",
            """if(retry===199)throw Error('Mount failure '+JSON.stringify(await ev("({count:asset?.actualClips?.size,name:views[0]?.clip?.name})")));""",
        )
        return code

    folder = run(True, True, stage, False, edit)
    result = read(folder, "result")
    pins = json.loads(manifest.read_bytes())["inputs"]
    require(
        all(
            pins[k.replace("-astra_fit", "")] == v
            for k, v in read(folder, "served").items()
        ),
        "wrong inputs",
    )
    require(
        result["entry"] == startup
        and result["clip"] == name
        and result["available"] == expected,
        "catalog drift",
    )
    require(
        all(abs(r["time"] - j / 30) < 1e-5 for j, r in enumerate(result["frames"])),
        "mixer clock",
    )
    import base64

    path = root / "views"
    path.mkdir(exist_ok=True)
    image = base64.b64decode(result.pop("jpeg").split(",")[1], validate=True)
    (path / (name + ".jpg")).write_bytes(image)
    result["folder"] = folder.name
    (path / (name + ".json")).write_text(json.dumps(result, allow_nan=False))
    print(name, result["cols"], len(expected), folder.name, flush=True)


if __name__ == "__main__":
    for action in sys.argv[1:]:
        capture(action)
