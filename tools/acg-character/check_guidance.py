"""Review local guidance links before and after a handoff.

Run from the root with --snapshot <new.json> before editing, then --before <same.json>.
Use --base HEAD to compare with tracked guidance. Include additional Markdown paths as
positional arguments in both runs. Check meaning and justified replacements manually.
"""

import argparse
import json
import re
import subprocess
import sys
from functools import lru_cache
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
GUIDES = ("AGENTS.md", "MEMORY.md", "docs/pipeline/characters/gameplay-motion-plan.md",
          "docs/pipeline/characters/duo-face-review.md",
          ".agents/skills/blender-anime-character/references/face-review.md",
          ".agents/skills/blender-anime-character/references/motion-preview.md",
          "docs/pipeline/characters/equipped-lessons.md",
          "docs/pipeline/characters/studio-1228.md",
          "docs/pipeline/characters/handoff-1230.md",
          "docs/pipeline/characters/handoff-1231.md",
          "docs/pipeline/characters/handoff-0101.md",
          "docs/pipeline/characters/handoff-poles.md",
          "docs/pipeline/characters/handoff-melee.md",
          "docs/pipeline/characters/handoff-single.md",
          "docs/pipeline/characters/release-C153.md",
          ".agents/skills/equipped-motion-review/references/single-hand.md",
          ".agents/skills/equipped-motion-review/references/frame-review.md",
          ".agents/skills/equipped-motion-review/references/long-weapons.md",
          "tools/character-room/animation-lab/sparring/rebuild/poles.md",
          "tools/character-room/animation-lab/sparring/rebuild/poles_c.md",
          "tools/character-room/animation-lab/sparring/rebuild/poles_d.md",
          "tools/character-room/animation-lab/sparring/rebuild/poles_e.md",
          "tools/character-room/animation-lab/sparring/rebuild/poles_f.md",
          "tools/character-room/animation-lab/sparring/rebuild/README.md",
          ".agents/skills/blender-anime-character/references/motion-source-coverage.md",
          ".agents/skills/equipped-motion-review/references/heavy-combat.md",
          "docs/pipeline/characters/amemori-portrait-abc.md",
          "docs/pipeline/characters/static-fitting.md",
          ".agents/skills/blender-anime-character/references/targeted-repairs.md",
          "docs/pipeline/characters/cast-1230.md",
          ".agents/skills/blender-anime-character/references/sheet-review.md",
          ".agents/skills/equipped-motion-review/references/weapon-actions.md")
LINK = re.compile(r"\[[^\]\n]*\]\(([^\s)]+)\)")


def paths():
    return {*GUIDES, *(p.relative_to(ROOT).as_posix()
                       for p in (ROOT / ".agents/skills").glob("*/SKILL.md")
                       if not p.parent.name.startswith("agc-"))}


def links(name, content):
    source = ROOT / name
    for match in LINK.finditer(content):
        addr = urlsplit(match[1])
        if addr.scheme or addr.netloc or addr.path.startswith("/"):
            continue
        target = (source.parent / unquote(addr.path)).resolve() if addr.path else source
        if not target.is_relative_to(ROOT):
            raise ValueError(f"Outside project in {name}: {addr.path}")
        relative = target.relative_to(ROOT).as_posix()
        if relative.startswith("Art/"):
            continue
        yield relative + ("#" + unquote(addr.fragment) if addr.fragment else "")


@lru_cache(maxsize=None)
def anchors(path):
    text = path.read_text(encoding="utf8")
    result = {unescape(value) for value in re.findall(r'<a\s+id="([^"]+)"', text)}
    for heading in re.findall(r"^#{1,6}\s+(.+)$", text, re.M):
        slug = re.sub(r"[^\w -]", "", heading.strip().lower()).replace(" ", "-")
        result.add(slug)
    return result


def check(current, previous):
    problems = []
    for name, refs in current.items():
        for ref in refs:
            file, _, anchor = ref.partition("#")
            target = ROOT / file
            if not target.exists() or (anchor and file.endswith(".md") and
                                       anchor not in anchors(target)):
                problems.append(f"BROKEN {name} -> {ref}")
    for name, refs in previous.items():
        for ref in sorted(set(refs) - set(current.get(name, []))):
            problems.append(f"REVIEW removed {name} -> {ref}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--snapshot", type=Path)
    group.add_argument("--before", type=Path)
    group.add_argument("--base", help="Git revision for tracked guidance")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    names = paths() | {Path(f).resolve().relative_to(ROOT).as_posix() for f in args.files}
    current = {n: sorted(set(links(n, (ROOT / n).read_text(encoding="utf8"))))
               for n in sorted(names)}
    previous = {}
    if args.before:
        previous = json.loads(args.before.read_text(encoding="utf8"))
    if args.base:
        def git(*options):
            return subprocess.check_output(["git", *options], cwd=ROOT, encoding="utf8")
        revision = git("rev-parse", "--verify", "--end-of-options",
                       args.base + "^{commit}").strip()
        tracked = git("ls-tree", "-r", "--name-only", revision, "--", *sorted(names))
        for name in tracked.splitlines():
            previous[name] = sorted(set(links(name, git("show", revision + ":" + name))))
    issues = check(current, previous)
    for issue in issues:
        print(issue)
    print(f"{len(current)} guides, {sum(map(len, current.values()))} local links, "
          f"{len(issues)} findings. External URLs and Art receipts excluded.")
    if args.snapshot:
        with args.snapshot.open("x", encoding="utf8") as output:
            json.dump(current, output, indent=2)
    return int(bool(issues))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
