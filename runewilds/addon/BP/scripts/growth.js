// Levels: every kill counts. A level gives a point, and the player decides where it goes: speed, damage or health.
import { world, system, EntityDamageCause } from "@minecraft/server";
import { V, ok, quiet, later, fx, sfx, clamp } from "./util.js";
import { scale } from "./util.js";
import { hooks, mobs } from "./engine.js";

export const TOP = 40;
/** stat: [most stacks, points per stack] */
export const STATS = { speed: [3, 3], damage: [20, 1], health: [12, 1] };
const need = (l) => Math.round(30 + 6 * l ** 1.35);
const cache = new Map();
export function growth(p) {
  let g = cache.get(p.id);
  if (!g) { g = { l: 1, x: 0, pt: 0, speed: 0, damage: 0, health: 0 }; try { Object.assign(g, JSON.parse(p.getDynamicProperty("rw:lv") ?? "{}")); } catch { /* a fresh start */ } cache.set(p.id, g); }
  return g;
}
const save = (p, g) => quiet(() => p.setDynamicProperty("rw:lv", JSON.stringify(g)));
const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
export const needed = (g) => need(g.l);
/** hearts from Wild Hearts and hearts from points are one blessing */
export function body(p) {
  const g = growth(p), n = Math.ceil((p.getDynamicProperty("rw:hearts") ?? 0) / 2) + g.health;
  if (n > 0) quiet(() => { const e = p.getEffect("health_boost"); if (e?.amplifier !== n - 1 || e.duration < 1200) { if (e && e.amplifier > n - 1) p.removeEffect("health_boost"); p.addEffect("health_boost", 20000000, { amplifier: n - 1, showParticles: false }); } });
  else quiet(() => { const e = p.getEffect("health_boost"); if (e && e.duration > 1000000) p.removeEffect("health_boost"); });
  quiet(() => { const e = p.getEffect("speed"); if (g.speed > 0) { if (!e || (e.amplifier < g.speed - 1) || (e.duration > 1000000 && e.amplifier !== g.speed - 1)) { if (e) p.removeEffect("speed"); p.addEffect("speed", 20000000, { amplifier: g.speed - 1, showParticles: false }); } } else if (e && e.duration > 1000000) p.removeEffect("speed"); });
}
export function gain(p, n) {
  if (!ok(p) || !(n > 0)) return;
  const g = growth(p); if (g.l >= TOP) return;
  g.x += n; let up = 0;
  while (g.l < TOP && g.x >= need(g.l)) { g.x -= need(g.l); g.l++; g.pt++; up++; }
  if (g.l >= TOP) g.x = 0;
  save(p, g);
  if (!up) { quiet(() => p.onScreenDisplay.setActionBar({ rawtext: [{ translate: "rw.lv.gain", with: [String(Math.round(n)), String(g.l), String(Math.round(g.x)), String(need(g.l))] }] })); return; }
  quiet(() => p.onScreenDisplay.setTitle(tr("rw.lv.up", [String(g.l)]), { subtitle: tr(hooks.unlocked?.(p, g.l) ?? "rw.lv.point"), fadeInDuration: 4, stayDuration: 50, fadeOutDuration: 14 }));
  sfx(p.dimension, "random.levelup", p.location, 1, 0.9); sfx(p.dimension, "random.totem", p.location, 0.35, 1.6);
  for (let i = 0; i < 3; i++) later(1 + i * 5, () => { if (ok(p)) { fx(p.dimension, "ring", V.up(p.location, 0.2 + i * 0.7), "gold", 2.4 - i * 0.5); fx(p.dimension, "vortex", V.up(p.location, 0.1), "gold", 1.4); } });
  quiet(() => { const h = p.getComponent("minecraft:health"); h.setCurrentValue(h.effectiveMax); });
}
/** put a point into something. Returns false when it is full or there are not enough points */
export function raise(p, k) {
  const g = growth(p), [most, cost] = STATS[k]; if (g[k] >= most || g.pt < cost) return false;
  g.pt -= cost; g[k]++; save(p, g); body(p); fx(p.dimension, "burst", V.up(p.location, 1), { speed: "sonic", damage: "red", health: "gloam" }[k], 2); sfx(p.dimension, "random.orb", p.location, 1, 1.3);
  if (k === "health") quiet(() => later(2, () => { const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 4)); }));
  return true;
}
/** a point from somewhere else than a level */
export const grant = (p) => { growth(p).pt++; save(p, growth(p)); };
/** all points back, for five experience levels */
export function unlearn(p) {
  const g = growth(p); if (p.getGameMode() !== "Creative") { if (p.level < 5) return false; p.addLevels(-5); }
  for (const k in STATS) { g.pt += g[k] * STATS[k][1]; g[k] = 0; } save(p, g); body(p); return true;
}
export const might = (p) => 1 + growth(p).damage * 0.05;

// ---- what kills are worth
hooks.death.push((m, killer) => {
  if (m.pet) return; const xp = m.d.xp * (m.elite ? 3 : 1);
  if (m.d.boss) { const at = quiet(() => m.e.location); if (at) for (const p of m.dim.getPlayers({ location: at, maxDistance: 64 })) gain(p, xp * 1.5); return; }
  const by = ok(killer) && killer.typeId === "minecraft:player" ? killer : mobs.get(killer?.id)?.owner; if (by) gain(by, xp);
});
const WORTH = { "minecraft:wither": 250, "minecraft:ender_dragon": 400, "minecraft:warden": 200, "minecraft:elder_guardian": 90, "minecraft:ravager": 30, "minecraft:evocation_illager": 25, "minecraft:piglin_brute": 20, "minecraft:enderman": 10, "minecraft:blaze": 10, "minecraft:silverfish": 2, "minecraft:endermite": 2 };
world.afterEvents.entityDie.subscribe((ev) => {
  const e = ev.deadEntity, k = ev.damageSource.damagingEntity, id = quiet(() => e.typeId); if (!id || id.startsWith("rw:") || !ok(k)) return;
  const by = k.typeId === "minecraft:player" ? k : mobs.get(k.id)?.owner; if (!by || by === e) return;
  if (WORTH[id]) gain(by, WORTH[id]); else if (quiet(() => e.matches({ families: ["monster"] }))) gain(by, 6);
});

// ---- damage points: every blow of yours, whatever you hold, lands that much harder
world.afterEvents.entityHurt.subscribe((ev) => {
  const p = ev.damageSource.damagingEntity, e = ev.hurtEntity; if (!ok(p) || p.typeId !== "minecraft:player" || !ok(e) || e.typeId === "minecraft:player" || ev.damage <= 0) return;
  const k = might(p) - 1; if (k <= 0) return;
  const m = mobs.get(e.id); if (m && (m.shield || m.channel || m.pet || m.dead !== undefined || m.fallen)) return;
  quiet(() => { const h = e.getComponent("minecraft:health"), more = ev.damage * k; if (h.currentValue <= 0) return; if (h.currentValue > more + 0.5) h.setCurrentValue(h.currentValue - more); else { h.setCurrentValue(0.5); later(11, () => ok(e) && e.applyDamage(4, { cause: EntityDamageCause.entityAttack, damagingEntity: ok(p) ? p : undefined })); } });
});
/** bosses grow with whoever fights them */
scale.fn = (src, p) => { const m = mobs.get(quiet(() => src?.id)); return m?.d.boss && !m.pet ? 1 + (growth(p).l - 1) * 0.015 : 1; };

world.afterEvents.playerSpawn.subscribe((ev) => later(50, () => ok(ev.player) && body(ev.player)));
world.afterEvents.playerLeave.subscribe((ev) => cache.delete(ev.playerId));
world.afterEvents.itemCompleteUse.subscribe((ev) => { if (ev.itemStack?.typeId === "minecraft:milk_bucket") later(2, () => ok(ev.source) && body(ev.source)); });
system.runInterval(() => { for (const p of world.getAllPlayers()) quiet(() => body(p)); }, 100);
