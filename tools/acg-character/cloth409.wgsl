// Fine grid correction in world metres. The coarse dynamics already advanced
// and accounted for gravity, moving pins, slip and inertia this fixed tick.
struct Constraint { a:u32, b:u32, length0:f32, alpha:f32 }
struct Point { start:u32, end:u32, region:u32, twin:u32 }
@group(0) @binding(0) var<storage,read> src:array<vec4f>;
@group(0) @binding(1) var<storage,read_write> dst:array<vec4f>;
@group(0) @binding(2) var<storage,read> points:array<Point>;
@group(0) @binding(3) var<storage,read> edges:array<Constraint>;
@group(0) @binding(4) var<storage,read_write> multipliers:array<f32>;
@group(0) @binding(5) var<storage,read> body:array<vec4f>;
@group(0) @binding(6) var<storage,read> triangles:array<vec4u>;
@group(0) @binding(7) var<storage,read> heads:array<u32>;
@group(0) @binding(8) var<storage,read> links:array<vec2u>;
@group(0) @binding(9) var<storage,read_write> meter:array<atomic<u32>>;
@group(0) @binding(10) var<storage,read> guides:array<vec4f>;

// Each endpoint owns one oriented copy of an edge. Read Jacobi positions
// from src only. Compliance already includes the fine step duration squared.
@compute @workgroup_size(128)
fn project(@builtin(global_invocation_id) tid:vec3u) {
    let i = tid.x;
    if i >= arrayLength(&src) { return; }
    let x = src[i];
    if x.w==0.0 { dst[i]=x; return; }
    let q = points[i];
    var dx = vec3f(0);
    for(var k=q.start;k<q.end;k++){
        let e = edges[k];
        let y = src[e.b];
        let delta = x.xyz-y.xyz;
        let len = length(delta);
        if len<1e-8 { continue; }
        let c = len-e.length0;
        // Negative alpha marks a unilateral overlap limit. Never weld a free margin.
        let alpha = abs(e.alpha);
        let old = multipliers[k];
        let dl = -(c+alpha*old)/(x.w+y.w+alpha);
        let next = select(old+dl,min(0.0,old+dl),e.alpha<0);
        // Relax against the densest ten-neighbour stencils on compressed pleats.
        let change = (next-old)*0.14;
        multipliers[k] = old+change;
        dx += x.w*change*delta/len;
    }
    dst[i] = vec4f(x.xyz+dx,x.w);
}

fn onEdge(x:vec3f,a:vec3f,b:vec3f)->vec3f{
    let e=b-a;
    return a+e*clamp(dot(x-a,e)/max(1e-18,dot(e,e)),0.0,1.0);
}
fn closest(x:vec3f,a:vec3f,b:vec3f,c:vec3f,n:vec3f)->vec3f{
    let y=x-dot(x-a,n)*n;
    if dot(cross(b-a,y-a),n)>=0 && dot(cross(c-b,y-b),n)>=0 && dot(cross(a-c,y-c),n)>=0 {return y;}
    var q=onEdge(x,a,b);
    let r=onEdge(x,b,c);
    let s=onEdge(x,c,a);
    if dot(x-r,x-r)<dot(x-q,x-q) {q=r;}
    if dot(x-s,x-s)<dot(x-q,x-q) {q=s;}
    return q;
}
@compute @workgroup_size(128)
fn contact(@builtin(global_invocation_id) tid:vec3u){
    let i=tid.x;
    if i>=arrayLength(&src){return;}
    let x=src[i];
    let pointInfo=points[i];
    if x.w==0.0 {dst[i]=x;return;}
    var linkId=heads[bucket(cell(x.xyz))];
    var best=radius*radius;
    var chosen=0xffffffffu;
    var push=vec3f(0);
    var steps=0u;
    while linkId!=0u {
        if steps>=4096u {atomicStore(&meter[1],3u);break;}
        steps++;
        let link=links[linkId];
        linkId=link.y;
        let f=triangles[link.x];
        if (f.w & pointInfo.region)==0 {continue;}
        let a=body[f.x].xyz;
        let b=body[f.y].xyz;
        let c=body[f.z].xyz;
        let normal=cross(b-a,c-a);
        if dot(normal,normal)<1e-19 {continue;}
        let n=normalize(normal);
        let sep=x.xyz-closest(x.xyz,a,b,c,n);
        let d=dot(sep,sep);
        if d<best || (d==best && link.x<chosen) {
            best=d;chosen=link.x;
            push=n*max(0.0,0.0006-dot(n,sep));
        }
    }
    if dot(push,push)>0 {atomicAdd(&meter[2],1);}
    dst[i]=vec4f(x.xyz+push,x.w);
}

// Each pair owns its own thickness. Match the hemisphere of the current
// material director. Preserve sewn outer anchors under every correction.
@compute @workgroup_size(128)
fn gauge(@builtin(global_invocation_id) tid:vec3u) {
    let i=tid.x;
    if i>=arrayLength(&src){return;}
    let q=points[i];
    let x=src[i];
    let y=src[q.twin];
    let g=guides[i];
    let delta=x.xyz-y.xyz;
    var axis=g.xyz;
    if dot(delta,g.xyz)>1e-8 {axis=normalize(delta);}
    let share=x.w/max(1.0,x.w+y.w);
    dst[i]=vec4f(x.xyz+share*(axis*g.w-delta),x.w);
}
