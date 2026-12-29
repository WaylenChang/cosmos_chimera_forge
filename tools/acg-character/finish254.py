"""Explore finishing lining directions after both edge solves without moving the exterior."""
from cloth252 import room
from free246 import trial,change


def material(code,limit):
    marker='spread239();trace163("final");'
    code=change(code,marker,"""spread239();finish254();trace163("final");""")
    marker=' function settle210(){'
    code=change(code,marker,""" function finish254(){
  copy185(lining206,dirs172);
  shell210(draw154,dirs172,thickness172,inward171,4,6,LIMIT,lining206,true);
  if(resolve196(true))copy185(dirs172,lining206);
 }
""".replace('LIMIT',str(limit))+marker)
    code=change(code,'passes,seamPasses,limit,original){','passes,seamPasses,limit,original,finish=false){')
    code=change(code,'for(const step of [.36,.12,.04])for(let r=0;r<12;r++){',
                'for(const step of (finish?[.65,.28,.1,.035,.012,.004]:[.36,.12,.04]))for(let r=0;r<12;r++){')
    return change(code,'if(gap<Math.min(s.gap,.54)-1e-10||area<Math.min(s.area,.08)-1e-10)',
        '''if(gap<Math.min(s.gap,finish?.501:.54)-1e-10||area<Math.min(s.area,finish?.002:.08)-1e-10)''')


if __name__=='__main__':
    trial(material((room/'studio.js').read_text(encoding='utf8'),.65),'finish254')
