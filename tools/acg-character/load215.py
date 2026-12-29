"""Test the material load criterion on the same post-contact candidates."""
from probe214 import change
from pathlib import Path


def relax(code):
    code=change(code,' let slip201=0;', ''' const prior215=rest.map(sheet=>sheet.map(()=>new V()));
 let valid215=false,seed215=false;
 let slip201=0;''')
    code=change(code,'  routed162=false;surface154();','''  seed215=valid215&&!reset&&dt>0;
  if(seed215)copy185(prior215,draw154);
  routed162=false;surface154();''')
    code=change(code,'capture.push({pre,post:dump(),side,','capture.push({pre,post:dump(),prior215:seed215?prior215.map(face=>face.flatMap(v=>v.toArray())):null,side,')
    code=change(code,'  if(capture){\n   capture.push({pre,post:dump(),prior215:', '''  valid215=!resolve196(true)&&evaluate185().residual<=.000081;
  if(capture){
   capture.push({pre,post:dump(),prior215:''')
    marker='  const improves=slide.hits<stick.hits||'
    code=change(code,marker,Path(__file__).with_name('partial215.js').read_text()+marker)
    helper=Path(__file__).with_name('bounded215.js').read_text()
    code=change(code,' function contact201(){',helper+' function contact201(){')
    code=change(code,'slide.peak.every((value,f)=>value<=stick.peak[f]&&slide.tension[f]<=stick.tension[f])','bounded215(slide,stick)')
    return change(code,'''trial.peak.every((value,f)=>value<=first.peak[f]+tolerance
      &&trial.tension[f]<=first.tension[f]+tolerance)''','bounded215(trial,first,tolerance)')
