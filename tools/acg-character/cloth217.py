"""Use material history to relieve transverse overload under moving supports."""
from cloth215 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
import sys,shutil

room=ROOT/'rain82cloth217'


def stage():
    if digest(base/'studio.js')!='bcdedcd0e2e02db873c5d96f49fd9899c7a196abcef6397e4bb2ef4fb7102ec9':
        raise ValueError('215 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    code=change(code,'   return stick;\n  }\n  return slide;', '''  }
  let best=(!improves||slide.residual>Math.max(.000081,stick.residual))?stick:slide;
  if(!seed215||best.hits||best.load<=.04)return best;
  // Keep only contact-free states that reduce both strain energy and peak load.
  copy185(stuck201,draw154);copy185(normal201,dirs172);
  try{
   for(const slip of [0,1]){
    copy185(draw154,start201);
    for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].lerp(prior215[f][i],.5);
    slip201=slip;route185();
    const trial=strain201(resolve196());
    if(trial.hits||trial.residual>.000081||trial.energy>=best.energy||
       trial.load>=best.load||trial.hem>best.hem||!bounded215(trial,best))continue;
    best=trial;copy185(stuck201,draw154);copy185(normal201,dirs172);
    if(best.load<=.04)break;
   }
  }finally{slip201=0}
  copy185(draw154,stuck201);copy185(dirs172,normal201);
  return best;''')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19016,19018)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
