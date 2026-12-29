"""Collect the exact fine-grid inputs without rendering between steps."""
import os
import subprocess
from cloth173 import room


def capture(d,key):
    code=(d/'stress.js').read_text()
    driver=(d/'stress.cjs').read_text().replace("'stress.js'","'trace174.js'").replace("['chr_atk_sling_whirl','chr_run','chr_interact_pickup']","['chr_run']")
    code=code.replace('const started=performance.now();',"""window.material165=[];
   const started=performance.now();""").replace("rows.push({t,fitMs,", """const sample=window.material165.find(x=>x.side==='Right');
   window.material165=null;
   rows.push({t,fitMs,material:sample,""")
    if "material:sample" not in code or "['chr_run']" not in driver:
        raise ValueError('Probe drift')
    (d/'trace174.js').write_text(code)
    (d/'trace174.cjs').write_text(driver)
    subprocess.run(['node','trace174.cjs','detail'],cwd=d,check=True,
                   env={**os.environ,'OUT':key,'CONTINUOUS':'1'})


if __name__=='__main__':
    capture(room,'trace174')
