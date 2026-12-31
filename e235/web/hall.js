// The hall over Shimbashi: a flat space frame of tubes on round columns, 18.5 m apart along the line, closed by a ribbed
// band to the west and at both ends, open to the east. Measured on the photographs of platforms 1 to 6 and of the square.
export const HG = 7.05, TZ = 8.78, TH = 1.9; // underside of the girders over the floor; lower grid over the rail; depth of the frame
export function hallOf(D) {
  const O = [1421, 11], l = Math.hypot(1, .612), ax = [1 / l, -.612 / l], uv = (x, z) => [(x - O[0]) * ax[0] + (z - O[1]) * ax[1], -(x - O[0]) * ax[1] + (z - O[1]) * ax[0]], xz = (u, v) => [O[0] + ax[0] * u - ax[1] * v, O[1] + ax[1] * u + ax[0] * v];
  const U = 89, VE = -24.6, g = [...Array(10).keys()].map(i => -83.25 + 18.5 * i), W = [], w = (D.wall[69] || {p: []}).p; for (let i = 0; i < w.length; i += 2) W.push(uv(w[i], w[i + 1]));
  const wall = u => { for (let i = 1; i < W.length; i++) { const [a, b] = [W[i - 1], W[i]]; if ((a[0] - u) * (b[0] - u) <= 0 && a[0] !== b[0]) return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]); } return 20; };
  // stretches of the roof: between two girders each, the west edge keeps clear of the parapet
  const E = [-U, ...g, U], bay = E.slice(1).map((b, i) => { const a = E[i], n = Math.round((b - a) / 3.083); let v = 22.3; for (let k = 0; k <= 6; k++) v = Math.min(v, wall(a + (b - a) * k / 6) - 1.0); return {a, b, n, w: v, m: Math.round((v - VE) / 3)}; });
  return {U, VE, g, uv, xz, ax, bay, wall, in: (x, z, d = 0) => { const [u, v] = uv(x, z); return Math.abs(u) < U + d && v > -28 && v < 27; }};
}
export function buildHall({H, add, quad, beam, chan, pole, PH, parts}) {
  const {xz, ax, VE, U, bay, g} = H, P = (u, v, y) => { const [x, z] = xz(u, v); return [x, y, z]; }, D3 = (du, dv) => [ax[0] * du - ax[1] * dv, 0, ax[1] * du + ax[0] * dv], UP = [0, 1, 0], DN = [0, -1, 0], WH = [.60, .61, .59], GR = [.60, .61, .60], y0 = PH + HG, yg = y0 + .29, DK = TZ + TH + .16, FB = 8.3, FT = 11.7, LP = {lamp: true};
  const near = (u, v, w) => Math.min(U - Math.abs(u), v - VE, w - v), ao = (u, v, w) => .30 + .55 * Math.exp(-Math.max(0, near(u, v, w)) / 5.5);
  bay.forEach((q, j) => { const du = (q.b - q.a) / q.n, dv = (q.w - VE) / q.m;
    for (let i = 0; i < q.n; i++) for (let k = 0; k < q.m; k++) { const u = q.a + du * (i + .5), v = VE + dv * (k + .5), [x, z] = xz(u, v), last = j === bay.length - 1 && i === q.n - 1; add('trm', x, TZ, z, ax[0], ax[1], {...LP, sx: du / (18.5 / 6), sy: dv / 3});
      // the deck: ribbed sheet, dark towards the middle where little light comes in
      if (i % 2 === 0) { const a = u - du / 2, b = Math.min(q.b, a + 2 * du), c = v - dv / 2, d = v + dv / 2, A = [ao(a, c, q.w), ao(b, c, q.w), ao(b, d, q.w), ao(a, d, q.w)], tm = [a, c, b, c, b, d, a, d]; quad(P(a, c, DK), P(b, c, DK), P(b, d, DK), P(a, d, DK), DN, {t: 'sheet', col: [.62, .625, .615], rough: .7, lamp: true, ao: A, tm}); quad(P(a, c, DK + .10), P(b, c, DK + .10), P(b, d, DK + .10), P(a, d, DK + .10), UP, {t: 'sheet', col: [.50, .51, .51], rough: .75, ao: 1, tm}); } }
    // outer lines that close the grids
    beam(P(q.a, q.w, TZ), P(q.b, q.w, TZ), .11, .11, .10, {col: WH}); beam(P(q.a, VE, TZ + TH - .02), P(q.b, VE, TZ + TH - .02), .11, .11, .10, {col: WH});
    // raised strips on the deck
    for (let v = VE + 3; v < q.w - 1; v += 6.1) for (const [n, o0, o1, h0, h1] of [[UP, -.22, .22, .30, .30], [D3(0, -1), -.22, -.22, .10, .30], [D3(0, 1), .22, .22, .10, .30]]) quad(P(q.a, v + o0, DK + h0), P(q.b, v + o0, DK + h0), P(q.b, v + o1, DK + h1), P(q.a, v + o1, DK + h1), n, {t: 'paint', col: [.44, .45, .455], rough: .7, ao: .95});
    // band: west side of this stretch, returns where the edge steps
    const band = (u0, v0, u1, v1, n) => { const l = Math.hypot(u1 - u0, v1 - v0), N = Math.max(1, Math.round(l / 6)); for (let i = 0; i < N; i++) { const f = i / N, h = (i + 1) / N, a = [u0 + (u1 - u0) * f, v0 + (v1 - v0) * f], b = [u0 + (u1 - u0) * h, v0 + (v1 - v0) * h], tm = [l * f, 0, l * h, 0, l * h, FT - FB, l * f, FT - FB], o = .07, p = (c, d, y) => P(c[0] + n[0] * d, c[1] + n[1] * d, y), nn = D3(...n), mm = nn.map(v => -v);
        quad(p(a, o, FB), p(b, o, FB), p(b, o, FT), p(a, o, FT), nn, {t: 'sheet', col: GR, rough: .55, ao: .97, tm: tm.map(v => v * 1.6)}); quad(p(a, -o, FB), p(b, -o, FB), p(b, -o, DK), p(a, -o, DK), mm, {t: 'sheet', col: [.50, .505, .495], rough: .7, lamp: true, ao: [.62, .62, .40, .40], tm: tm.map(v => v * 1.6)}); quad(p(a, -o, FB), p(b, -o, FB), p(b, o, FB), p(a, o, FB), DN, {t: 'paint', col: GR, ao: .7}); quad(p(a, -o, FT), p(b, -o, FT), p(b, o, FT), p(a, o, FT), UP, {t: 'paint', col: GR, ao: 1}); quad(p(a, -o, DK), p(b, -o, DK), p(b, -o, FT), p(a, -o, FT), mm, {t: 'paint', col: GR, ao: .8});
        // railing on top
        const R = {col: [.55, .56, .56], ao: .9, lamp: false}; for (const h of [.45, .95]) chan(p(a, 0, FT + h), p(b, 0, FT + h), .035, .035, R); { const c = p(a, 0, 0); pole(c[0], c[2], ax[0], ax[1], FT, FT + .97, .025); } } };
    band(q.a, q.w, q.b, q.w, [0, 1]); const r = bay[j + 1]; if (r && Math.abs(r.w - q.w) > .05) band(q.b, Math.min(q.w, r.w), q.b, Math.max(q.w, r.w), [q.w > r.w ? 1 : -1, 0]); if (!j) band(-U, VE, -U, q.w, [-1, 0]); if (!r) band(U, VE, U, q.w, [1, 0]);
    // east edge: gutter
    beam(P(q.a, VE - .12, DK - .12), P(q.b, VE - .12, DK - .12), .34, .34, .22, {col: GR, lamp: false, ao: .85}); });
  // girders across the hall at every column, lengthwise from column to column
  const B = {col: WH, rough: .5, ao: .5}, C = parts.map(({P: q, part, G0}) => g.map((u, j) => { const s = G0.l[G0.n0 + 1 + 2 * j], c = q.sec(s), m = q.geo(s, q.two(s)).m, x = c.w.x - c.w.dz * m, z = c.w.z + c.w.dx * m; add(part, x, PH, z, ax[0], ax[1], LP); return [...H.uv(x, z), s]; }));
  g.forEach((u, j) => { const w = Math.min(bay[j].w, bay[j + 1].w), n = 8; for (let i = 0; i < n; i++) { const a = VE + .25 + (w - VE - .4) * i / n, b = VE + .25 + (w - VE - .4) * (i + 1) / n; beam(P(u, a, yg), P(u, b, yg), .54, .54, .34, B); } });
  for (const c of C) for (let j = 0; j <= g.length; j++) { const a = j ? c[j - 1] : [-U + .3, c[0][1]], b = c[j] || [U - .3, c[j - 1][1]], n = 3; for (let i = 0; i < n; i++) beam(P(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, yg), P(a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n, yg), .46, .46, .28, B); }
  // short stubs between girder and grid
  g.forEach((u, j) => { const q = bay[Math.min(j + 1, bay.length - 1)], dv = (q.w - VE) / q.m; for (let k = 0; k <= q.m; k += 2) { const v = VE + dv * k; if (v > Math.min(bay[j].w, bay[j + 1].w)) continue; const p = P(u, v, y0 + .55), t = P(u, v, TZ); for (const [a, b] of [[1, 0], [0, 1]]) quad([p[0] - ax[0] * .07 * a + ax[1] * .07 * b, p[1], p[2] - ax[1] * .07 * a - ax[0] * .07 * b], [p[0] + ax[0] * .07 * a - ax[1] * .07 * b, p[1], p[2] + ax[1] * .07 * a + ax[0] * .07 * b], [t[0] + ax[0] * .07 * a - ax[1] * .07 * b, t[1], t[2] + ax[1] * .07 * a + ax[0] * .07 * b], [t[0] - ax[0] * .07 * a + ax[1] * .07 * b, t[1], t[2] - ax[1] * .07 * a - ax[0] * .07 * b], a ? D3(0, 1) : D3(1, 0), {t: 'paint', col: WH, lamp: true, ao: .4}); } });
}
