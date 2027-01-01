// The fight engine: one light loop that runs every Runewilds creature. A creature has clips (data.js) and moves (moves.js);
// the engine picks a move, holds the body still, lands the hits on the exact frame the animation strikes, and flies the flyers.
import { world, system, EquipmentSlot } from "@minecraft/server";
import { DATA } from "./data.js";
import { V, rnd, irnd, pick, clamp, wrap, ok, quiet, later, fx, sfx, shake, near, canHit, hurt, ground, sees } from "./util.js";

export const mobs = new Map();
export const bolts = new Map();
export const hooks = { death: [], boss: [], lie: [], born: [], rift: [], dodge: [] };
let MOVES = {};
/** the pets that are out right now: entity id -> their body in this loop */
export const pets = new Map();
const alive = (e) => ok(e) && (e.getComponent("minecraft:health")?.currentValue ?? 0) > 0;
/** whom a creature may hurt. A wild one: players and their pets. A pet: monsters, never a player, a pet or an animal */
export function isFoe(m, e) {
  if (!ok(e)) return false;
  if (!m?.pet) return e.typeId === "minecraft:player" || (pets.has(e.id) && !pets.get(e.id).young);
  const k = mobs.get(e.id);
  return e.typeId !== "minecraft:player" && !pets.has(e.id) && k?.dead === undefined && !k?.fallen && !k?.asleep && quiet(() => e.matches({ families: ["monster"], excludeFamilies: ["rw_pet"] })) === true;
}
export function foes(m, at, r) {
  if (m?.pet) { try { return m.dim.getEntities({ location: at, maxDistance: r, families: ["monster"], excludeFamilies: ["rw_pet"] }).filter((e) => isFoe(m, e)); } catch { return []; } }
  const out = near(m.dim, at, r);
  for (const k of pets.values()) if (!k.young && alive(k.e) && k.dim.id === m.dim.id && V.dist(pos(k), at) <= r) out.push(k.e);
  return out;
}
export const setMoves = (m) => { MOVES = m; };

const sid = (e) => (e.typeId.startsWith("rw:") ? e.typeId.slice(3) : "");
export function adopt(e) {
  if (!ok(e)) return;
  const id = sid(e), d = DATA[id];
  if (!d || mobs.has(e.id)) return mobs.get(e.id);
  if (d.boss && quiet(() => e.getDynamicProperty("rw:fallen"))) { quiet(() => e.remove()); return; } // beaten before the world was closed: it has given what it had
  const m = { e, id, d, dim: e.dimension, act: "", t: 0, cd: {}, gcd: irnd(10, 25), n: irnd(0, 19), tgt: undefined, home: { ...e.location }, seed: rnd(0, 100), hitby: new Map(), age: 0, shield: false };
  if (d.bars) { m.most = globalThis.RW_ONEBAR ? 1 : d.bars; m.bars = Math.min(m.most, quiet(() => e.getDynamicProperty("rw:bars")) ?? m.most); m.phase = m.most - m.bars; m.base = d.dmg; if (m.phase) { m.d = { ...d, dmg: d.dmg * (1 + 0.13 * m.phase) }; quiet(() => e.triggerEvent("rw:bar" + m.bars)); } }
  mobs.set(e.id, m);
  if (quiet(() => e.getDynamicProperty("rw:elite"))) crown(m);
  quiet(() => { if (e.getProperty("rw:act") === 1) return finish(m); e.setProperty("rw:act", 0); });
  return m;
}
/** a rune-marked champion: stronger, glowing, and worth it */
export function crown(m) {
  if (m.elite || m.d.boss || m.id === "mimic") return;
  m.elite = true; m.d = { ...m.d, dmg: Math.round(m.d.dmg * 1.35), xp: m.d.xp * 3 };
  quiet(() => { m.e.setDynamicProperty("rw:elite", true); m.e.addEffect("resistance", 20000000, { amplifier: 1, showParticles: false }); m.e.addEffect("speed", 20000000, { amplifier: 0, showParticles: false }); });
}
export const pos = (m) => m.e.location;
export const eye = (m) => V.up(m.e.location, m.d.h * 0.7);
export const facing = (m) => V.yaw(m.e.getRotation().y);
export const say = (m, kind, v = 1, p = 1) => sfx(m.dim, `mob.${m.d.voice}.${kind}`, pos(m), v, p * m.d.pitch * rnd(0.92, 1.08));

function voice(m, kind) {
  // vanilla voices, pitched per creature
  const T = VOICES[m.d.voice] ?? {};
  const s = T[kind] ?? T.say ?? "mob.ravager.ambient";
  sfx(m.dim, s, pos(m), m.d.boss ? 2.2 : 1, m.d.pitch * rnd(0.93, 1.07));
}
export const VOICES = {
  ravager: { say: "mob.ravager.ambient", hurt: "mob.ravager.hurt", death: "mob.ravager.death", big: "mob.ravager.roar" }, fox: { say: "mob.fox.ambient", hurt: "mob.fox.hurt", death: "mob.fox.death", big: "mob.fox.aggro" },
  spider: { say: "mob.spider.say", hurt: "mob.spider.say", death: "mob.spider.death" }, panda: { say: "mob.panda.idle", hurt: "mob.panda.hurt", death: "mob.panda.death" }, phantom: { say: "mob.phantom.idle", hurt: "mob.phantom.hurt", death: "mob.phantom.death", big: "mob.phantom.swoop" },
  horse: { say: "mob.horse.idle", hurt: "mob.horse.hit", death: "mob.horse.death", big: "mob.horse.angry" }, wolf: { say: "mob.wolf.growl", hurt: "mob.wolf.hurt", death: "mob.wolf.death", big: "mob.wolf.growl" }, vex: { say: "mob.vex.ambient", hurt: "mob.vex.hurt", death: "mob.vex.death", big: "mob.vex.charge" },
  turtle: { say: "mob.turtle.ambient", hurt: "mob.turtle.hurt", death: "mob.turtle.death" }, hoglin: { say: "mob.hoglin.ambient", hurt: "mob.hoglin.hurt", death: "mob.hoglin.death", big: "mob.hoglin.angry" }, parrot: { say: "mob.parrot.idle", hurt: "mob.parrot.hurt", death: "mob.parrot.death" },
  goat: { say: "mob.goat.ambient", hurt: "mob.goat.hurt", death: "mob.goat.death", big: "mob.goat.prepare_ram" }, cat: { say: "mob.cat.hiss", hurt: "mob.cat.hit", death: "mob.cat.hit", big: "mob.cat.hiss" }, husk: { say: "mob.husk.ambient", hurt: "mob.husk.hurt", death: "mob.husk.death" },
  silverfish: { say: "mob.silverfish.say", hurt: "mob.silverfish.hit", death: "mob.silverfish.kill" }, evocation_illager: { say: "mob.evocation_illager.ambient", hurt: "mob.evocation_illager.hurt", death: "mob.evocation_illager.death", big: "mob.evocation_illager.cast_spell" }, camel: { say: "mob.camel.ambient", hurt: "mob.camel.hurt", death: "mob.camel.death" },
  elder_guardian: { say: "mob.elderguardian.idle", hurt: "mob.elderguardian.hit", death: "mob.elderguardian.death", big: "mob.elderguardian.curse" }, bat: { say: "mob.bat.idle", hurt: "mob.bat.hurt", death: "mob.bat.death" }, skeleton: { say: "mob.skeleton.say", hurt: "mob.skeleton.hurt", death: "mob.skeleton.death" },
  slime: { say: "mob.slime.small", hurt: "mob.slime.big", death: "mob.slime.big" }, irongolem: { say: "mob.irongolem.repair", hurt: "mob.irongolem.hit", death: "mob.irongolem.death", big: "mob.irongolem.throw" }, frog: { say: "mob.frog.ambient", hurt: "mob.frog.hurt", death: "mob.frog.death" },
  wither_skeleton: { say: "entity.wither_skeleton.ambient", hurt: "entity.wither_skeleton.hurt", death: "entity.wither_skeleton.death" }, enderdragon: { say: "mob.enderdragon.growl", hurt: "mob.enderdragon.hit", death: "mob.enderdragon.growl", big: "mob.enderdragon.growl" }, piglin: { say: "mob.piglin.ambient", hurt: "mob.piglin.hurt", death: "mob.piglin.death", big: "mob.piglin.angry" },
  blaze: { say: "mob.blaze.breathe", hurt: "mob.blaze.hit", death: "mob.blaze.death" }, allay: { say: "mob.allay.idle", hurt: "mob.allay.hurt", death: "mob.allay.death" }, zombie: { say: "mob.zombie.say", hurt: "mob.zombie.hurt", death: "mob.zombie.death" }, wither: { say: "mob.wither.ambient", hurt: "mob.wither.hurt", death: "mob.wither.death", big: "mob.wither.spawn" },
};
export { voice };

export function start(m, name, over) {
  const c = m.d.clips[name];
  if (!c || !ok(m.e) || m.rider) return false;
  const mv = over ?? (MOVES[m.id] ?? []).find((x) => x.c === name) ?? {};
  m.act = name; m.t = 0; m.clip = c; m.mv = mv; m.hit1 = c[2][0] ?? 8;
  m.cd[name] = system.currentTick + (mv.cd ?? 60);
  m.e.setProperty("rw:act", c[0]);
  if (!mv.mobile) m.e.triggerEvent("rw:hold");
  if (mv.shield) { m.shield = true; m.e.triggerEvent("rw:shield_on"); }
  if (m.d.boss || mv.loud) voice(m, "big"); else if (Math.random() < 0.6) voice(m, "say");
  if (mv.tell !== false) fx(m.dim, "glint", V.add(eye(m), V.mul(facing(m), m.d.w * 0.6)), m.d.realm, m.d.boss ? 2.4 : 1.1);
  if (mv.start) mv.start(m);
  return true;
}
export function stop(m) {
  if (!m.act) return;
  const mv = m.mv ?? {};
  if (mv.end) quiet(() => mv.end(m));
  m.act = ""; if (!m.d.boss) m.gcd = irnd(14, 30);
  else if (m.phase && (m.chain ?? 0) < m.phase && Math.random() < 0.2 + 0.1 * m.phase) { m.chain = (m.chain ?? 0) + 1; m.gcd = 1; } // one move flows into the next
  else { m.chain = 0; const k = Math.min(3, m.phase ?? 0); m.gcd = rage(m) ? irnd(7 - k * 2, 14 - k * 2) : irnd(10, 20); }
  if (!ok(m.e)) return;
  quiet(() => { m.e.setProperty("rw:act", 0); m.e.triggerEvent("rw:free"); if (m.shield) { m.shield = false; m.e.triggerEvent("rw:shield_off"); } });
}
export const hp = (m) => { const h = m.e.getComponent("minecraft:health"); return h ? h.currentValue / h.effectiveMax : 1; };
export const rage = (m) => m.d.boss && (m.phase > 0 || (m.most === 1 && hp(m) < 0.5));

// ---- aiming helpers the moves use
export const reach = (m, p) => V.flat(pos(m), p.location) - m.d.w / 2 - 0.3;
/** a large body reaches further and shakes more ground */
export const wide = (m) => (m.d.boss && m.d.big ? 1 + (m.d.big - 1) * 0.55 : 1);
/** players in a cone in front */
export function arc(m, range, deg, dmg, o = {}) {
  const f = facing(m), a = pos(m), out = []; range *= wide(m);
  for (const p of foes(m, a, range + m.d.w + 3)) {
    const d = V.sub(p.location, a), dy = d.y;
    if (reach(m, p) > range || dy > m.d.h + 1 || dy < -(o.low ?? 2.5) - (m.d.hover || 0)) continue;
    if (deg < 360 && Math.abs(wrap(V.toYaw(d) - V.toYaw(f))) > deg / 2 && Math.hypot(d.x, d.z) > m.d.w * 0.6) continue;
    if (hurt(m.e, p, dmg * m.d.dmg, { col: m.d.realm, ...o })) out.push(p);
  }
  if (!o.mute) sfx(m.dim, out.length ? "game.player.attack.strong" : "game.player.attack.nodamage", a, 0.9, m.d.boss ? 0.6 : 0.9);
  return out;
}
export function ring(m, at, r, dmg, o = {}) {
  r *= wide(m);
  const out = [];
  for (const p of foes(m, at, r + 0.4)) if (Math.abs(p.location.y - at.y) < (o.h ?? 2.6) && hurt(m.e, p, dmg * m.d.dmg, { col: m.d.realm, dir: V.sub(p.location, at), ...o })) out.push(p);
  return out;
}
export function quake(m, at, r, col = m.d.realm) {
  r *= wide(m);
  fx(m.dim, "ring", V.up(at, 0.12), col, r); fx(m.dim, "dust", V.up(at, 0.2), col, r);
  sfx(m.dim, "mob.irongolem.throw", at, 1.4, 0.5); sfx(m.dim, "random.explode", at, m.d.boss ? 1 : 0.45, m.d.boss ? 0.8 : 1.3);
  if (!m.pet) shake(m.dim, at, r * 3 + 6, m.d.boss ? 0.55 : 0.25, m.d.boss ? 0.4 : 0.2);
}
export const front = (m, k) => V.add(pos(m), V.mul(facing(m), k));
/** where the target will be in t ticks */
export function lead(p, t, k = 0.7) { const v = quiet(() => p.getVelocity()) ?? { x: 0, y: 0, z: 0 }; return { x: p.location.x + v.x * t * k, y: p.location.y, z: p.location.z + v.z * t * k }; }
export function dash(m, k, up = 0.3, to) {
  const d = to ?? (ok(m.tgt) ? V.sub(m.tgt.location, pos(m)) : facing(m)), l = Math.hypot(d.x, d.z) || 1;
  quiet(() => { m.e.clearVelocity(); m.e.applyImpulse({ x: (d.x / l) * k, y: up, z: (d.z / l) * k }); });
}
const GRAV = { ice: 0.03, thorn: 0.03, needle: 0.02, venom: 0.04, fire: 0.02, void: 0, star: 0, rock: 0.05, disc: 0, sonic: 0, lance: 0, orb: 0.04, water: 0.01, wind: 0, shadow: 0, stone: 0.04 };
/** o: from, to | dir, speed, spread, dmg, eff, fire, kb, blast, home */
export function shoot(m, kind, o = {}) {
  const from = o.from ?? V.add(eye(m), V.mul(facing(m), m.d.w * 0.5 + 0.4));
  let dir = o.dir;
  const sp = o.speed ?? 1;
  if (!dir) {
    const tg = o.to ?? (ok(m.tgt) ? V.up(lead(m.tgt, V.dist(from, m.tgt.location) / sp, 0.6), 1.1) : V.add(from, facing(m)));
    const d = V.sub(tg, from), t = V.len(d) / sp;
    d.y += (GRAV[kind] ?? 0) * t * t * 0.7;
    dir = V.norm(d);
  }
  if (o.spread) dir = V.norm({ x: dir.x + rnd(-1, 1) * o.spread, y: dir.y + rnd(-1, 1) * o.spread * 0.5, z: dir.z + rnd(-1, 1) * o.spread });
  let b;
  try { b = m.dim.spawnEntity("rw:bolt_" + kind, from); } catch { return; }
  const pc = b.getComponent("minecraft:projectile");
  if (pc) { quiet(() => { pc.owner = m.e; }); pc.shoot(V.mul(dir, sp)); }
  bolts.set(b.id, { b, kind, m, dim: m.dim, dmg: (o.dmg ?? 0.8) * (m.d ? m.d.dmg : 1), o, t: 0, col: o.col ?? m.d?.realm ?? "white", by: m.player, last: from, tgt: o.home ? o.home : undefined, sp });
  sfx(m.dim, SHOT[kind] ?? "mob.blaze.shoot", from, 0.7, rnd(0.9, 1.15));
  return b;
}
const SHOT = { ice: "random.glass", thorn: "random.bow", needle: "random.bow", venom: "mob.llama.spit", fire: "mob.ghast.fireball", void: "mob.shulker.shoot", star: "block.enchanting_table.use", rock: "mob.irongolem.throw", disc: "item.trident.throw", sonic: "mob.warden.sonic_boom", lance: "item.trident.throw", orb: "random.bow", water: "bubble.pop", wind: "mob.phantom.swoop", shadow: "mob.shulker.shoot", stone: "mob.irongolem.throw" };

export const PLAYER_HIT = { fn: undefined };
function land(k, at, victim) {
  const o = k.o;
  if (globalThis.RW_LAND) globalThis.RW_LAND.push(`${k.kind} t${k.t} ${at.x.toFixed(1)},${at.y.toFixed(1)},${at.z.toFixed(1)} ${victim ? quiet(() => victim.typeId) : "-"}`);
  fx(k.dim, "burst", at, k.col, o.blast ? 1.8 : 0.9);
  sfx(k.dim, o.blast ? "random.explode" : k.kind === "ice" ? "random.glass" : "random.pop", at, o.blast ? 0.6 : 0.5, o.blast ? 1.5 : 1);
  if (o.onLand) quiet(() => o.onLand(at, victim));
  if (o.only) return;
  if (k.by) { PLAYER_HIT.fn?.(k, at, victim); return; }
  const hits = new Set();
  if (victim && isFoe(k.m, victim)) hits.add(victim);
  if (o.blast) for (const p of foes({ dim: k.dim, pet: k.m.pet }, at, o.blast)) hits.add(p);
  for (const p of hits) hurt(k.m.e, p, p === victim ? k.dmg : k.dmg * 0.7, { kb: 0.5, col: k.col, ...o, dir: V.sub(p.location, k.last) });
}
world.afterEvents.projectileHitEntity.subscribe((ev) => {
  const id = quiet(() => ev.projectile.id), k = bolts.get(id);
  if (!k) return;
  const v = quiet(() => ev.getEntityHit().entity);
  if (v && ((k.by && v.id === k.by.id) || (!k.by && v.typeId.startsWith("rw:") && !isFoe(k.m, v)))) return;
  bolts.delete(id); land(k, ev.location, v);
});
world.afterEvents.projectileHitBlock.subscribe((ev) => { const id = quiet(() => ev.projectile.id), k = bolts.get(id); if (k) { bolts.delete(id); land(k, ev.location); } });

/** a warned ground strike: the circle glows, then it bursts up. o: tel, r, eff, up, dmg */
export function hazard(m, kind, at, o = {}) {
  const y = ground(m.dim, at, 4, 9);
  if (y === undefined) return;
  const p = { x: at.x, y, z: at.z }, tel = o.tel ?? 20, r = o.r ?? 1.3;
  let h;
  try { h = m.dim.spawnEntity("rw:hz_" + kind, p); h.setProperty("rw:tel", clamp(Math.round(tel), 0, 60)); h.setRotation({ x: 0, y: rnd(0, 360) }); } catch { return; }
  fx(m.dim, "warn", V.up(p, 0.08), o.col ?? m.d.realm, r, { t: tel / 20 });
  later(tel, () => {
    fx(m.dim, "burst", V.up(p, 0.6), o.col ?? m.d.realm, 1.2);
    sfx(m.dim, HZ[kind] ?? "random.explode", p, 0.6, rnd(0.8, 1.2));
    if (o.by) { o.by(p, r); return; }
    for (const q of foes(m, p, r + 0.5)) if (Math.abs(q.location.y - y) < 2.6) hurt(ok(m.e) ? m.e : undefined, q, (o.dmg ?? 0.8) * m.d.dmg, { up: o.up ?? 0.42, kb: 0.15, eff: o.eff, fire: o.fire, col: o.col ?? m.d.realm, dir: V.sub(q.location, p) });
  });
}
const HZ = { stone: "dig.stone", shadow: "mob.wither.hurt", water: "random.splash", root: "dig.wood", ice: "random.glass", crystal: "break.amethyst_cluster", sand: "dig.sand", flame: "mob.ghast.fireball", sun: "random.explode", star: "random.explode" };
/** a line of strikes running away from the body */
export function line(m, kind, dir, n, o = {}) {
  const a = o.from ?? pos(m), s = o.step ?? 1.4;
  for (let i = 1; i <= n; i++) later((o.delay ?? 0) + i * 1.6, () => hazard(m, kind, V.add(a, V.mul(dir, m.d.w / 2 + i * s)), { tel: 7, r: 1.1, ...o }));
}
export function circle(m, kind, at, r, n, o = {}) { const off = rnd(0, 360); for (let i = 0; i < n; i++) hazard(m, kind, V.add(at, V.mul(V.yaw(off + (i * 360) / n), r)), o); }
export function summon(m, id, n, r = 4) {
  if (m.pet) return;
  const lord = m.d.boss ? m.id : m.lord, have = [...mobs.values()].filter((x) => ok(x.e) && x.dead === undefined && (x.boss_of === m.e.id || (m.d.boss && x.lord === m.id))).length;
  n = Math.min(n, (m.d.boss ? 5 : 6) - have); if (n <= 0 || near(m.dim, pos(m), 40).length === 0) return; // servants that came with it count too
  for (let i = 0; i < n; i++) {
    const p = V.add(pos(m), V.mul(V.yaw(rnd(0, 360)), r)), y = ground(m.dim, p, 5, 8);
    if (y === undefined) continue;
    const e = quiet(() => m.dim.spawnEntity("rw:" + id, { x: p.x, y, z: p.z }));
    if (e) { const k = adopt(e); if (k) { k.boss_of = m.e.id; k.lord = lord; k.tgt = m.tgt; } fx(m.dim, "burst", V.up({ x: p.x, y, z: p.z }, 1), DATA[id].realm, 1.6); }
  }
}
/** blink behind or around the target in a puff */
export function blink(m, dist, behind) {
  const t = m.tgt;
  if (!ok(t)) return;
  const f = V.yaw(t.getRotation().y);
  for (const deg of behind ? [180, 150, 210, 90, 270] : [rnd(0, 360), rnd(0, 360), rnd(0, 360), rnd(0, 360)]) {
    const p = V.add(t.location, V.mul(V.turn(f, deg), dist)), y = ground(m.dim, p, 3, 5);
    if (y === undefined) continue;
    const q = { x: p.x, y: y + (m.d.hover || 0), z: p.z };
    fx(m.dim, "burst", eye(m), m.d.realm, 1.8); sfx(m.dim, "mob.endermen.portal", pos(m), 1, m.d.pitch + 0.2);
    if (quiet(() => m.e.tryTeleport(q, { checkForBlocks: true, facingLocation: t.location }))) { fx(m.dim, "burst", V.up(q, 1), m.d.realm, 1.8); return true; }
  }
}

// ---- the loop
function findTarget(m) {
  if (m.pet) return petTarget(m);
  const r = m.d.boss ? 48 : 24, a = pos(m);
  if (ok(m.tgt) && canHit(m.tgt) && m.tgt.dimension.id === m.dim.id && V.dist(m.tgt.location, a) < r * 1.4 && (m.tgt.getComponent("minecraft:health")?.currentValue ?? 0) > 0) return;
  m.tgt = undefined;
  let best = r;
  for (const p of near(m.dim, a, r)) {
    if (!canHit(p) || (p.getComponent("minecraft:health")?.currentValue ?? 0) <= 0) continue;
    const d = V.dist(p.location, a);
    if (d < best && (m.d.boss || d < 7 || sees(m.dim, eye(m), V.up(p.location, 1.4)))) { best = d; m.tgt = p; }
  }
}
/** a pet goes for what its owner is fighting, then for whatever comes too close to the owner */
function petTarget(m) {
  const o = m.owner; if (!ok(o) || m.young) return void (m.tgt = undefined);
  const good = (e) => alive(e) && isFoe(m, e) && e.dimension.id === m.dim.id && V.dist(e.location, o.location) < 22;
  if (good(m.want)) { m.tgt = m.want; return; } m.want = undefined;
  if (good(m.tgt)) return;
  const t = quiet(() => m.e.target); if (t && good(t)) { m.tgt = t; return; }
  let best = 13; m.tgt = undefined;
  for (const e of foes(m, o.location, 13)) { if (!good(e)) continue; const d = V.dist(e.location, pos(m)); if (d < best && sees(m.dim, eye(m), V.up(e.location, 1))) { best = d; m.tgt = e; } }
}
function choose(m) {
  const t = m.tgt;
  if (!ok(t)) return;
  const d = Math.max(0, reach(m, t)), now = system.currentTick, dy = Math.abs(t.location.y - pos(m).y), out = [];
  let sum = 0;
  for (const v of MOVES[m.id] ?? []) {
    if (v.manual || (m.cd[v.c] ?? 0) > now || d < v.r[0] || d > v.r[1] || (v.rage && !rage(m))) continue;
    if (v.r[1] < 5 && dy > m.d.h + 1.5) continue;
    if (v.if && !v.if(m)) continue;
    const w = v.w ?? 1; sum += w; out.push([w, v]);
  }
  if (!out.length && m.d.boss && (m.idle = (m.idle ?? 0) + 1) > 8) for (const v of MOVES[m.id] ?? []) if (!v.manual && (m.cd[v.c] ?? 0) <= now && !(v.rage && !rage(m)) && !(v.if && !v.if(m)) && d <= v.r[1] + 6) { out.push([1, v]); sum++; } // a boss never just stands there
  if (!out.length) return;
  m.idle = 0;
  let k = Math.random() * sum;
  const v = (out.find((x) => (k -= x[0]) <= 0) ?? out[0])[1];
  if (v.r[1] > 5 && !m.d.boss && !sees(m.dim, eye(m), V.up(t.location, 1.3))) return;
  start(m, v.c);
}
function face(m, rate) {
  if (!ok(m.tgt)) return;
  const want = V.toYaw(V.sub(m.tgt.location, pos(m))), cur = m.e.getRotation().y, d = wrap(want - cur);
  if (Math.abs(d) > 1.5) m.e.setRotation({ x: 0, y: cur + clamp(d, -rate, rate) });
}
/** flyers and floaters: a soft pull toward the spot they want, never a hard stop */
function fly(m) {
  const a = pos(m), d = m.d, s = system.currentTick / 20 + m.seed, t = m.tgt;
  let want, sp = d.speed * (d.body === "fly" ? 1.5 : 1);
  if (m.act && m.mv?.hold && m.t <= m.hit1) { const v = m.e.getVelocity(); m.e.applyImpulse(V.mul(v, -0.35)); if (ok(t)) face(m, 12); return; }
  if (m.glide && m.glide.t > 0) { m.glide.t--; want = m.glide.to(); sp = m.glide.sp; }
  else if (ok(t)) {
    const base = V.sub(a, t.location), ang = V.toYaw(base) + (d.body === "fly" ? 26 : 12) * (m.seed > 50 ? 1 : -1) * (Math.sin(s * 0.35) > -0.3 ? 1 : -1);
    const r = d.keep + Math.sin(s * 0.7) * 1.2, h = d.hover + Math.sin(s * 1.3) * 0.45;
    want = V.add(t.location, V.add(V.mul(V.yaw(ang), r), { x: 0, y: h, z: 0 }));
    if (V.flat(a, t.location) > d.keep + 6) want = V.add(t.location, { x: 0, y: h + 1, z: 0 });
  } else if (m.pet && ok(m.owner)) {
    const o = m.owner.location, f = V.yaw(m.owner.getRotation().y), side = V.turn(f, 115); want = V.add(o, { x: side.x * 3 + Math.sin(s) * 0.4, y: 1.5 + Math.sin(s * 1.3) * 0.3, z: side.z * 3 + Math.cos(s * 0.8) * 0.4 });
    const l = V.dist(want, a); sp = clamp(l * 0.12, 0.06, 0.75); if (l < 1.2) { const c = m.e.getRotation().y; m.e.setRotation({ x: 0, y: c + clamp(wrap(m.owner.getRotation().y - c), -5, 5) }); }
  } else {
    if (m.n % 100 === 0) m.home = V.add(m.home, { x: rnd(-6, 6), y: 0, z: rnd(-6, 6) });
    const g = m.n % 10 === 0 || m.gy === undefined ? (m.gy = ground(m.dim, a, 1, 24) ?? a.y - 2) : m.gy;
    want = { x: m.home.x + Math.sin(s * 0.4) * 5, y: g + Math.max(0.6, d.hover) + Math.sin(s) * 0.5, z: m.home.z + Math.cos(s * 0.33) * 5 }; sp *= 0.5;
  }
  const dv = V.sub(want, a), l = V.len(dv), k = Math.min(1, l / 2.5) * sp, v = m.e.getVelocity(), n = V.norm(dv), soft = m.glide?.t > 0 ? 0.45 : 0.14;
  m.e.applyImpulse({ x: (n.x * k - v.x) * soft, y: (n.y * k - v.y) * soft, z: (n.z * k - v.z) * soft });
  if (!m.act || m.t < m.hit1) {
    if (ok(t)) face(m, 14);
    else if (Math.hypot(v.x, v.z) > 0.03) { const c = m.e.getRotation().y; m.e.setRotation({ x: 0, y: c + clamp(wrap(V.toYaw(v) - c), -8, 8) }); }
  }
}
export const lunge = (m, ticks, sp, to) => { m.glide = { t: ticks, sp, to }; };

function step(m) {
  const e = m.e;
  m.n++; m.age++;
  if (m.fallen) return lie(m);
  if (m.dead !== undefined) { if (m.d.lie) settle(m); if (--m.dead <= 0) finish(m); else if (m.dead % 4 === 0) fx(m.dim, "wisp", V.up(pos(m), rnd(0.2, m.d.h)), m.d.realm, m.d.w); return; }
  if (m.rider) { if (m.n % 10 === 0) m.dim = e.dimension; m.tgt = undefined; return; } // whoever sits on it decides, see ride.js
  if (m.n % 10 === 0) { m.dim = e.dimension; m.awake = near(m.dim, pos(m), m.d.boss ? 64 : 40).length > 0; if (m.awake && !m.asleep) findTarget(m); }
  if (m.awake === undefined) m.awake = true;
  if (!m.awake) return;
  if (m.elite && m.n % 6 === 0) fx(m.dim, "wisp", V.up(pos(m), rnd(0.2, m.d.h)), m.n % 12 ? m.d.realm : "gold", m.d.w * 1.3);
  if (m.d.boss && m.n % 40 === 0) music(m);
  if (m.leap && m.leap(m, ++m.lt)) m.leap = undefined;
  if (m.channel) { hooks.channel(m); if (m.d.body === "fly" || m.d.body === "float") fly(m); return; }
  if (m.act) {
    m.t++;
    const c = m.clip, mv = m.mv;
    if (m.t < m.hit1 - 2 && !mv.noface && m.d.body !== "fly" && m.d.body !== "float") face(m, mv.turn ?? 11);
    const i = c[2].indexOf(m.t);
    if (i >= 0 && mv.hit) mv.hit(m, i);
    if (mv.tick) mv.tick(m, m.t);
    if (m.t >= c[1]) { const nx = mv.then; stop(m); if (nx) nx(m); }
  } else if (!m.asleep) {
    if (m.gcd > 0) m.gcd--;
    else if (m.n % 3 === 0) choose(m);
    if (m.n % 160 === 0 && Math.random() < 0.4) voice(m, "say");
  }
  if (m.d.body === "fly" || m.d.body === "float") fly(m);
  else if (m.d.body === "burrow" && !m.act) face(m, 6);
}
let tick = 0;
system.runInterval(() => {
  tick++;
  for (const [id, m] of mobs) {
    if (!ok(m.e)) { if (m.gone === undefined) m.gone = 0; if (++m.gone > 5) { mobs.delete(id); } continue; }
    m.gone = undefined;
    try { step(m); } catch (x) { if (globalThis.RW_DEBUG) console.error("[rw] step " + m.id + ":" + m.act + " " + x + " " + x.stack); quiet(() => stop(m)); }
  }
  for (const [id, k] of bolts) {
    k.t++;
    if (!ok(k.b)) { // gone: the hit event normally arrives within a tick or two; if it never does, settle it here
      k.off = (k.off ?? 0) + 1;
      if (k.off < 4) continue;
      bolts.delete(id);
      quiet(() => { const at = V.add(k.last, k.vel ?? { x: 0, y: 0, z: 0 }); land(k, at, k.by ? k.dim.getEntities({ location: at, maxDistance: 1.8, families: ["monster"] })[0] : foes({ dim: k.dim, pet: k.m.pet }, V.up(at, -1), 1.7)[0]); });
      continue;
    }
    if (k.t > (k.o.life ?? 70)) { bolts.delete(id); quiet(() => { fx(k.dim, "burst", k.b.location, k.col, 0.6); k.b.remove(); }); continue; }
    try {
      const a = k.b.location; k.last = a; k.vel = k.b.getVelocity();
      if (k.t % 2 === 0) fx(k.dim, "trail", a, k.col, k.o.blast ? 1.5 : 0.8);
      const h = k.tgt; if (h && ok(h) && k.t > 3) { const v = k.b.getVelocity(), n = V.norm(V.sub(V.up(h.location, 1), a)); k.b.applyImpulse({ x: (n.x * k.sp - v.x) * 0.12, y: (n.y * k.sp - v.y) * 0.12, z: (n.z * k.sp - v.z) * 0.12 }); }
      if (k.o.onFly) k.o.onFly(k, a);
    } catch { bolts.delete(id); }
  }
}, 1);

/** floaters come down to the ground */
function settle(m) { const a = pos(m), g = m.n % 5 === 0 || m.gy === undefined ? (m.gy = ground(m.dim, a, 2, 30) ?? a.y - m.d.lie) : m.gy, v = m.e.getVelocity(); m.e.applyImpulse({ x: -v.x * 0.3, y: clamp((g + m.d.lie - a.y) * 0.2, -0.45, 0.45) - v.y, z: -v.z * 0.3 }); }
export const LIE = 2400; // two minutes on the ground
function lie(m) {
  if (m.d.lie) settle(m);
  if (m.n % 12 === 0) { const a = V.up(pos(m), 0.15); fx(m.dim, "ring", a, m.d.realm, m.d.w * 1.2); fx(m.dim, "wisp", V.up(a, rnd(0.4, 2)), "gold", m.d.w * 1.4); }
  if (m.n % 40 === 0) for (const f of hooks.lie) quiet(() => f(m));
  if (--m.fallen <= 0) vanish(m);
}
export function vanish(m) { mobs.delete(m.e.id); fx(m.dim, "burst", V.up(pos(m), 0.6), m.d.realm, 5); sfx(m.dim, "random.fizz", pos(m), 0.7, 1.2); quiet(() => m.e.remove()); }
/** whoever hits it last has killed it. The blow that kills is never reported as harm, so every hit says it here as well */
export const blame = (e, p) => { const m = mobs.get(quiet(() => e.id)); if (m && !m.pet && ok(p)) m.killer = p; };
world.afterEvents.entityHitEntity.subscribe((ev) => { const p = ev.damagingEntity; if (ok(p) && p.typeId === "minecraft:player") blame(ev.hitEntity, p); });
world.afterEvents.projectileHitEntity.subscribe((ev) => { const p = ev.source, e = quiet(() => ev.getEntityHit().entity); if (e && ok(p) && p.typeId === "minecraft:player") blame(e, p); });
// ---- death: the body plays its own ending, then leaves loot
export function die(m) {
  if (m.pet) { hooks.faint?.(m); return; }
  if (m.dead !== undefined || m.fallen) return;
  if (m.act) { m.act = ""; }
  m.dead = (m.d.clips.death?.[1] ?? 20) + (m.d.boss ? 14 : 6);
  m.e.setProperty("rw:act", 1); quiet(() => m.e.clearVelocity());
  if (m.d.body === "fly" || m.d.body === "float") quiet(() => m.e.applyImpulse({ x: 0, y: -0.12, z: 0 }));
  voice(m, "death");
  later(2, () => { const last = m.killer; for (const f of hooks.death) quiet(() => f(m, last)); }); // the blow that kills is only named a moment after it lands
}
function finish(m) {
  if (m.d.boss && !m.d.egg) { // the spoils now; the body stays, so it can be bound
    m.fallen = LIE; quiet(() => m.e.setDynamicProperty("rw:fallen", true)); const at = { ...pos(m) }; if (m.d.lie) at.y -= m.d.lie - 0.4;
    fx(m.dim, "ring", V.up(at, 0.2), m.d.realm, 6); for (const f of hooks.boss) quiet(() => f(m, at)); return;
  }
  mobs.delete(m.e.id);
  const a = { ...pos(m) };
  fx(m.dim, "burst", V.up(a, 0.6), m.d.realm, m.d.boss ? 5 : 1.6 + m.d.w * 0.5); sfx(m.dim, "random.fizz", a, 0.5, 1.4);
  for (const f of hooks.boss) quiet(() => f(m, a));
  quiet(() => m.e.remove());
}
world.afterEvents.dataDrivenEntityTrigger.subscribe((ev) => { if (ev.eventId === "rw:fatal") { const m = mobs.get(ev.entity.id) ?? adopt(ev.entity); if (m) hooks.fatal?.(m); return; } if (ev.eventId !== "rw:dying") return; const m = mobs.get(ev.entity.id) ?? adopt(ev.entity); if (m) die(m); });
world.afterEvents.entityHurt.subscribe((ev) => {
  const m = mobs.get(quiet(() => ev.hurtEntity.id));
  if (!m) return;
  const s = ev.damageSource.damagingEntity;
  if (m.n % 2 === 0) voice(m, "hurt");
  fx(m.dim, "burst", V.up(pos(m), m.d.h * 0.5), m.d.realm, 0.7);
  if (ok(s) && pets.has(s.id) && !m.pet) { const o = pets.get(s.id).owner; if (ok(o)) m.killer = o; if (Math.random() < 0.3) m.tgt = s; }
  if (ok(s) && s.typeId === "minecraft:player") { m.killer = s; if (canHit(s)) m.tgt = s; if (m.asleep) hooks.wake?.(m); }
  hooks.struck?.(m, ev);
  // a hard hit during the wind-up of a small creature breaks its move
  if (m.act && !m.d.boss && !m.mv?.shield && m.t < m.hit1 - 3 && ev.damage >= Math.max(8, m.d.hp * 0.28) && m.act !== "wake") { stop(m); fx(m.dim, "glint", eye(m), "white", 1.6); sfx(m.dim, "random.anvil_land", pos(m), 0.4, 1.8); }
});
world.afterEvents.entitySpawn.subscribe((ev) => { if (!ok(ev.entity) || !ev.entity.typeId.startsWith("rw:")) return; const m = adopt(ev.entity); if (m && ev.cause === "Spawned" && !globalThis.RW_DEBUG && Math.random() < 0.05) crown(m); if (m && ev.cause === "Spawned") for (const f of hooks.born) f(m); });
// ---- boss music, for whoever stands near
const hears = new Map();
function music(m) { for (const p of near(m.dim, pos(m), 48)) { if (!hears.has(p.id)) quiet(() => p.playMusic("music.game.endboss", { fade: 1, loop: true, volume: 0.8 })); hears.set(p.id, system.currentTick); } }
system.runInterval(() => { for (const [id, t] of hears) if (system.currentTick - t > 70) { hears.delete(id); const p = world.getAllPlayers().find((q) => q.id === id); if (p) quiet(() => p.stopMusic()); } }, 20);
world.afterEvents.entityLoad.subscribe((ev) => { if (ok(ev.entity) && ev.entity.typeId.startsWith("rw:")) adopt(ev.entity); });
world.afterEvents.worldLoad.subscribe(() => { for (const d of ["overworld", "nether", "the_end", "rw:skylands", "rw:spire"]) quiet(() => { for (const e of world.getDimension(d).getEntities({ families: ["rw"] })) adopt(e); }); });
