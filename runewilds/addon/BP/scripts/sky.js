// The Skylands: a dimension of its own, empty until you arrive. Islands rise around whoever walks there, joined by rope bridges,
// with a castle at the heart of it. Fall off and the wind throws you back.
import { world, system, BlockVolume } from "@minecraft/server";
import { KINDS } from "./sites.js";
import { MOBS_OF } from "./realms.js";
import { kit, hold } from "./world.js";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx, near, canHit } from "./util.js";
import { REALMS } from "./loot.js";

export const SKY = "rw:skylands", STEP = 60;
export const sky = () => { try { return world.getDimension(SKY); } catch { return undefined; } };
const roll = (a, b, n) => { let h = (Math.imul(a + 991, 374761393) + Math.imul(b - 313, 668265263) + Math.imul(n + 77, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
const LAND = {
  gloam: { top: ["grass_block", "moss_block", "grass_block"], mid: "dirt", low: ["stone", "mossy_cobblestone"], tree: ["dark_oak_log", "azalea_leaves_flowered", "azalea_leaves"] }, frost: { top: ["snow", "snow", "packed_ice"], mid: "packed_ice", low: ["stone", "blue_ice"], tree: ["blue_ice", "packed_ice"] },
  sun: { top: ["sand", "red_sand", "sand"], mid: "sandstone", low: ["sandstone", "orange_terracotta"], tree: ["cut_sandstone", "gold_block"] }, deep: { top: ["calcite", "tuff", "calcite"], mid: "deepslate", low: ["deepslate", "amethyst_block"], tree: ["amethyst_block", "purple_stained_glass"] },
  ember: { top: ["blackstone", "netherrack", "basalt"], mid: "blackstone", low: ["blackstone", "magma"], tree: ["basalt", "magma"] }, star: { top: ["end_stone", "purpur_block", "end_stone"], mid: "end_stone", low: ["end_stone", "crying_obsidian"], tree: ["purpur_pillar", "sea_lantern"] },
};
const PLACES = ["wizard", "mushrooms", "nest", "titan", "graveyard", "windmill"];
export function island(i, j) {
  if (i === 0 && j === 0) return { i, j, x: 0, z: 0, y: 100, r: 33, realm: "gloam", kind: "castle", key: "rw:k0,0" };
  const kind = roll(i, j, 1) < 0.38 ? PLACES[Math.floor(roll(i, j, 2) * PLACES.length)] : undefined, realm = kind ? KINDS[kind].realm : pickAt(["gloam", "frost", "sun", "deep", "ember", "star"], roll(i, j, 3));
  const r = kind ? KINDS[kind].r + 5 : 11 + Math.floor(roll(i, j, 4) * 9), far = Math.abs(i) + Math.abs(j) === 1 ? 14 : 0; // the heart is wide, so its neighbours stand a little further out
  return { i, j, x: i * STEP + Math.sign(i) * far + Math.round((roll(i, j, 5) - 0.5) * 12), z: j * STEP + Math.sign(j) * far + Math.round((roll(i, j, 6) - 0.5) * 12), y: 88 + Math.floor(roll(i, j, 7) * 28), r, realm, kind, key: `rw:k${i},${j}` };
}
const pickAt = (a, f) => a[Math.floor(f * a.length) % a.length];
const linked = (a, b) => { const k = a.i < b.i || a.j < b.j ? a : b, d = a.i !== b.i ? 8 : 9; return (Math.abs(k.i) + Math.abs(k.j) < 2) || roll(k.i, k.j, d) < 0.8; };
function* grow(dim, s) {
  const L = LAND[s.realm], c = kit(dim, s, s.x, s.y, s.z), R = s.r;
  for (let x = -R; x <= R; x++) {
    for (let z = -R; z <= R; z++) {
      const a = Math.atan2(z, x), rim = R * (0.86 + 0.07 * Math.sin(a * 3 + s.i) + 0.07 * Math.sin(a * 5 + s.j * 2)), d = Math.hypot(x, z); if (d > rim) continue;
      const q = 1 - d / rim, deep = Math.max(1, Math.round((q ** 0.7) * R * 0.75 + c.h(x, z, 5) * 3 - 0.5)), hill = s.kind ? 0 : Math.round(q * 2.6 + Math.sin(x * 0.3) * Math.cos(z * 0.35) * 1.3 * q);
      for (let k = hill; k >= -deep; k--) c.put(x, k, z, k === hill ? L.top[Math.floor(c.h(x, z, 6) * L.top.length)] : k > hill - 3 ? L.mid : L.low[c.h(x + k, z, 7) < 0.86 ? 0 : 1]);
      if (deep > R * 0.6 && c.h(x, z, 8) < 0.12) for (let k = 1; k < 5; k++) c.put(x, -deep - k, z, k === 4 ? "amethyst_block" : L.low[0]); // hanging points
    }
    yield;
  }
  if (s.kind) { yield* KINDS[s.kind].make({ ...c, *floor(r, round, pal) { for (let x = -r; x <= r; x++) { for (let z = -r; z <= r; z++) { const d = round ? Math.hypot(x, z) : Math.max(Math.abs(x), Math.abs(z)); if (d <= r - 1 && c.h(x, z, 9) < 0.8) c.put(x, 0, z, pal[Math.floor(c.h(x, z, 3) * pal.length)]); } yield; } } }); }
  else {
    const n = 2 + Math.floor(roll(s.i, s.j, 11) * 4), top = (x, z) => { const b = quiet(() => dim.getBlockBelow({ x: s.x + x, y: s.y + 14, z: s.z + z }, { maxDistance: 24, includePassableBlocks: false })); return b ? b.location.y - s.y + 1 : undefined; };
    for (let t = 0; t < n; t++) {
      const a = roll(s.i, s.j, 20 + t) * 6.283, q = R * (0.2 + roll(s.i, s.j, 30 + t) * 0.45), x = Math.round(Math.cos(a) * q), z = Math.round(Math.sin(a) * q), y = top(x, z), H = 5 + Math.floor(roll(s.i, s.j, 40 + t) * 5); if (y === undefined) continue;
      for (let k = 0; k < H; k++) c.put(x + (s.realm === "gloam" ? 0 : Math.round(k * 0.2)), y + k, z, L.tree[0]);
      if (s.realm === "gloam") for (let p = -3; p <= 3; p++) for (let w = -3; w <= 3; w++) for (let k = -1; k <= 2; k++) { if (Math.hypot(p, w, k * 1.4) <= 3.2 && (p || w || k > 0)) c.put(x + p, y + H + k - 1, z + w, c.h(p + t * 9, w, k + 50) < 0.07 ? "shroomlight" : L.tree[c.h(p, w, k) < 0.5 ? 1 : 2]); }
      else { c.put(x + Math.round(H * 0.2), y + H, z, L.tree[1]); for (const [p, w] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let k = 0; k < H * 0.45; k++) c.put(x + p, y + k, z + w, L.tree[0]); }
      yield;
    }
    if (roll(s.i, s.j, 12) < 0.55) { const y = top(0, 0); if (y !== undefined) { if (roll(s.i, s.j, 13) < 0.25) c.mimic(0, y, 0); else c.chest(0, y, 0, s.realm, roll(s.i, s.j, 14) < 0.3); } }
    if (s.realm === "frost" || s.realm === "gloam") { const x = Math.round(R * 0.55), y = top(x, 0); if (y !== undefined) c.put(x, y - 1, 0, "water"); }
    const pool = MOBS_OF[s.realm] ?? ["starjelly"]; for (let k = 0; k < 2 + (R > 15 ? 1 : 0); k++) { const x = irnd(-5, 5), z = irnd(-5, 5), y = top(x, z); if (y !== undefined) c.mob(pick(pool), x, y, z, k === 0 && roll(s.i, s.j, 15) < 0.2); yield; }
  }
  // half of each bridge; the other island brings the other half
  for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const o = island(s.i + p, s.j + q); if (!linked(s, o)) continue;
    const dx = o.x - s.x, dz = o.z - s.z, len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len, a0 = s.r * 0.8, a1 = len - o.r * 0.8; if (a1 - a0 < 2) continue;
    const from = s.i + s.j * 1000 < o.i + o.j * 1000; let lastY;
    for (let t = a0; t <= (a0 + a1) / 2 + 1; t += 0.5) {
      const f = (t - a0) / (a1 - a0), y = Math.round((o.y - s.y) * f - Math.sin(f * Math.PI) * Math.min(4, len * 0.05)), cx = ux * t, cz = uz * t;
      for (let w = -1; w <= 1; w++) { const bx = Math.round(cx - uz * w), bz = Math.round(cz + ux * w); c.put(bx, y, bz, "spruce_planks"); for (let k = 1; k <= 3; k++) c.put(bx, y + k, bz, "air"); }
      for (const w of [-2, 2]) { const bx = Math.round(cx - uz * w), bz = Math.round(cz + ux * w); c.put(bx, y, bz, "spruce_planks"); c.put(bx, y + 1, bz, "spruce_fence"); if (Math.round(t) % 8 === 0) c.put(bx, y + 2, bz, "lantern"); }
      if (lastY !== undefined && Math.abs(y - lastY) > 1) for (let k = Math.min(y, lastY); k < Math.max(y, lastY); k++) c.put(Math.round(cx), k, Math.round(cz), "spruce_planks"); lastY = y;
    }
    yield;
  }
}
const busy = new Set();
export function raiseIsland(i, j, done) {
  const dim = sky(), s = island(i, j); if (!dim || busy.has(s.key) || world.getDynamicProperty(s.key)) return false;
  const go = hold(dim, s.x, s.z, 60, (end) => { system.runJob((function* () { try { yield* grow(dim, s); } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] sky " + e + e.stack); } world.setDynamicProperty(s.key, 1); busy.delete(s.key); end(); if (done) done(s); })()); }, () => [[-44, -44], [44, 44], [-44, 44], [44, -44], [0, 0]].every(([a, b]) => { dim.getBlock({ x: s.x + a, y: 60, z: s.z + b }).typeId; return true; }));
  if (go) { busy.add(s.key); later(500, () => busy.delete(s.key)); }
  return go;
}
const DOOR = { x: 0.5, y: 101.2, z: 27.5 }, safe = new Map();
/** the key: in, or back to where you left */
export async function travel(p) {
  const dim = sky();
  if (!dim) { p.onScreenDisplay.setActionBar({ translate: "rw.sky.old" }); return; }
  if (p.dimension.id === SKY) {
    let b; try { b = JSON.parse(p.getDynamicProperty("rw:back")); } catch { /* none */ }
    const h = world.getDefaultSpawnLocation(), to = b ?? { x: h.x, y: 200, z: h.z, d: "overworld" }; if (!b) p.addEffect("slow_falling", 600);
    leaveFx(p); p.teleport(to, { dimension: world.getDimension(to.d) }); return;
  }
  if (p.rwGo) return; p.rwGo = true;
  try {
    const l = p.location; p.setDynamicProperty("rw:back", JSON.stringify({ x: l.x, y: l.y, z: l.z, d: p.dimension.id }));
    p.onScreenDisplay.setActionBar({ translate: "rw.sky.opening" }); sfx(p.dimension, "portal.trigger", l, 0.6, 1);
    for (let i = 0; i < 20; i++) later(i * 3, () => fx(p.dimension, "vortex", p.location, "star", 2.4));
    if (!world.getDynamicProperty("rw:k0,0")) { raiseIsland(0, 0); for (let i = 0; i < 120 && !world.getDynamicProperty("rw:k0,0"); i++) { await system.waitTicks(10); if (i % 20 === 19) raiseIsland(0, 0); } }
    else await system.waitTicks(30);
    if (!ok(p)) return; if (!world.getDynamicProperty("rw:k0,0")) { p.onScreenDisplay.setActionBar({ translate: "rw.sky.fail" }); return; }
    leaveFx(p); p.addEffect("slow_falling", 100, { showParticles: false }); p.teleport(DOOR, { dimension: dim, facingLocation: { x: 0.5, y: 103, z: 0 } }); safe.set(p.id, { ...DOOR });
    later(20, () => { p.onScreenDisplay.setTitle({ translate: "rw.sky.name" }, { subtitle: { translate: "rw.sky.sub" }, fadeInDuration: 14, stayDuration: 60, fadeOutDuration: 20 }); p.playSound("beacon.activate", { pitch: 0.6 }); });
  } finally { p.rwGo = false; }
}
const leaveFx = (p) => { fx(p.dimension, "burst", V.up(p.location, 1), "star", 3); sfx(p.dimension, "mob.endermen.portal", p.location, 1, 0.8); };
system.runInterval(() => {
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== SKY) continue;
    const a = p.location;
    if (p.isOnGround && a.y > 60) safe.set(p.id, { ...a });
    if (a.y < 38 && canHit(p)) { const b = safe.get(p.id) ?? DOOR; quiet(() => { p.addEffect("slow_falling", 60, { showParticles: false }); p.teleport(V.up(b, 1.5), { dimension: p.dimension }); p.applyDamage(4); p.onScreenDisplay.setActionBar({ translate: "rw.sky.wind" }); sfx(p.dimension, "mob.phantom.swoop", b, 1.4, 0.6); }); continue; }
    if (system.currentTick % 20 >= 10) continue;
    // the nearest island that is not there yet
    const ci = Math.round(a.x / STEP), cj = Math.round(a.z / STEP); let best, bd = 150;
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const s = island(ci + i, cj + j), d = Math.hypot(s.x - a.x, s.z - a.z) - s.r; if (d < bd && !busy.has(s.key) && !world.getDynamicProperty(s.key)) { bd = d; best = s; } }
    if (best) raiseIsland(best.i, best.j);
  }
}, 10);
world.afterEvents.itemUse.subscribe((ev) => { if (ev.itemStack?.typeId === "rw:rift_key") travel(ev.source).catch(() => {}); });
