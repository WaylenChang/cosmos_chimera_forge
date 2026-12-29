"""Track the actor through the roll and both sides of the arm contact transition."""
import json,os,subprocess
from cloth186 import room,base


def sequence(d=room,tag='reversal'):
    s=(d/'surface.js').read_text().replace('["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]','["chr_swim_move","chr_roll_dodge_backward"]').replace('chr_run:[0,1,2,5,21,22,23]','chr_swim_move:[14,15,16,17,18,19,20,21,22,23,24,25],chr_roll_dodge_backward:[6,13]')
    s=s.replace('for(const t of times){','for(const t of times.slice(0,c.name==="chr_swim_move"?26:14)){')
    s=s.replace("if(kind==='world'){","if(kind==='follow'){").replace('const focus=new V(0,1.03,.1);','const focus=center.clone();')
    s=s.replace("shot('world',1.57),shot('world',3.14)","shot('follow',1.57),shot('follow',3.14)").replace('material:window.material165,','')
    s=s.replace('}[kind]||','}[kind===\'follow\'?\'sleeves\':kind]||')
    assert 'chr_swim_move:[14' in s and 'times.slice(0,' in s and 'const focus=center.clone()' in s
    (d/'reversal.js').write_text(s)
    (d/'reversal.cjs').write_text((d/'surface.cjs').read_text().replace("'surface.js'","'reversal.js'"))
    subprocess.run(['node','reversal.cjs','detail'],cwd=d,check=True,env={**os.environ,'FAST':'1','OUT':tag})
    data=json.loads((d/tag/'result.json').read_bytes())
    assert len(data['results'])==14


if __name__=='__main__':
    for folder in (room,base):sequence(folder)
