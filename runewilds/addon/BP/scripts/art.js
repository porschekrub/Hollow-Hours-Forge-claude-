// The builder's toolkit: land that blends in, paths, trees, roofs with real slopes, towers with depth. Everything works through a kit c (see world.js).
export const lerp = (a, b, t) => a + (b - a) * t;
const soft = (t) => t * t * (3 - 2 * t);
/** smooth noise 0..1, patches about s blocks wide */
export const vn = (c, x, z, s, n = 0) => { const X = x / s, Z = z / s, i = Math.floor(X), j = Math.floor(Z), U = soft(X - i), V = soft(Z - j); return lerp(lerp(c.h(i, j, n + 300), c.h(i + 1, j, n + 300), U), lerp(c.h(i, j + 1, n + 300), c.h(i + 1, j + 1, n + 300), U), V); };
/** ground in patches instead of speckles: [[id, above, size], ...] over a main block; "nat" is whatever grows there already */
export const patches = (c, main, list) => (x, z) => { let k = 0; for (const [id, hi, s] of list) { k++; if (vn(c, x, z, s ?? 6, k * 17) + (c.h(x, z, k + 40) - 0.5) * 0.14 > hi) return id === "nat" ? c.nat : id; } return main === "nat" ? c.nat : main; };
/** a wall that is weathered low down and clean on top */
export const aged = (c, low, mid, high, H) => (x, y, z) => { const t = y / H + (vn(c, x * 1.3 + y * 0.7, z * 1.3 - y * 0.5, 3.2, 5) - 0.5) * 0.9, l = t < 0.22 ? low : t < 0.72 ? mid : high; return l[Math.floor(c.h(x * 3 + y, z * 5 - y, 7) * l.length)]; };
export const mix = (c, list) => (x, y, z) => list[Math.floor(c.h(x * 3 + y, z * 5 - y, 7) * list.length)];
export const box = (c, x1, y1, z1, x2, y2, z2, f, s) => { for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) { const b = typeof f === "string" ? f : f(x, y, z); if (b) c.put(x, y, z, b, s); } };
// a stair rises toward E, W, S or N
export const E = 0, W = 1, S = 2, N = 3, DX = [1, -1, 0, 0], DZ = [0, 0, 1, -1], BACK = [1, 0, 3, 2];
export const stair = (c, x, y, z, id, d, up) => c.put(x, y, z, id, { weirdo_direction: d, upside_down_bit: !!up });
export const slab = (c, x, y, z, id, top) => c.put(x, y, z, id, { "minecraft:vertical_half": top ? "top" : "bottom" });
const GRAIN = /_log$|_wood$|_stem$|pillar$|basalt$|bone_block|hay_block|chain$/;
export const beam = (c, x, y, z, id, axis) => c.put(x, y, z, id, GRAIN.test(id) ? { pillar_axis: axis } : undefined);
export const hang = (c, x, y, z, n = 1, id = "lantern") => { for (let k = 0; k < n; k++) c.put(x, y - k, z, "chain"); c.put(x, y - n, z, id, { hanging: true }); };
export const inward = (x, z) => (Math.abs(x) > Math.abs(z) ? (x > 0 ? W : E) : z > 0 ? N : S);
export const lamp = (c, x, y, z, wood = "spruce", id = "lantern", H = 3) => { c.put(x, y, z, "cobblestone_wall"); for (let k = 1; k < H; k++) c.put(x, y + k, z, wood + "_fence"); c.put(x, y + H, z, id); };

// ---- roofs
/** ridge along "x" or "z"; m: s stairs, f full, l slab, t trim stairs, g gable wall */
export function* gable(c, x1, z1, x2, z2, y, axis, m, over = 1) {
  const ax = axis === "x", a1 = (ax ? x1 : z1) - over, a2 = (ax ? x2 : z2) + over, b1 = (ax ? z1 : x1) - over, b2 = (ax ? z2 : x2) + over, P = (a, k, b, f, ...r) => f(c, ax ? a : b, k, ax ? b : a, ...r), up = ax ? [S, N] : [E, W];
  const n = Math.floor((b2 - b1) / 2);
  for (let i = 0; i <= n; i++) {
    const lo = b1 + i, hi = b2 - i;
    for (let a = a1; a <= a2; a++) {
      const edge = a === a1 || a === a2, id = edge ? m.t ?? m.s : typeof m.s === "function" ? m.s(a, i) : m.s;
      if (lo === hi) { P(a, y + i, lo, slab, m.l, false); if (!edge) P(a, y + i - 1, lo, (k, x, yy, z) => k.put(x, yy, z, m.f)); continue; }
      P(a, y + i, lo, stair, id, up[0]); P(a, y + i, hi, stair, id, up[1]);
      if (i && lo + 1 < hi + 2) { if (edge) { P(a, y + i - 1, lo, stair, id, up[1], true); P(a, y + i - 1, hi, stair, id, up[0], true); } else { P(a, y + i - 1, lo, (k, x, yy, z) => k.put(x, yy, z, m.f)); P(a, y + i - 1, hi, (k, x, yy, z) => k.put(x, yy, z, m.f)); } }
      if (hi - lo === 1) { P(a, y + i + 1, lo, slab, m.l, false); P(a, y + i + 1, hi, slab, m.l, false); }
    }
    if (m.g && i >= over) for (const a of [a1 + over, a2 - over]) for (let b = lo + 1; b < hi; b++) P(a, y + i, b, (k, x, yy, z) => k.put(x, yy, z, typeof m.g === "function" ? m.g(x, yy, z) : m.g));
  }
  yield;
}
/** a steep roof with four slopes; every step climbs `up` blocks */
export function* hip(c, x1, z1, x2, z2, y, m, up = 2, stop = 99) {
  for (let i = 0, k = y; x1 + i <= x2 - i && z1 + i <= z2 - i && i < stop; i++) {
    const X1 = x1 + i, X2 = x2 - i, Z1 = z1 + i, Z2 = z2 - i;
    for (let x = X1; x <= X2; x++) for (let z = Z1; z <= Z2; z++) { const e = x === X1 || x === X2 || z === Z1 || z === Z2; if (!e) continue; for (let u = 0; u < (i ? up - 1 : 0); u++) c.put(x, k + u, z, typeof m.f === "function" ? m.f(x, k + u, z) : m.f); const top = k + (i ? up - 1 : 0); stair(c, x, top, z, i ? m.s : m.t ?? m.s, x === X1 ? E : x === X2 ? W : z === Z1 ? S : N); if (X2 - X1 < 2 || Z2 - Z1 < 2) slab(c, x, top + 1, z, m.l, false); }
    k += i ? up : 1; if (i % 2) yield;
  }
  yield;
}
/** a pointed roof that flares at the eaves */
export function* cone(c, cx, cz, r, y, m, H = Math.round(r * 2.3), top, bend = 0) {
  const lean = (k) => Math.round(bend * Math.max(0, k / H - 0.45) ** 1.6 * 4);
  const R = (k) => r * (1 - k / H) ** 1.18 + (k < 1 ? 0.5 : 0) + 0.25;
  for (let k = 0; k < H; k++) {
    const q = R(k), n = R(k + 1), M = Math.ceil(q);
    for (let x = -M; x <= M; x++) for (let z = -M; z <= M; z++) { const d = Math.hypot(x, z); if (d > q || d < n - 1.6) continue; const id = k === 0 ? m.t ?? m.s : m.s, X = cx + x + lean(k); if (id && d > n - 0.1 && d > 0.6) stair(c, X, y + k, cz + z, id, inward(x, z)); else c.put(X, y + k, cz + z, typeof m.f === "function" ? m.f(x, k, z) : m.f); }
    if (k % 3 === 2) yield;
  }
  const X = cx + lean(H); c.put(X, y + H, cz, m.k ?? m.f); if (top) for (let i = 0; i < top.length; i++) c.put(X, y + H + 1 + i, cz, top[i]);
}
export const flag = (c, x, y, z, a, b, H = 4) => { for (let k = 0; k < H; k++) c.put(x, y + k, z, "spruce_fence"); for (let i = 1; i <= 4; i++) for (let k = 0; k < 2; k++) if (i < 4 || k) c.put(x + i, y + H - 1 - k - (i > 2 ? 0 : 0), z + (i > 2 ? 1 : 0), k ? b : a); };

// ---- towers
/** a round tower with a foot, slit windows, a corbelled head, floors and a ladder. o: door [dx,dz], roof, wall, trim {f,s,l}, lit */
export function* rtower(c, cx, cz, r, H, o) {
  const T = o.trim, w = o.wall, M = r + 2;
  for (let y = 1; y <= H; y++) {
    const level = (y - 1) % 5 === 0 && y > 1, course = y === 7 || y === H - 3;
    for (let x = -M; x <= M; x++) for (let z = -M; z <= M; z++) {
      const d = Math.hypot(x, z);
      if (d <= r + 0.45) { const e = d > r - 0.75, flat = x === 0 || z === 0; let b = e ? (course ? T.f : w(cx + x, y, cz + z)) : level ? "spruce_planks" : "air"; if (e && flat && (y % 5 === 3 || y % 5 === 4) && y < H - 3) b = o.pane ?? "iron_bars"; c.put(cx + x, y, cz + z, b); }
      else if (d <= r + 1.4 && y === 1) stair(c, cx + x, y, cz + z, T.s, inward(x, z)); // the foot
      else if (d <= r + 1.4 && y === H - 1) stair(c, cx + x, y, cz + z, T.s, inward(x, z), true); // corbels
      else if (d <= r + 1.4 && y === H) c.put(cx + x, y, cz + z, w(cx + x, y, cz + z));
    }
    if (y % 4 === 0) yield;
  }
  if (o.door) for (let y = 1; y <= 3; y++) for (let k = r - 1; k <= r + 2; k++) c.put(cx + o.door[0] * k, y, cz + o.door[1] * k, "air");
  const lx = o.lad ?? 1; for (let y = 1; y <= H; y++) c.put(cx + lx * (r - 1), y, cz + (r > 3 ? 1 : 0), "ladder", { facing_direction: lx > 0 ? 4 : 5 });
  for (let y = 5; y <= H; y += 5) c.put(cx - lx * (r - 1), y, cz, o.lamp ?? "lantern", { hanging: true });
  const q = r + 1; for (let x = -M; x <= M; x++) for (let z = -M; z <= M; z++) { const d = Math.hypot(x, z); if (d > q + 0.45 || d < q - 0.55) continue; const k = Math.round((Math.atan2(z, x) / 6.283) * 8 * r) & 1; c.put(cx + x, H + 1, cz + z, w(cx + x, H, cz + z)); if (o.roof) c.put(cx + x, H + 2, cz + z, k ? T.wall : "air"); else if (k) c.put(cx + x, H + 2, cz + z, T.f); }
  if (o.roof) { for (let x = -M; x <= M; x++) for (let z = -M; z <= M; z++) { const d = Math.hypot(x, z); if (d <= q + 0.45 && d > q - 0.55) c.put(cx + x, H + 3, cz + z, T.f); } yield* cone(c, cx, cz, r + 1.3, H + 4, o.roof, o.high, o.top); }
  yield;
}

// ---- things that grow
export function blob(c, x, y, z, r, h, leaf, n, thin = 0.16) { const R = Math.ceil(r), U = Math.ceil(h); for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) for (let k = -U; k <= U; k++) { const d = Math.hypot(a / r, b / r, k / h) + (c.h(a + x * 3 + k * 7, b + z * 3, n + 60) - 0.5) * 0.3; if (d > 1 || (d > 0.8 && c.h(a + n, b + k * 5, 61) < thin)) continue; if (c.free(x + a, y + k, z + b)) c.put(x + a, y + k, z + b, typeof leaf === "function" ? leaf(a, k, b) : leaf); } }
export function oak(c, x, y, z, H = 7, o = {}) {
  const log = o.log ?? "oak_log", leaf = o.leaf ?? "oak_leaves", n = x * 5 + z * 3, sx = (c.h(x, z, 71) - 0.5) * 0.5, sz = (c.h(x, z, 72) - 0.5) * 0.5, s = o.s ?? 1; let X = x, Z = z;
  for (let k = 0; k < H; k++) { X = Math.round(x + sx * k * k * 0.08); Z = Math.round(z + sz * k * k * 0.08); c.put(X, y + k, Z, log); if (k === 0 && H > 6) for (let d = 0; d < 4; d++) if (c.h(x + d, z, 73) < 0.75 && c.free(X + DX[d], y, Z + DZ[d])) c.put(X + DX[d], y, Z + DZ[d], log.replace("_log", "_wood")); }
  const m = 3 + Math.floor(c.h(x, z, 74) * 2); for (let i = 0; i < m; i++) { const a = (i / m) * 6.283 + c.h(x, z, 75) * 6, q = (1.6 + c.h(i, x, 76) * 1.4) * s, px = Math.round(X + Math.cos(a) * q), pz = Math.round(Z + Math.sin(a) * q), py = y + H - 3 + Math.floor(c.h(i, z, 77) * 3); for (let t = 0; t < 1; t += 0.34) c.put(Math.round(lerp(X, px, t)), Math.round(lerp(y + H - 4, py, t)), Math.round(lerp(Z, pz, t)), log); blob(c, px, py, pz, 2.5 * s, 1.8 * s, leaf, n + i); }
  blob(c, X, y + H, Z, 2.9 * s, 2.3 * s, leaf, n + 9);
  if (o.drop) for (let i = 0; i < 26 * s; i++) { const a = c.h(i, x, 78) * 6.283, q = c.h(i, z, 79) * 4.2 * s, px = Math.round(X + Math.cos(a) * q), pz = Math.round(Z + Math.sin(a) * q); for (let k = y + H; k > y; k--) if (c.at(px, k, pz) === leaf && c.free(px, k - 1, pz)) { const L = 1 + Math.floor(c.h(i, 3, 80) * o.drop); for (let u = 1; u <= L && c.free(px, k - u, pz) && k - u > y; u++) c.put(px, k - u, pz, leaf); break; } }
}
export function pine(c, x, y, z, H = 11, leaf = "spruce_leaves", log = "spruce_log") {
  for (let k = 0; k < H; k++) c.put(x, y + k, z, log); const n = H - 2, w = H * 0.27 + 0.6;
  for (let k = 2; k <= H + 1; k++) { const t = (k - 2) / n, r = w * (1 - t) * (k % 3 === 2 ? 1 : k % 3 === 0 ? 0.72 : 0.45) + 0.35, R = Math.ceil(r); for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) { if (Math.hypot(a, b) > r + (c.h(a + x, b + z + k * 9, 81) - 0.5) * 0.6) continue; if (c.free(x + a, y + k, z + b)) c.put(x + a, y + k, z + b, leaf); } }
  c.put(x, y + H + 1, z, leaf);
}
export function palm(c, x, y, z, H = 8) { const a = c.h(x, z, 82) * 6.283; let X = x, Z = z; for (let k = 0; k < H; k++) { X = Math.round(x + Math.cos(a) * k * k * 0.035); Z = Math.round(z + Math.sin(a) * k * k * 0.035); c.put(X, y + k, Z, k % 3 ? "jungle_log" : "stripped_jungle_log"); } for (let i = 0; i < 8; i++) { const t = (i / 8) * 6.283, L = i % 2 ? 3 : 4; for (let k = 1; k <= L; k++) c.put(Math.round(X + Math.cos(t) * k), y + H - (k > 2 ? k - 2 : 0), Math.round(Z + Math.sin(t) * k), "jungle_leaves"); } c.put(X, y + H, Z, "jungle_leaves"); }
export function dead(c, x, y, z, H = 6, log = "dark_oak_log") { let X = x, Z = z; for (let k = 0; k < H; k++) { if (k > 2 && c.h(x, k, 83) < 0.4) X += c.h(x, k, 84) < 0.5 ? 1 : -1; c.put(X, y + k, Z, log); } for (let i = 0; i < 4; i++) { const k = 2 + Math.floor(c.h(i, x, 85) * (H - 2)), d = i % 4; let px = X, pz = Z; for (let u = 1; u <= 3; u++) { px = X + DX[d] * u; pz = Z + DZ[d] * u; if (u < 2 + (i & 1)) beam(c, px, y + k + (u > 1 ? 1 : 0), pz, log, d < 2 ? "x" : "z"); } } c.put(X, y + H, Z, "dark_oak_fence"); }
const SOIL = /^(grass_block|dirt|podzol|moss_block|coarse_dirt|mycelium|mud|dirt_with_roots)$/;
/** scatters plants on real soil only: [[id, weight], ...] */
export function* flora(c, R, n, list, o = {}) {
  const sum = list.reduce((a, b) => a + b[1], 0);
  for (let i = 0; i < n; i++) {
    const a = c.h(i, 1, o.seed ?? 90) * 6.283, d = Math.sqrt(c.h(i, 2, o.seed ?? 90)) * R, x = Math.round(Math.cos(a) * d), z = Math.round(Math.sin(a) * d); if (d < (o.min ?? 0)) continue;
    let y; for (let k = o.top ?? 4; k >= (o.low ?? -4); k--) { const b = c.at(x, k, z); if (b === "air") continue; if (SOIL.test(b) || (o.on && o.on.test(b))) y = k; break; } if (y === undefined || !c.free(x, y + 1, z)) continue;
    let k = vn(c, x, z, 5, 91) * 0.6 * sum + c.h(i, 3, 92) * 0.4 * sum, id = list[0][0]; for (const [q, w] of list) { if ((k -= w) <= 0) { id = q; break; } }
    if (id === "tall_grass" || id === "large_fern" || id === "lilac" || id === "peony" || id === "rose_bush" || id === "sunflower") { if (!c.free(x, y + 2, z)) continue; c.put(x, y + 1, z, id, { upper_block_bit: false }); c.put(x, y + 2, z, id, { upper_block_bit: true }); }
    else if (id === "pink_petals" || id === "wildflowers") c.put(x, y + 1, z, id, { growth: Math.floor(c.h(i, 4, 93) * 4) });
    else c.put(x, y + 1, z, id);
    if (i % 40 === 39) yield;
  }
  yield;
}
export const MEADOW = [["short_grass", 9], ["tall_grass", 2], ["poppy", 1], ["oxeye_daisy", 2], ["short_grass", 5], ["cornflower", 1.6], ["dandelion", 1.2], ["fern", 2], ["allium", 1]];
/** a trodden way along points [x, z]; broken at the edges */
export function path(c, pts, w = 1.3, mats = ["grass_path", "grass_path", "gravel", "coarse_dirt"], y = 0) {
  for (let i = 1; i < pts.length; i++) { const [x1, z1] = pts[i - 1], [x2, z2] = pts[i], n = Math.ceil(Math.hypot(x2 - x1, z2 - z1) * 2); for (let k = 0; k <= n; k++) { const t = k / n, px = lerp(x1, x2, t) + Math.sin((k + i * 9) * 0.35) * 0.5, pz = lerp(z1, z2, t) + Math.cos((k + i * 5) * 0.3) * 0.5, R = Math.ceil(w) + 1; for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) { const X = Math.round(px + a), Z = Math.round(pz + b), d = Math.hypot(X - px, Z - pz); if (d > w + (c.h(X, Z, 95) - 0.5) * 0.9) continue; for (let u = y + 3; u >= y - 3; u--) { const q = c.at(X, u, Z); if (q === "air" || /grass$|fern|flower|poppy|daisy|petals/.test(q)) continue; if (SOIL.test(q) || /sand|snow$|gravel|stone$|end_stone|calcite/.test(q)) c.put(X, u, Z, mats[Math.floor(c.h(X, Z, 96) * mats.length)]); break; } } } }
}
/** a pond with a bank; r wobbles */
export function pond(c, x, z, r, o = {}) { const R = Math.ceil(r) + 2; for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) { const t = Math.atan2(b, a), d = Math.hypot(a, b), q = r * (0.86 + 0.14 * Math.sin(t * 3 + x) + 0.08 * Math.sin(t * 5 + z)); if (d < q) { c.put(x + a, 0, z + b, "water"); c.put(x + a, -1, z + b, d < q - 1.4 ? "water" : o.bed ?? "clay"); c.put(x + a, -2, z + b, o.bed ?? "clay"); for (let k = 1; k < 4; k++) if (!c.free(x + a, k, z + b)) c.put(x + a, k, z + b, "air"); if (!o.bare && c.h(a, b, 97) < 0.07) c.put(x + a, 1, z + b, "waterlily"); } else if (d < q + 1.1) c.put(x + a, 0, z + b, o.bank ?? (c.h(a, b, 98) < 0.4 ? "gravel" : "sand")); } }
export function rock(c, x, y, z, r, m) { const R = Math.ceil(r); for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) for (let k = -1; k <= R; k++) if (Math.hypot(a, b, k * 1.25) + (c.h(a + x, b + z + k * 5, 99) - 0.5) * 0.8 < r) c.put(x + a, y + k, z + b, m(x + a, y + k, z + b)); }
export function vines(c, x, y, z, bit, L, n) { for (let k = 0; k < L; k++) { if (!c.free(x, y - k, z)) break; c.put(x, y - k, z, "vine", { vine_direction_bits: bit }); if (c.h(x + n, z + k, 100) < 0.16) break; } }
