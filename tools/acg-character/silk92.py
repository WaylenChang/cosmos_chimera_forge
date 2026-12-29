"""Stage the separate 92 player on the verified 91 room."""

from pathlib import Path
import argparse
import shutil
from resume_amemori import ROOT, check_room

check_room(91, False)

src = ROOT / "rain82silk91"
dst = ROOT / "rain82silk92"
parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
check = parser.parse_args().check
if not check:
    dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not check and not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    if (dst / f.name).read_bytes() != f.read_bytes():
        raise ValueError(f)


def read(f):
    return (src / f).read_text(encoding="utf8")


def write(f, s):
    if check:
        if (dst / f).read_bytes() != s.encode("utf8"):
            raise ValueError(f)
    else:
        (dst / f).write_text(s, encoding="utf8", newline="\n")


s = read("studio.js").replace(src.name, dst.name)


def edit(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError(old)
    s = s.replace(old, new)


key = "function fold90(silk,panels,forge){"
edit(
    key,
    Path(__file__).with_name("drape92.js").read_text(encoding="utf8")
    + "\n"
    + key
    + "\n const drape=drape92(silk,panels,forge);",
)
edit("  tension();\n  turnLining();", "  tension();\n  drape();\n  turnLining();")
edit("   if(c>=52&&r!==40)continue;", "")
edit("}else if(forge&&k>=N&&r>0){", "}else if(forge&&k>=N&&r>0&&c<52){")
write("studio.js", s)
write("stage.json", '{"port":18893}')
write(
    "verify.cjs",
    read("verify.cjs")
    .replace("18892", "18893")
    .replace("18891", "18892")
    .replace("rain82silk90", src.name)
    .replace("BASE90", "BASE91"),
)
for f in ["contact.js", "probe.js"]:
    write(f, read(f))
