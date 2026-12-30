// Contact between linearly moving, skinned triangles. Each rejection uses
// a fixed separating plane direction valid over the entire time interval.
// A narrow surviving bracket is recorded as uncertain, never as clearance.
(function(scope){
'use strict';
const points=new Float64Array(18), delta=new Float64Array(18), mid=new Float64Array(18);
const eps=1e-10;
let crossing=null;
function axis(x,y,z,l,h){
 const length=Math.sqrt(x*x+y*y+z*z);
 if(length<1e-16)return 0;
 const tol=length*eps;
 let loA=Infinity,loB=Infinity,hiA=-Infinity,hiB=-Infinity;
 let endLoA=Infinity,endLoB=Infinity,endHiA=-Infinity,endHiB=-Infinity;
 let midLoA=Infinity,midLoB=Infinity,midHiA=-Infinity,midHiB=-Infinity;
 for(let i=0;i<18;i+=3){
  const p=x*points[i]+y*points[i+1]+z*points[i+2];
  const v=x*delta[i]+y*delta[i+1]+z*delta[i+2];
  const a=p+v*l,b=p+v*h,c=(a+b)*.5;
  if(i<9){
   loA=Math.min(loA,a);hiA=Math.max(hiA,a);endLoA=Math.min(endLoA,b);endHiA=Math.max(endHiA,b);
   midLoA=Math.min(midLoA,c);midHiA=Math.max(midHiA,c);
  }else{
   loB=Math.min(loB,a);hiB=Math.max(hiB,a);endLoB=Math.min(endLoB,b);endHiB=Math.max(endHiB,b);
   midLoB=Math.min(midLoB,c);midHiB=Math.max(midHiB,c);
  }
 }
 if((loA>hiB+tol&&endLoA>endHiB+tol)||(loB>hiA+tol&&endLoB>endHiA+tol))return 2;
 return +(midLoA>midHiB+tol||midLoB>midHiA+tol);
}
function cross(i,j,l,h){
 const a=i%9===6?i-6:i+3,b=j%9===6?j-6:j+3;
 const x=mid[a]-mid[i],y=mid[a+1]-mid[i+1],z=mid[a+2]-mid[i+2];
 const u=mid[b]-mid[j],v=mid[b+1]-mid[j+1],w=mid[b+2]-mid[j+2];
 return axis(y*w-z*v,z*u-x*w,x*v-y*u,l,h);
}
function interval(l,h,depth){
 const t=.5*(l+h);
 for(let i=0;i<18;i++)mid[i]=points[i]+t*delta[i];
 let sep=0;
 for(const i of [0,9]){
  const ax=mid[i+3]-mid[i],ay=mid[i+4]-mid[i+1],az=mid[i+5]-mid[i+2];
  const bx=mid[i+6]-mid[i],by=mid[i+7]-mid[i+1],bz=mid[i+8]-mid[i+2];
  const x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx;
  if(x*x+y*y+z*z<1e-29) return -1;
  let r=axis(x,y,z,l,h);if(r===2)return 0;sep|=r;
  // The in-plane normals also separate coplanar triangles.
  for(let k=i;k<i+9;k+=3){
   const b=k===i+6?i:k+3;
   const u=mid[b]-mid[k],v=mid[b+1]-mid[k+1],w=mid[b+2]-mid[k+2];
   r=axis(y*w-z*v,z*u-x*w,x*v-y*u,l,h);if(r===2)return 0;sep|=r;
  }
 }
 for(let i=0;i<9;i+=3)for(let j=9;j<18;j+=3){
  const r=cross(i,j,l,h);if(r===2)return 0;sep|=r;
 }
 if(!sep){crossing=t;return 1}
 if(!depth)return -1;
 const a=interval(l,t,depth-1);
 if(a===1)return a;
 return interval(t,h,depth-1)||a;
}
function load(a,i,b,j){
 for(let k=0;k<6;k++){
  const m=k<3?a:b,ix=3*m.f[k<3?i+k:j+k-3];
  for(let h=0;h<3;h++){
   const p=m.prev[ix+h];points[3*k+h]=p;delta[3*k+h]=m.now[ix+h]-p;
  }
 }
}
function contact(a,i,b,j,swept){
 load(a,i,b,j);
 const end=interval(1,1,0);
 if(end===1)return 1;
 if(!swept||end<0)return end;
 const start=interval(0,0,0);
 // Count occupied intervals, not separate entries. A hit at the start
 // already has an endpoint record, including intervals with re-entry.
 if(start===1)return 0;
 const interior=interval(0,1,11);
 return interior===1?2:interior||start;
}
// Refit using both endpoint bounds, preserving the old topology between ticks.
function tree(m,tri){
 let next=0;
 function build(ids){
  const n={ids,children:null,k:0,box:new Float64Array(12)};
  if(ids.length>6){
   let dimension=0,best=-1;
   for(let h=0;h<3;h++){
    let lo=Infinity,hi=-Infinity;
    for(const t of ids){
     const x=m.now[3*m.f[t]+h];lo=Math.min(lo,x);hi=Math.max(hi,x);
    }
    if(hi-lo>best){dimension=h;best=hi-lo}
   }
   ids.sort((a,b)=>m.now[3*m.f[a]+dimension]-m.now[3*m.f[b]+dimension]);
   const k=ids.length>>1;
   n.children=[build(ids.slice(0,k)),build(ids.slice(k))];n.ids=null;
  }
  n.k=next++;return n;
 }
 const root=build(tri);
 function refit(n,first){
  const box=n.box;
  if(!first)for(let h=0;h<6;h++)box[h+6]=box[h];
  if(n.children){
   const [a,b]=n.children;
   refit(a,first);refit(b,first);
   for(let h=0;h<3;h++){
    box[h]=Math.min(a.box[h],b.box[h]);box[h+3]=Math.max(a.box[h+3],b.box[h+3]);
   }
  }else{
   let x=Infinity,y=Infinity,z=Infinity,X=-Infinity,Y=-Infinity,Z=-Infinity;
   for(const t of n.ids)for(let i=t;i<t+3;i++){
    const j=m.f[i]*3,p=m.now;
    x=Math.min(x,p[j]);y=Math.min(y,p[j+1]);z=Math.min(z,p[j+2]);
    X=Math.max(X,p[j]);Y=Math.max(Y,p[j+1]);Z=Math.max(Z,p[j+2]);
   }
   box[0]=x;box[1]=y;box[2]=z;box[3]=X;box[4]=Y;box[5]=Z;
  }
  if(first)for(let h=0;h<6;h++)box[h+6]=box[h];
 }
 return {root,m,refit:first=>refit(root,first)};
}
function separate(A,B){
 for(let k=0;k<3;k++)if((A[k]>B[k+3]+eps&&A[k+6]>B[k+9]+eps)||
    (B[k]>A[k+3]+eps&&B[k+6]>A[k+9]+eps))return true;
 return false;
}
function outside(p,u,v,w,q,x,y,z,h){
 return Math.min(p[u+h],p[v+h],p[w+h])>Math.max(q[x+h],q[y+h],q[z+h])+eps;
}
function pairs(ta,tb,key,out,first,fold){
 const a=ta.m,b=tb.m;
 let at=0,sweep=0,uncertain=0,local=0,localSweep=0,localUncertain=0,example=null;
 function visit(A,B){
  if(separate(A.box,B.box))return;
  if(A.children){visit(A.children[0],B);visit(A.children[1],B);return}
  if(B.children){visit(A,B.children[0]);visit(A,B.children[1]);return}
  for(const i of A.ids){
   const u=a.f[i]*3,v=a.f[i+1]*3,w=a.f[i+2]*3;
   next:for(const j of B.ids){
    const x=b.f[j]*3,y=b.f[j+1]*3,z=b.f[j+2]*3;
    if(a===b&&(u===x||u===y||u===z||v===x||v===y||v===z||w===x||w===y||w===z))continue;
    const joint=fold?.(u,x);
    for(let h=0;h<3;h++){
     if(outside(a.now,u,v,w,b.now,x,y,z,h)&&(first||outside(a.prev,u,v,w,b.prev,x,y,z,h)))continue next;
     if(outside(b.now,x,y,z,a.now,u,v,w,h)&&(first||outside(b.prev,x,y,z,a.prev,u,v,w,h)))continue next;
    }
    const hit=contact(a,i,b,j,!first);
    if(joint){if(hit===1)local++;if(hit===2)localSweep++;if(hit<0)localUncertain++;continue}
    if(hit===1)at++;
    if(hit===2)sweep++;
    if(hit<0)uncertain++;
    if(hit>0&&(!example||hit===2&&example[2]===1))example=[i/3,j/3,crossing];
   }
  }
 }
 visit(ta.root,tb.root);
 if(at||sweep||uncertain||local||localSweep||localUncertain)out[key]={at,sweep,uncertain,local,localSweep,localUncertain,example};
}
scope.sweep1230={tree,pairs,contact};
})(globalThis);
