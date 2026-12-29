"""Reuse support data only within one contact trial, after wrap rebuilt its planes."""
from cloth207 import room as base
from path207 import measure
from tempfile import TemporaryDirectory
from pathlib import Path
import json


def once_per_wrap(source):
    for old,new in [
        ("weave('line207',true)", "weave('line207')"),
        ('routed162=true;weave();paths();','routed162=true;weave(false,true);paths();'),
        ('weave(true,k===0);','weave(true);'),
    ]:
        if source.count(old)!=1:
            raise ValueError(old)
        source=source.replace(old,new)
    return source


if __name__=='__main__':
    with TemporaryDirectory(dir=base) as tmp:
        root=Path(tmp)
        source=once_per_wrap((base/'studio.js').read_text(encoding='utf8'))
        (root/'studio.js').write_text(source,encoding='utf8')
        report=measure(root,base/'bowShots/result.json')
        (base/'oneUpload208.json').write_text(json.dumps(report,indent=2))
