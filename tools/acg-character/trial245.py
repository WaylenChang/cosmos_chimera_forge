"""Apply both material area bounds from the supported state without a separate hem trial."""
from trial244 import material as earlier
from cloth242 import room as base,digest
from cloth238 import room as control
from check236 import check
from probe214 import change
import subprocess,shutil
from tempfile import TemporaryDirectory
from pathlib import Path


def material(code):
    code=earlier(code)
    a=code.index(' // A half-turn in material coordinates')
    b=code.index(' // Reject a gain in seam length',a)
    code=code[:a]+code[b:]
    code=change(code,'spread239();buckle243();','buckle243();')
    return change(code,'for(const depth of [2,1,3,1]){','for(const depth of [5,4,3,2,1,4,3,2,1]){')


if __name__=='__main__':
    assert digest(base/'studio.js')=='673f9feb87b56f3ee0b5bcd05fae3c1a79abfe9cb766c8023eb8ddfdfa57fed0'
    code=material((base/'studio.js').read_text(encoding='utf8'))
    subprocess.run(['node','--check'],input=code.encode(),check=True)
    with TemporaryDirectory(dir=base) as tmp:
        d=Path(tmp)
        (d/'studio.js').write_bytes(code.encode())
        check(d,control)
        shutil.copyfile(d/'spread.json',base/'trial245.json')
