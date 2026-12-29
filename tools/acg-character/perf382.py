"""Share radial samples and compute final panel normals after both wall writes."""
import perf329
import perf379
import perf380
from perf329 import release,here

room=release.BASE/'perf382'
port=19192


def transform(source,binary):
    src=perf380.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change(' finish346.prepare=prepare346;',""" // Only panels with unconditional final position and normal writes.
 finish346.final382=new Set(surfaces.filter(s=>!s.tube).map(s=>s.t));
 finish346.prepare=prepare346;""")
    change(' function skirts(){',""" const stats382=window.fit382??={deferred:0,vertices:0};
 function skirts(final){""")
    change('   normals94(t.geo);\n   t.reset95=false;',"""   if(final?.has(t)&&t.m.geometry===t.geo&&t.geo.computeVertexNormals===THREE.BufferGeometry.prototype.computeVertexNormals){
    stats382.deferred++;stats382.vertices+=t.geo.attributes.position.count;
   }else normals94(t.geo);
   t.reset95=false;""")
    change('  skirts();\n  if(window.thighStats368)',"""  skirts(prepared&&!window.baseline329?finish?.final382:null);
  if(window.thighStats368)""")
    change('hands.push({c,r});','hands.push({c,r,radial382:Math.hypot(c.x,c.z)});')
    change('     const c=hand.c,rad=Math.hypot(c.x,c.z);',"""     const c=hand.c;
     // The smoothstep is saturated outside 102 mm. Retain a 1 mm margin.
     if(Math.abs(q.y-c.y)>.103)continue;
     const rad=hand.radial382;""")
    change('   if(yarn&&!span)continue;\n   if(yarn){',"""   if(yarn&&!span)continue;
   // The reach test only changes height. Its radius and azimuth stay valid.
   const radius382=yarn?Math.hypot(q.x,q.z):0;
   const angle382=arm?20+q.z*100:W*(.5+Math.atan2(q.x,q.z)/wrap);
   if(yarn){""")
    change('    const r=Math.hypot(q.x,q.z),u=W*(.5+Math.atan2(q.x,q.z)/wrap);',
           '    const r=radius382,u=angle382;')
    change('   const u=arm?20+q.z*100:W*(.5+Math.atan2(q.x,q.z)/wrap),v=(q.y-limit)*100;\n   const a=Math.floor(u),b=Math.floor(v);',
           '   const u=angle382,v=(q.y-limit)*100;\n   const a=Math.floor(u),b=Math.floor(v);')
    change('   const r=arm?side*q.x:Math.hypot(q.x,q.z);\n   if(bound>.025', '   const r=arm?side*q.x:yarn?radius382:Math.hypot(q.x,q.z);\n   if(bound>.025')
    # Use the actual original function for the in-page reference.
    a=src.index(' function fit(mesh,p,gap){',src.index('function support73('))
    b=src.index(' // Interpolate both hip coordinates',a)
    i=source.index(' function fit(mesh,p,gap){',source.index('function support73('))
    j=source.index(' // Interpolate both hip coordinates',i)
    return src[:a]+source[i:j].replace(' function fit(',' function reference382(')+src[a:b].replace(
        ' function fit(mesh,p,gap){',' function fit(mesh,p,gap){\n  if(window.baseline329)return reference382(mesh,p,gap);')+src[b:]


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf379.compile_cloth(room))
