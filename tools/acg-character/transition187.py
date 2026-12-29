"""Record the contact transition with material inputs and a complete roll lead-in."""
from cloth186 import room
import os,subprocess


def capture(d=room,tag='transition'):
    js=(d/'reversal.js').read_text()
    js=js.replace('chr_roll_dodge_backward:[6,13]','chr_roll_dodge_backward:[]').replace('26:14','26:20')
    js=js.replace('motion:c.name','material:window.material165,motion:c.name')
    if 'material:window.material165' not in js:
        js=js.replace('...captureGeometry()', 'material:window.material165,...captureGeometry()')
    assert 'material:window.material165' in js and '26:20' in js
    (d/'transition.js').write_text(js)
    (d/'transition.cjs').write_text((d/'surface.cjs').read_text().replace("'surface.js'","'transition.js'"))
    subprocess.run(['node','transition.cjs','detail'],cwd=d,check=True,env={**os.environ,'FAST':'1','OUT':tag})


if __name__=='__main__':capture()
