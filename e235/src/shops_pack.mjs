import fs from 'fs'; const [dir, out, nm] = process.argv.slice(2), {MeshoptEncoder: E, MeshoptSimplifier: Z} = await import('file://' + nm + '/meshoptimizer/index.js'); await E.ready; await Z.ready;
const J = JSON.parse(fs.readFileSync(dir + '/a.json')), B = fs.readFileSync(dir + '/a.bin'), parts = []; let off = 0; const put = u => { const o = off; parts.push(Buffer.from(u)); off += u.length; const p = -off & 3; if (p) { parts.push(Buffer.alloc(p)); off += p; } return [o, u.length]; };
const mods = {}; let tot = [0, 0, 0], nv = 0;
for (const m of J.meta) {
  const V = new Uint8Array(B.subarray(m.v, m.v + m.n * 24)), I = new Uint32Array(B.buffer.slice(B.byteOffset + m.i, B.byteOffset + m.i + m.t * 12)), [map, uniq] = E.reorderMesh(I, true, true), W = new Uint8Array(uniq * 24);
  for (let i = 0; i < m.n; i++) if (map[i] !== 0xffffffff) W.set(V.subarray(i * 24, i * 24 + 24), map[i] * 24);
  const P = new Float32Array(uniq * 3), dv = new DataView(W.buffer); for (let i = 0; i < uniq; i++) for (let k = 0; k < 3; k++) P[3 * i + k] = dv.getInt16(i * 24 + 2 * k, true) / 2048;
  const lods = [I]; if (m.layer !== 'glass') { const sc = Z.getScale(P, 3); for (const [q, e] of [[.30, .025], [.08, .10]]) { const [L] = Z.simplify(I, P, 3, Math.floor(I.length * q / 3) * 3, e / sc, ['Prune', 'Permissive']); lods.push(L); } }
  const small = uniq < 65536, enc = L => { const a = small ? new Uint16Array(L) : L; return [...put(E.encodeIndexBuffer(new Uint8Array(a.buffer, a.byteOffset, a.byteLength), a.length, small ? 2 : 4)), a.length]; };
  (mods[m.name] ??= {...J.ex[m.name], l: {}}).l[m.layer] = {n: uniq, s: small ? 2 : 4, v: put(E.encodeVertexBufferLevel(W, uniq, 24, 3, 0)), i: lods.map(enc)}; nv += uniq; lods.forEach((L, i) => tot[i] += L.length / 3); console.log(m.name, m.layer, 'vertices', uniq, 'triangles', lods.map(L => L.length / 3).join(' / '));
}
const bin = Buffer.concat(parts); fs.writeFileSync(out, JSON.stringify({P: J.P, RX: J.RX, RY: J.RY, LMAX: J.LMAX, tile: J.tile, sign: J.sign, pink: J.pink, mods, bin: bin.toString('base64')})); console.log('vertices', nv, 'triangles', tot.join(' / '), 'MB', (fs.statSync(out).size / 1e6).toFixed(2));
