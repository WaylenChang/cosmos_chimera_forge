   // Unwrap the chest cylinder and its vertical front and rear tangents.
   const index80={},step=.0015,W=360,H=680;
   const map=view.seatMap80??=new Float32Array(W*H);
   map.fill(0);
   function chart(v){
    const y=v.y-1.25,z=v.z;
    const angle=y>0?Math.atan2(z,y):Math.sign(z)*Math.PI/2;
    v.col=W/2+v.x/step;
    v.row=H/2+(angle*.15-Math.sign(z)*Math.min(0,y))/step;
    v.radius=Math.hypot(z,Math.max(0,y));
    if(v.mark80===undefined)v.axis=new V(0,Math.cos(angle),Math.sin(angle));
   }
   for(const {a,b,c} of tris){
    for(const p of [a,b,c])if(p.mark80!==index80){
     p.mark80=index80;chart(p);
    }
    const x=a.col,y=a.row,dx=b.col-x,dy=b.row-y,ex=c.col-x,ey=c.row-y;
    const det=dx*ey-dy*ex;
    if(Math.abs(det)<.00001||Math.max(Math.abs(dy),Math.abs(ey))>120)continue;
    const l=Math.max(0,Math.ceil(Math.min(x,b.col,c.col))),r=Math.min(W-1,Math.floor(Math.max(x,b.col,c.col)));
    const top=Math.max(0,Math.ceil(Math.min(y,b.row,c.row))),bottom=Math.min(H-1,Math.floor(Math.max(y,b.row,c.row)));
    for(let j=top;j<=bottom;j++)for(let i=l;i<=r;i++){
     const u=((i-x)*ey-(j-y)*ex)/det,v=(dx*(j-y)-dy*(i-x))/det;
     if(u<0||v<0||u+v>1)continue;
     const k=j*W+i;
     map[k]=Math.max(map[k],a.radius*(1-u-v)+b.radius*u+c.radius*v);
    }
   }
   function surface(v){
    const k=W*Math.round(v.row)+Math.round(v.col);
    return Math.max(map[k]||0,map[k-1]||0,map[k+1]||0,map[k-W]||0,map[k+W]||0);
   }
