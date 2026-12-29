// Pose-dependent collision mesh. Cells keep triangle IDs, never bind-pose distances.
struct BoneWeights { ids: vec4u, weight: vec4f }
@group(0) @binding(0) var<storage, read> local: array<f32>;
@group(0) @binding(1) var<storage, read> skin: array<BoneWeights>;
@group(0) @binding(2) var<storage, read> matrices: array<mat4x4f>;
@group(0) @binding(3) var<storage, read_write> body: array<vec4f>;
@group(0) @binding(4) var<storage, read> triangles: array<vec4u>;
@group(0) @binding(5) var<storage, read_write> heads: array<atomic<u32>>;
@group(0) @binding(6) var<storage, read_write> links: array<vec2u>;
@group(0) @binding(7) var<storage, read_write> meter: array<atomic<u32>>;

@compute @workgroup_size(128)
fn pose(@builtin(global_invocation_id) tid: vec3u) {
    let i = tid.x;
    if i >= arrayLength(&body) { return; }
    let v = vec4f(local[3*i], local[3*i+1], local[3*i+2], 1);
    let s = skin[i];
    var pos = vec3f(0);
    for (var j=0u; j<4; j++) {
        if s.weight[j] != 0.0 { pos += (matrices[s.ids[j]] * v).xyz * s.weight[j]; }
    }
    body[i] = vec4f(pos, 1);
}

@compute @workgroup_size(128)
fn grid(@builtin(global_invocation_id) tid: vec3u) {
    let i = tid.x;
    if i >= arrayLength(&triangles) { return; }
    let f = triangles[i];
    let a = body[f.x].xyz;
    let b = body[f.y].xyz;
    let c = body[f.z].xyz;
    let lo = cell(min(a,min(b,c))-vec3f(radius));
    let hi = cell(max(a,max(b,c))+vec3f(radius));
    if any(hi-lo>vec3i(24)) { atomicStore(&meter[1],1u); return; }
    for (var x=lo.x; x<=hi.x; x++) {
        for (var y=lo.y; y<=hi.y; y++) {
            for (var z=lo.z; z<=hi.z; z++) {
                let address = atomicAdd(&meter[0],1u)+1u;
                if address >= arrayLength(&links) { atomicStore(&meter[1],2u); return; }
                let last = atomicExchange(&heads[bucket(vec3i(x,y,z))],address);
                links[address] = vec2u(i,last);
            }
        }
    }
}

// The same resident vertices feed the diagnostic depth pass.
@vertex fn depth(@location(0) p: vec4f) -> @builtin(position) vec4f {
    return vec4f(p.x*0.8, p.y-0.9, 0.5+p.z*0.25, 1.0);
}
