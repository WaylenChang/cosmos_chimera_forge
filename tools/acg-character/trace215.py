"""Trace each wrap branch in an isolated ephemeral copy of the 214 player."""
from cloth214 import ROOT,room,digest,wasm97,publish
from probe214 import change
from edge214 import capture
from tempfile import TemporaryDirectory
from pathlib import Path
import sys,subprocess,socket,time,json,shutil


def instrument(src):
    src=change(src,'   wrap161();trace163("wrapped");','''   const stage=name=>trace163([+recover206,slip201,barrier185,name].join('/'));
   wrap161();stage("wrapped");''')
    for old,new in [
        ('trace163("woven");','stage("woven");'),
        ('if(k%3===2)paths()}','if(k%3===2){paths();stage("turn"+k)}}'),
        ("weave('area');paths(true)}strip183();","weave('area');paths(true);stage('area'+it)}strip183();stage('strip');"),
        ("weave('transfer');transport181();slide188();weave('coupled',false,recover206);support172();",
         "weave('transfer');stage('transfer');transport181();stage('transport');slide188();stage('slide');weave('coupled',false,recover206);stage('coupled');support172();stage('support');"),
        ('const first=contact201();','const first=contact201();trace163("initial");'),
        ('try{trial=contact201()}','try{trial=contact201();trace163("recovery")}'),
    ]:
        src=change(src,old,new)
    for name in ('stick','slide'):
        marker='const '+name+'=strain201(resolve196());'
        src=change(src,marker,marker+"""
  if(window.trace163){
   const stats="""+name+""";
   const record=(tag,x)=>window.trace163[side][+recover206+'/"""+name+"""/'+tag]=x.map(y=>[[0],[new V(),new V(y,0,0)]]);
   record('tension',stats.tension);record('peak',stats.peak);
   record('energy',[stats.energy]);record('hits',[stats.hits]);record('residual',[stats.residual]);
  }""".replace('new V(),new V(y,0,0)','[0,0,0],[y,0,0]'))
    return src


def run(compare=False,running=False):
    with TemporaryDirectory(dir=ROOT,prefix='trace215-') as folder:
        tmp=Path(folder)
        if digest(room/'studio.js')!='038dd1c7acf63b1bef0add7feea3f87549851e4ce144e7bb39faf16fa364862e':
            raise ValueError('214 player drift')
        from load215 import relax
        src=(room/'studio.js').read_text(encoding='utf8')
        publish(room,tmp,instrument(relax(src) if compare else src),19015,19016)
        shutil.copyfile(room/'surface.js',tmp/'surface.js')
        (tmp/'surface.cjs').write_text((room/'surface.cjs').read_text().replace('19015/','19016/'))
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),str(tmp)],stderr=subprocess.DEVNULL)
        try:
            for _ in range(80):
                if proc.poll()!=None:raise RuntimeError('Server exited')
                try:
                    with socket.create_connection(('127.0.0.1',19016),.2):break
                except OSError:time.sleep(.1)
            capture(tmp,running=running)
            ref=json.loads((room/'trace214/result.json').read_bytes())
            new=json.loads((tmp/'edge214/result.json').read_bytes())
            result={}
            for x,y in zip(ref['results'],new['results'],strict=True):
                if not running and not compare and x['metrics']!=y['metrics']:raise ValueError('Instrumentation drift')
                result[y['step']]=y['traces']
            name='weighted215.json' if compare else 'branches215.json'
            if running:name='run'+name
            (room/name).write_text(json.dumps(result,indent=2))
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__=='__main__':
    if len(sys.argv)==2:
        wasm97.DST=Path(sys.argv[1])
        wasm97.serve()
    else:
        run()
