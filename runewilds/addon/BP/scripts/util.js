import { world, system, MolangVariableMap, GameMode, Difficulty, EntityDamageCause } from "@minecraft/server";

export const V = {
  add: (a, b) => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z }),
  sub: (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }),
  mul: (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k }),
  len: (a) => Math.hypot(a.x, a.y, a.z),
  flat: (a, b) => Math.hypot(a.x - b.x, a.z - b.z),
  dist: (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z),
  norm: (a) => { const l = Math.hypot(a.x, a.y, a.z) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; },
  up: (a, h) => ({ x: a.x, y: a.y + h, z: a.z }),
  yaw: (d) => { const r = (d * Math.PI) / 180; return { x: -Math.sin(r), y: 0, z: Math.cos(r) }; },
  toYaw: (v) => (Math.atan2(-v.x, v.z) * 180) / Math.PI,
  turn: (v, deg) => { const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r); return { x: v.x * c - v.z * s, y: v.y, z: v.x * s + v.z * c }; },
};
export const rnd = (a, b) => a + Math.random() * (b - a);
export const irnd = (a, b) => Math.floor(rnd(a, b + 1));
export const pick = (a) => a[Math.floor(Math.random() * a.length)];
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const wrap = (d) => ((((d + 180) % 360) + 360) % 360) - 180;
export const ok = (e) => { try { return !!e && e.isValid; } catch { return false; } };
export const quiet = (f) => { try { return f(); } catch { return undefined; } };
/** run later; a mob that vanished or a chunk that unloaded in between is no error */
export const later = (t, f) => system.runTimeout(() => { try { f(); } catch (e) { if (globalThis.RW_DEBUG && !/Invalid|unloaded|Location|valid/i.test(String(e))) console.error("[rw] later " + e + " " + e.stack); } }, Math.max(1, Math.round(t)));

export const COL = {
  gloam: [0.55, 0.95, 0.35], frost: [0.55, 0.9, 1], sun: [1, 0.82, 0.35], deep: [0.72, 0.4, 1], ember: [1, 0.45, 0.12], star: [0.95, 0.6, 1], none: [0.75, 0.35, 1],
  poison: [0.45, 0.85, 0.2], white: [1, 1, 1], red: [1, 0.2, 0.2], gold: [1, 0.85, 0.3], sonic: [0.25, 0.95, 0.9],
  fire: [1, 0.42, 0.1], water: [0.25, 0.62, 1], wind: [0.72, 1, 0.86], earth: [0.86, 0.66, 0.36], dark: [0.55, 0.2, 0.9],
};
export function fx(dim, name, at, col = "white", size = 1, extra) {
  try {
    const c = COL[col] ?? COL.white, m = new MolangVariableMap();
    m.setColorRGB("variable.c", { red: c[0], green: c[1], blue: c[2] });
    m.setFloat("variable.k", size);
    if (extra) for (const k in extra) m.setFloat("variable." + k, extra[k]);
    dim.spawnParticle("rw:" + name, at, m);
  } catch { /* out of view or unloaded */ }
}
export const sfx = (dim, id, at, volume = 1, pitch = 1) => { try { dim.playSound(id, at, { volume, pitch }); } catch { /* unloaded */ } };
export function shake(dim, at, r, power = 0.3, secs = 0.25) {
  for (const p of near(dim, at, r)) quiet(() => p.runCommand(`camerashake add @s ${clamp(power * (1 - V.dist(p.location, at) / (r * 1.4)), 0.03, 1).toFixed(2)} ${secs} positional`));
}
export const canHit = (p) => { const g = quiet(() => p.getGameMode()); return g !== GameMode.Creative && g !== GameMode.Spectator; };
export const near = (dim, at, r) => { try { return dim.getPlayers({ location: at, maxDistance: r }); } catch { return []; } };
export const DODGE = new Map(), onDodge = { fn: undefined }, scale = { fn: undefined };
const LAST = new Map();
const HARD = { [Difficulty.Peaceful]: 0, [Difficulty.Easy]: 0.6, [Difficulty.Normal]: 0.85, [Difficulty.Hard]: 1.25 };
/** hurt a player: scaled by difficulty, dodgeable */
export function hurt(src, p, dmg, o = {}) {
  if (ok(p) && p.typeId !== "minecraft:player") return hurtOther(src, p, dmg, o);
  if (!ok(p) || !canHit(p)) return false;
  const now = system.currentTick;
  if ((DODGE.get(p.id) ?? 0) > now) {
    if ((LAST.get(p.id) ?? 0) < now - 8) { LAST.set(p.id, now); sfx(p.dimension, "random.orb", p.location, 0.7, 1.9); fx(p.dimension, "burst", V.up(p.location, 1), "white", 0.8); quiet(() => p.onScreenDisplay.setActionBar({ translate: "rw.dodged" })); onDodge.fn?.(src, p); }
    return false;
  }
  const k = (HARD[world.getDifficulty()] ?? 1) * (scale.fn?.(src, p) ?? 1);
  if (!k) return false;
  const opt = { cause: o.cause ?? EntityDamageCause.entityAttack };
  if (ok(src)) opt.damagingEntity = src;
  const done = quiet(() => p.applyDamage(dmg * k, opt));
  if (o.kb || o.up) {
    const d = o.dir ?? (ok(src) ? V.sub(p.location, src.location) : { x: 0, z: 0 }), l = Math.hypot(d.x, d.z) || 1;
    quiet(() => p.applyKnockback({ x: (d.x / l) * (o.kb ?? 0), z: (d.z / l) * (o.kb ?? 0) }, o.up ?? 0.25));
  }
  if (o.eff) for (const [id, secs, amp] of o.eff) quiet(() => p.addEffect(id, secs * 20, { amplifier: amp ?? 0 }));
  if (o.fire) quiet(() => p.setOnFire(o.fire));
  fx(p.dimension, "burst", V.up(p.location, 1.1), o.col ?? "red", 0.6);
  return done;
}
/** a pet's blow on a monster, or a monster's on a pet */
function hurtOther(src, e, dmg, o) {
  const opt = { cause: o.cause ?? EntityDamageCause.entityAttack }; if (ok(src)) opt.damagingEntity = src;
  const done = quiet(() => e.applyDamage(Math.max(1, dmg), opt)); if (!ok(e)) return done;
  if (o.kb || o.up) { const d = o.dir ?? (ok(src) ? V.sub(e.location, src.location) : { x: 0, z: 0 }), l = Math.hypot(d.x, d.z) || 1; quiet(() => e.applyKnockback({ x: (d.x / l) * (o.kb ?? 0) * 0.6, z: (d.z / l) * (o.kb ?? 0) * 0.6 }, Math.min(0.4, o.up ?? 0.2))); }
  if (o.eff) for (const [id, secs, amp] of o.eff) quiet(() => e.addEffect(id, secs * 20, { amplifier: amp ?? 0 }));
  if (o.fire) quiet(() => e.setOnFire(o.fire));
  fx(e.dimension, "burst", V.up(e.location, 0.8), o.col ?? "red", 0.6);
  return done;
}
/** y of the ground at x,z looking down from y+5, or undefined */
export function ground(dim, at, upTo = 5, down = 14) {
  try {
    const b = dim.getBlockBelow({ x: at.x, y: at.y + upTo, z: at.z }, { maxDistance: upTo + down, includePassableBlocks: false });
    return b ? b.location.y + 1 : undefined;
  } catch { return undefined; }
}
export const sees = (dim, a, b) => { try { const d = V.sub(b, a), l = V.len(d); return !dim.getBlockFromRay(a, V.norm(d), { maxDistance: Math.max(0.5, l - 0.6), includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return false; } };
