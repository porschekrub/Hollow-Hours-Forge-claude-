// The Skylands: a dimension of its own, empty until you arrive. Islands rise around whoever walks there, joined by rope bridges,
// with a castle at the heart of it. Fall off and the wind throws you back.
import { world, system, BlockVolume } from "@minecraft/server";
import { KINDS, LAND, land, dress, PLANTS } from "./sites.js";
import { flora, lamp } from "./art.js";
import { MOBS_OF } from "./realms.js";
import { kit, hold } from "./world.js";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx, near, canHit } from "./util.js";
import { REALMS } from "./loot.js";

export const SKY = "rw:skylands", STEP = 60;
export const sky = () => { try { return world.getDimension(SKY); } catch { return undefined; } };
const roll = (a, b, n) => { let h = (Math.imul(a + 991, 374761393) + Math.imul(b - 313, 668265263) + Math.imul(n + 77, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
const OLD = ["wizard", "mushrooms", "nest", "titan", "graveyard", "windmill"], NEW = [...OLD, "stormgate", "boneyard", "arena"], REACH = { wizard: 10, mushrooms: 16, nest: 13, titan: 16, graveyard: 15, windmill: 14, stormgate: 17, boneyard: 18, arena: 21 }; // REACH: where a bridge meets the island
let PLACES = OLD; // a sky that was begun before 1.2 keeps its plan, so half-built bridges still meet
world.afterEvents.worldLoad.subscribe(() => { if (!world.getDynamicProperty("rw:skyplan")) world.setDynamicProperty("rw:skyplan", world.getDynamicProperty("rw:k0,0") ? 1 : 2); if (world.getDynamicProperty("rw:skyplan") === 2) PLACES = NEW; });
export function island(i, j) {
  if (i === 0 && j === 0) return { i, j, x: 0, z: 0, y: 100, r: 40, realm: "gloam", kind: "castle", key: "rw:k0,0" };
  const kind = roll(i, j, 1) < 0.38 ? PLACES[Math.floor(roll(i, j, 2) * PLACES.length)] : undefined, realm = kind ? KINDS[kind].realm : pickAt(["gloam", "frost", "sun", "deep", "ember", "star"], roll(i, j, 3));
  const r = kind ? REACH[kind] + 5 : 11 + Math.floor(roll(i, j, 4) * 9), far = Math.abs(i) + Math.abs(j) === 1 ? 20 : 0; // the heart is wide, so its neighbours stand a little further out
  return { i, j, x: i * STEP + Math.sign(i) * far + Math.round((roll(i, j, 5) - 0.5) * 12), z: j * STEP + Math.sign(j) * far + Math.round((roll(i, j, 6) - 0.5) * 12), y: 88 + Math.floor(roll(i, j, 7) * 28), r, realm, kind, key: `rw:k${i},${j}` };
}
const pickAt = (a, f) => a[Math.floor(f * a.length) % a.length];
const linked = (a, b) => { const k = a.i < b.i || a.j < b.j ? a : b, d = a.i !== b.i ? 8 : 9; return (Math.abs(k.i) + Math.abs(k.j) < 2) || roll(k.i, k.j, d) < 0.8; };
function* grow(dim, s) {
  const L = LAND[s.realm], c = kit(dim, { nat: "minecraft:" + L.main }, s.x, s.y, s.z); let R = s.r; c.nat = L.main; if (s.kind && s.kind !== "castle") R = KINDS[s.kind].r + 7;
  yield* land(c, 0, 0, 0, R, L, s.i * 3 + s.j, s.kind ? 0 : 3);
  if (s.kind) { yield* KINDS[s.kind].make({ ...c, *floor(r, round, pal) { const id = typeof pal === "function" ? pal : (x, z) => pal[Math.floor(c.h(x, z, 3) * pal.length)]; for (let x = -r; x <= r; x++) { for (let z = -r; z <= r; z++) { const d = round ? Math.hypot(x, z) : Math.max(Math.abs(x), Math.abs(z)); if (d <= r - 1 && c.at(x, 0, z) !== "air") c.put(x, 0, z, id(x, z)); } yield; } } }); }
  else {
    const top = (x, z) => { const b = quiet(() => dim.getBlockBelow({ x: s.x + x, y: s.y + 14, z: s.z + z }, { maxDistance: 24, includePassableBlocks: false })); return b ? b.location.y - s.y + 1 : undefined; };
    const middle = roll(s.i, s.j, 12); yield* dress(c, s.realm, R, 3 + Math.floor(roll(s.i, s.j, 11) * 3) + (R > 15 ? 1 : 0));
    if (middle < 0.6) { const y = top(0, 0); if (y !== undefined) { if (middle < 0.14) c.mimic(0, y, 0); else c.chest(0, y, 0, s.realm, roll(s.i, s.j, 14) < 0.3); lamp(c, 2, y, 1, "spruce", s.realm === "deep" || s.realm === "frost" ? "soul_lantern" : "lantern", 2); } }
    yield* flora(c, R, R * 6, PLANTS[s.realm], { min: 2, top: 6 });
    if (roll(s.i, s.j, 16) < 0.6) { const a = roll(s.i, s.j, 17) * 6.28; yield* land(c, Math.round(Math.cos(a) * (R + 7)), 6 + Math.floor(roll(s.i, s.j, 18) * 6), Math.round(Math.sin(a) * (R + 7)), 4, L, s.i); } // a crumb of land beside it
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
const DOOR = { x: 0.5, y: 101.2, z: 30.5 }, safe = new Map();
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
