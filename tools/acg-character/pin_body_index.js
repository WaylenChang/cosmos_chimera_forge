// Browser/Node probe for the indexed Amemori room mesh. No renderer state changes.
// Call from a verified body-only view BEFORE the measured action, then keep the
// same mesh and vertex order. The trusted digest is from the pinned GLB, not a draw.
async function pinBodyIndex(mesh, expectedSHA256) {
  const source = mesh.geometry;
  const n = source.attributes.position.count;
  const raw = source.index.array;
  const range = source.drawRange;
  if (!n || !raw.length || raw.length % 3 || range.start !== 0 || !(range.count >= raw.length)) {
    throw new Error('Expected a full, unmasked triangle list');
  }
  const index = Uint32Array.from(raw);
  const vertices = new Set(index);
  for (const i of vertices) if (i >= n) throw new Error('Index exceeds vertex count');
  const bytes = await globalThis.crypto.subtle.digest('SHA-256', index);
  const sha256 = Array.from(new Uint8Array(bytes), v => v.toString(16).padStart(2, '0')).join('');
  if (sha256 !== expectedSHA256) throw new Error('Body topology differs from the sealed reference');
  const attributes = ['skinIndex', 'skinWeight'].map(key => [key, source.attributes[key].array.slice()]);
  const skeleton = mesh.skeleton;
  if (!skeleton) throw new Error('Missing skinned body');
  const receipt = Object.freeze({sha256, vertices: vertices.size, triangles: index.length / 3});
  return Object.freeze({
    receipt,
    // Take a working copy for the sampler. Contact and position passes must use
    // this same topology with the CURRENT dressed bone transforms and positions.
    copyFor(current) {
      const g = current.geometry;
      if (current !== mesh || current.skeleton !== skeleton || g.attributes.position.count !== n) {
        throw new Error('Body changed. Pin again before replay');
      }
      for (const [key, saved] of attributes) {
        const live = g.attributes[key].array;
        if (live.length !== saved.length || saved.some((v, i) => v !== live[i])) {
          throw new Error('Body binding changed: ' + key);
        }
      }
      return index.slice();
    },
    // Require this at each measured tick on the actual input, before remapping.
    verify(input) {
      if (input.length !== index.length || index.some((v, i) => input[i] !== v)) {
        throw new Error('Partial or reordered skin. Discard this screen');
      }
      return receipt;
    }
  });
}

if (typeof module !== 'undefined') module.exports = {pinBodyIndex};
