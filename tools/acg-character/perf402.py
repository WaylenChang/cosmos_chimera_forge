"""Cull distant sleeve samples using a conservative per-segment radius."""
import perf329
import perf379
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf402'
port=19212


def generate():
    src=perf379.generate()
    mark='static V clear(V x,int i){'
    a=src.index(mark)
    b=src.index('static void contact(void)',a)
    code=src[a:b]
    release.require(code.count('double u=clamp(t/.48,0,1);')==1,'Unexpected arm radius')
    code=code.replace(mark,'static inline __attribute__((always_inline)) V clear(V x,int i){')
    code=code.replace('  double u=clamp(t/.48,0,1);',"""  // After the plane correction each segment sees the previous segment's
  // result. For 0 <= t <= 1 the polynomials are at most .062 and .045
  // before padding. Leave slack for floating-point rounding.
  const double pad=data.pad[i%W],limit=pad+(k?.046:.063),distance2=dot(n,n);
  if(pad>=0&&distance2>=limit*limit)continue;
  double u=clamp(t/.48,0,1);""")
    code=code.replace('double radius=data.pad[i%W]+','double radius=pad+')
    code=code.replace('if(dot(n,n)>=radius*radius)','if(distance2>=radius*radius)')
    return src[:a]+code+src[b:]


if __name__=='__main__':
    perf329.build(room,port,lambda src,binary:perf392.transform(src,binary,room),
                  lambda:perf389.compile_cloth(room,perf392.panel,generate))
