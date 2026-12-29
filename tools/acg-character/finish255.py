"""Protect signed area and gap categories while minimizing collective wall strain."""
from finish254 import room,trial,change,material as previous


def material(code):
    code=previous(code,.84)
    code=change(code,'  const bound=Math.cos(limit);\n  function update(i,first,shared){',"""  function wallCost(gap,area){
   if(!finish)return loss(gap,area);
   return loss(gap,area)+(gap<.5?.045:0)+(gap<0?1:0)+(area<0?1:0);
  }
  function floor(x,threshold){
   if(x<0)return x;
   return x<threshold?Math.min(x,.002):Math.min(x,threshold+.001);
  }
  const bound=Math.cos(limit);
  function update(i,first,shared){""")
    code=change(code,'cost+=loss(s.gap,s.area);','cost+=wallCost(s.gap,s.area);')
    code=change(code,'next+=loss(gap,area);','next+=wallCost(gap,area);')
    return change(code,'if(gap<Math.min(s.gap,finish?.501:.54)-1e-10||area<Math.min(s.area,finish?.002:.08)-1e-10)',
       'if(gap<(finish?floor(s.gap,.5):Math.min(s.gap,.54))-1e-10||area<(finish?floor(s.area,0):Math.min(s.area,.08))-1e-10)')


if __name__=='__main__':
    trial(material((room/'studio.js').read_text(encoding='utf8')),'finish255')
