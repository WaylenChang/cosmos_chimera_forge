const radius = 0.003;
fn cell(p:vec3f) -> vec3i { return vec3i(floor(p/0.012)); }
fn bucket(p:vec3i) -> u32 {
    let h = vec3u(p)*vec3u(73856093,19349663,83492791);
    return (h.x ^ h.y ^ h.z) & 262143u;
}
