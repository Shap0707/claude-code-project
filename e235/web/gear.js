// Running gear: 22 bogies, each part moved the way it moves on the rails. Geometry, shade and dust: src/truck.py, truck_mesh.py.
import * as THREE from 'three';
import {loadKit} from './kit.js';
export async function loadGear({R, file, json, small, dirty}) {
  const {J, U, make, geo} = await loadKit({R, file, json, dirty, name: 'gear', wheel: true}), C = J.C, mat = make(0), matC = make(1), matB = make(2);
  const W = new THREE.Group(); W.name = 'gear'; const parts = {}, MIR = ['half', 'box', 'boxs'], N = {half: 22, midM: 12, midT: 10, lead: 2, box: 44, boxs: 20, wheelM: 24, wheelT: 20, cap: 68, capb: 68, coup: 24, air: 44, shoe: 88, rod: 44, top: 22, cock: 22, u_M: 3, u_M2: 3, u_Tc: 2, u_Tm: 1, u_T7: 1, u_T: 1}, UK = [, 'u_Tc', 'u_M2', 'u_M', 'u_Tm', 'u_M2', 'u_M', 'u_T7', 'u_M2', 'u_M', 'u_T', 'u_Tc'];
  for (const k in J.P) for (const flip of MIR.includes(k) ? [false, true] : [false]) { const g = geo(k, flip); parts[k + (flip ? '~' : '')] = g.map((q, l) => { const e = new THREE.InstancedMesh(q, k === 'cap' ? matC : k === 'capb' ? matB : mat, N[k]); e.frustumCulled = false; e.receiveShadow = true; e.count = 0; e.visible = false; e.userData = {tri: q.index.count / 3, l, S: new THREE.Matrix4().makeScale(1 / J.P[k].sc, 1 / J.P[k].sc, 1 / J.P[k].sc)}; W.add(e); return e; }); }
  // ---------- where everything is ----------
  const V3 = THREE.Vector3, M4 = THREE.Matrix4, RZ = new M4().makeRotationY(Math.PI), FAR = new M4().makeRotationX(Math.PI).multiply(new M4().makeRotationZ(-C.FAR)), rnd = (i, k = 1) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); }, TAU = 6.283185307;
  const KIND = n => [1, 11].includes(n) ? 'T' : [4, 7, 10].includes(n) ? 'T' : 'M', bogies = []; for (let n = 1; n <= 11; n++) for (const i of [0, 1]) bogies.push({n, i, sg: i ? -1 : 1, kind: KIND(n), lead: n === 1 && !i || n === 11 && i, ph: rnd(n * 2 + i) * TAU, tw: [rnd(n * 2 + i, 2) * TAU, rnd(n * 2 + i, 3) * TAU], body: new M4(), frame: new M4(), axle: [new M4(), new M4()], c: new THREE.Sphere(new V3(), 2.6), lod: -1, on: true});
  // small motions, all of them functions of the distance run and the speed, so that a film frame can be drawn again
  const st = {s: 0, v: 0, acc: 0, brakeM: 1, brakeT: 1}, wave = (s, L, p) => Math.sin(TAU * s / L + p);
  const sway = (n, s, v, acc) => { const k = Math.min(1.25, v / 16), p = n * 1.7; return {y: k * (.0026 * wave(s, 17.3, p) + .0014 * wave(s, 8.1, p * 2.3)), z: k * (.0040 * wave(s, 27.1, p * .7) + .0018 * wave(s, 11.7, p * 1.9)), roll: k * (.0022 * wave(s, 33.7, p * 1.3) + .0011 * wave(s, 12.9, p)), pitch: k * .0004 * wave(s, 19.9, p * 2.1) + .0011 * acc}; };
  const a = new V3(), b = new V3(), c = new V3(), m1 = new M4(), m2 = new M4(), m3 = new M4(), q1 = new THREE.Quaternion(), ONE = new V3(1, 1, 1), UP = new V3(0, 1, 0), basis = (m, o, x, y, z) => m.makeBasis(x, y, z).setPosition(o);
  // at(d, lat): point on the centre line d metres ahead of the middle of the train; car(n): matrix of the car body
  let at = null, car = null, shown = () => true; const bind = o => { at = o.at; car = o.car; if (o.shown) shown = o.shown; };
  const setState = o => { Object.assign(st, o); const turn = Math.abs(st.v) / 60 / (TAU * C.RW); U.blur.value = turn * .55; U.fade.value = THREE.MathUtils.smoothstep(Math.abs(st.v), 4.2, 8.5); };
  const X = new V3(), Z = new V3(), Y = new V3(), A = [new V3(), new V3()], pt = new V3();
  function place(g) { // all matrices of one bogie
    const d0 = (6 - g.n) * 20 + g.sg * 6.9, k = Math.min(1.2, st.v / 14), lat = [0, 0]; for (const e of [0, 1]) { const d = d0 + (e ? -C.WB : C.WB), s = st.s + d; lat[e] = .0018 * Math.min(1, st.v / 6) * wave(s, 9.6, g.ph) + (g.out || 0); at(d, lat[e], A[e]); }
    X.subVectors(A[0], A[1]); X.y = 0; X.normalize(); Z.set(-X.z, 0, X.x); const s = st.s + d0, bz = k * (.0019 * wave(s, 7.7, g.ph) + .0012 * wave(s, 3.1, g.ph * 2)), pi = k * .0013 * wave(s, 5.3, g.ph * 3) + .0006 * st.acc, ro = k * .0016 * wave(s, 8.9, g.ph * 1.6);
    // frame: rides on the axle springs
    c.addVectors(A[0], A[1]).multiplyScalar(.5); c.y = bz; const x2 = a.copy(X).setY(pi).normalize(), z2 = b.copy(Z).setY(ro).normalize(); Y.crossVectors(z2, x2).normalize(); z2.crossVectors(x2, Y); g.frame.makeBasis(x2, Y, z2).setPosition(c); if (g.i) g.frame.multiply(RZ);
    // axles: on the rails, each with an angle of its own
    for (const e of [0, 1]) { const d = d0 + (e ? -C.WB : C.WB); g.axle[e].makeBasis(X, UP, Z).setPosition(A[e].x, C.RW, A[e].z).multiply(m1.makeRotationZ(-((st.s + d) / C.RW + g.tw[e]) % TAU)); }
    g.body.copy(car(g.n)).multiply(m1.makeTranslation(g.sg * 6.9, 0, 0)); if (g.i) g.body.multiply(RZ); g.c.center.set(c.x, .55, c.z); g.bz = bz; g.pi = pi; g.ro = ro; const e = g.body.elements, t = g.i ? -1 : 1; g.curve = Math.asin(Math.max(-1, Math.min(1, (e[0] * (A[0].z - A[1].z) - e[2] * (A[0].x - A[1].x)) * t / (2 * C.WB)))) / (g.sg * 6.9); }
  const put = (part, l, m) => { const e = parts[part]?.[l]; if (!e || e.count >= e.instanceMatrix.count) return; e.setMatrixAt(e.count++, m3.multiplyMatrices(m, e.userData.S)); };
  const swing = (f, q, dz, m) => { // axle box turns about the pin in the frame; dz: rise of the axle against the frame
    m.copy(f); if (q) m.multiply(RZ); return m.multiply(m1.makeTranslation(C.PV[0], C.PV[1], 0)).multiply(m2.makeRotationZ(dz / (C.WB - C.PV[0]))).multiply(m1.makeTranslation(-C.PV[0], -C.PV[1], 0)); };
  function draw(g, l) {
    const f = g.frame, mk = g.kind === 'M', L = m2b, fl = g.i ? -1 : 1; put('half', l, f); put('half~', l, f); put(mk ? 'midM' : 'midT', l, f); if (g.lead) put('lead', l, f); put('top', l, g.body); put('cock', l, g.body);
    for (const q of [0, 1]) for (const mir of [0, 1]) { // four axle boxes: q = end away from the car end, mir = other side
      const x = (q ? -1 : 1) * fl * C.WB, z = (mir ? 1 : -1) * (q ? -1 : 1) * fl * .845, dz = -(g.bz + g.pi * x + g.ro * z); put((!mk && !q ? 'boxs' : 'box') + (mir ? '~' : ''), l, swing(f, q, dz, L)); }
    for (const e of [0, 1]) { const w = g.axle[e], outer = (e === 0) === (g.i === 0); put(mk ? 'wheelM' : 'wheelT', l, w); if ((mk || !outer) && l < 3) { m4.multiplyMatrices(w, FAR); if (U.fade.value < 1) { put('cap', l, w); put('cap', l, m4); } if (U.fade.value > 0) { put('capb', l, w); put('capb', l, m4); } } }
    if (l > 2) return;
    if (mk && l < 2) for (const q of [0, 1]) { L.copy(f); if (q) L.multiply(RZ); const turn = (st.s / C.RW * 7.07 + g.tw[q] * 3) * (q ? -1 : 1) * fl; put('coup', l, L.multiply(m1.makeTranslation(C.MOT[0], C.MOT[1], 0)).multiply(m2.makeRotationZ(turn % TAU))); }
    const br = mk ? st.brakeM : st.brakeT; for (const q of [0, 1]) for (const y of [0, 1.126]) { L.copy(f); if (q) L.multiply(RZ); put('shoe', l, L.multiply(m1.makeTranslation(C.WB - .0075 * (1 - br), C.RW, y))); }
    for (const z of [-1, 1]) { // air spring: foot on the frame, head under the floor; levelling rod likewise
      a.set(0, C.AIRZ, z * C.YS).applyMatrix4(f); b.set(0, C.AIRZ + C.AIRH, z * C.YS).applyMatrix4(g.body).sub(a).divideScalar(C.AIRH); X.setFromMatrixColumn(f, 0); Z.setFromMatrixColumn(f, 2); put('air', l, basis(L, a, X, b, Z));
      if (l < 2) { a.set(C.ROD[0], C.ROD[2], z * C.ROD[1]).applyMatrix4(f); b.set(C.ROD[0], C.ROD[2] + C.RODH, z * C.ROD[1]).applyMatrix4(g.body).sub(a).divideScalar(C.RODH); put('rod', l, basis(L, a, X, b, Z)); } } }
  const m2b = new M4(), cs = new THREE.Sphere(new V3(), 6.6), m4 = new M4(), fr = new THREE.Frustum(), pv = new M4(), near = small ? [2.6, 9, 26] : [6.5, 19, 55];
  const update = cam => { if (!at) return; cam.updateMatrixWorld(); fr.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const k in parts) for (const e of parts[k]) e.count = 0;
    for (const g of bogies) { const d0 = (6 - g.n) * 20 + g.sg * 6.9; if (!shown(g.n)) { g.lod = -1; continue; } at(d0, 0, g.c.center); g.c.center.y = .55; if (!fr.intersectsSphere(g.c)) { g.lod = -1; continue; } const d = cam.position.distanceTo(g.c.center) * Math.tan(cam.fov * .00873) / .306; if (d > 700) { g.lod = -1; continue; } const l = d < near[0] ? 0 : d < near[1] ? 1 : d < near[2] ? 2 : 3; g.lod = l; g.out = -Math.max(-.006, Math.min(.006, (g.curve || 0) * 2)); place(g); draw(g, l); }
    for (let n = 1; n <= 11; n++) { if (!shown(n)) continue; at((6 - n) * 20, 0, cs.center); cs.center.y = .7; if (!fr.intersectsSphere(cs)) continue; const q = b.copy(cam.position).applyMatrix4(m2.copy(car(n)).invert()), d = Math.hypot(Math.max(0, Math.abs(q.x) - 5.3), q.y - .6, Math.max(0, Math.abs(q.z) - 1.2)) * Math.tan(cam.fov * .00873) / .306; if (d > 500) continue; const l = d < near[0] * .9 ? 0 : d < near[1] ? 1 : d < near[2] ? 2 : 3; m1.copy(car(n)); if (n === 11) m1.multiply(RZ); put(UK[n], l, m1); }
    for (const k in parts) for (const e of parts[k]) { e.visible = e.count > 0; if (e.count) e.instanceMatrix.needsUpdate = true; } };
  const setTime = t => { for (const k in parts) for (const e of parts[k]) e.castShadow = t === 'dusk' && e.userData.l > 0 && /half|wheel|mid|box|top|lead|u_/.test(k); };
  return {W, bind, setState, st, sway, update, setTime, bogies, parts, U, mats: [mat, matC, matB], place, C, make, J};
}
