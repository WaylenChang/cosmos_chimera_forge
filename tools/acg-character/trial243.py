"""Test post-contact seam compression in isolation before any mounted build."""
from cloth242 import room as base,digest,ROOT
from probe214 import change
from check236 import check
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,json,shutil
here=Path(__file__).parent


def material(code):
    marker='    const step=.36*force[c]/(radius[c]*radius[c]+.000004);'
    code=change(code,marker,(here/'arc243.js').read_text()+marker)
    code=change(code,'if(length>=.96*target)return false;', 'if(length>=(finished===2?.985:.96)*target)return false;')
    marker=' function shell210('
    code=change(code,marker,(here/'buckle243.js').read_text()+marker)
    return change(code,'spread239();trace163','spread239();buckle243();trace163')


def trial():
    assert digest(base/'studio.js')=='673f9feb87b56f3ee0b5bcd05fae3c1a79abfe9cb766c8023eb8ddfdfa57fed0'
    code=material((base/'studio.js').read_text(encoding='utf8'))
    subprocess.run(['node','--check'],input=code.encode(),check=True)
    with TemporaryDirectory(dir=base) as tmp:
        d=Path(tmp)
        (d/'studio.js').write_bytes(code.encode())
        from cloth238 import room as control
        check(d,control)
        shutil.copyfile(d/'spread.json',base/'trial243.json')


if __name__=='__main__':
    trial()
