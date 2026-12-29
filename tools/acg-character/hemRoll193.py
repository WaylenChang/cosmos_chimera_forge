"""Matched tracking views of the fast roll without a world-locked camera."""
import json,os,subprocess,sys
from cloth188 import room as base
from cloth192 import room as study
from cloth193 import room as candidate


def follow(d):
    tag='hemRoll'
    s=(d/'surface.js').read_text()
    s=s.replace('["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]','["chr_roll_dodge_backward"]').replace('chr_run:[0,1,2,5,21,22,23]','chr_roll_dodge_backward:[6,13]')
    s=s.replace('for(const t of times){','for(const t of times.slice(0,14)){')
    s=s.replace("if(kind==='world'){","if(kind==='follow'){").replace('const focus=new V(0,1.03,.1);','const focus=center.clone();')
    s=s.replace("shot('world',1.57),shot('world',3.14)","shot('follow',1.57),shot('follow',3.14)").replace('material:window.material165,','')
    s=s.replace('}[kind]||',"}[kind==='follow'?'sleeves':kind]||")
    assert 'chr_roll_dodge_backward:[6,13]' in s and 'times.slice(0,' in s and 'const focus=center.clone()' in s
    (d/'hemRoll.js').write_text(s)
    (d/'hemRoll.cjs').write_text((d/'surface.cjs').read_text().replace("'surface.js'","'hemRoll.js'"))
    subprocess.run(['node','hemRoll.cjs','detail'],cwd=d,check=True,env={**os.environ,'FAST':'1','OUT':tag})
    assert len(json.loads((d/tag/'result.json').read_bytes())['results'])==2


if __name__=='__main__':
    for name in sys.argv[1:]:
        follow({'188':base,'192':study,'193':candidate}[name])
