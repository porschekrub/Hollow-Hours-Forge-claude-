// Two ways to a companion. A beaten boss lies still for two minutes: throw a Rune Orb at it. A slain dragon leaves an egg: set it down, let it hatch, and raise the young one.
// Either way the Bond Flute calls it and sends it home.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { DATA } from "./data.js";
import { V, rnd, ok, quiet, later, fx, sfx, near, ground } from "./util.js";
import { mobs, pets, hooks, shoot, start, vanish, voice, pos, LIE } from "./engine.js";

const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const bar = (p, m) => quiet(() => p.onScreenDisplay.setActionBar(m));
const name = (id) => tr(`entity.rw:${id}.name`);
const PET = /^rw:pet_(\w+)$/, isPet = (t) => { const m = PET.exec(t ?? ""); return m && DATA[m[1]]?.pet ? m[1] : undefined; };
/** what a player owns: { ids: { vythra: restUntil }, out: id or null, last: id, age: { vythra: seconds raised, while it is young } }. It lives with the player, so losing the flute loses nothing. */
export const roster = (p) => { try { const r = JSON.parse(p.getDynamicProperty("rw:pets") ?? "{}"); return { ids: r.ids ?? {}, out: r.out ?? null, last: r.last ?? null, age: r.age ?? {} }; } catch { return { ids: {}, out: null, last: null, age: {} }; } };
const save = (p, r) => quiet(() => p.setDynamicProperty("rw:pets", JSON.stringify(r)));
const REST = 1200;
export const mine = (p) => [...pets.values()].find((m) => m.pid === p.id && ok(m.e));

// ---- the body on the ground
hooks.boss.push((m) => { m.who = new Set(near(m.dim, pos(m), 64).map((p) => p.id)); if (ok(m.killer)) m.who.add(m.killer.id); });
hooks.lie.push((m) => { for (const p of near(m.dim, pos(m), 14)) if (m.who?.has(p.id) && !roster(p).ids[m.id] && !m.binding) bar(p, mix(tr("rw.orb.lies"), ` ${Math.ceil(m.fallen / 20)}`)); });
const back = (p, dim, at) => { if (p.getGameMode() !== "Creative") quiet(() => dim.spawnItem(new ItemStack("rw:soul_orb", 1), V.up(at, 0.5))); };
export function throwOrb(p) {
  const f = p.getViewDirection(), dim = p.dimension;
  sfx(dim, "random.bow", p.location, 0.7, 0.8);
  return shoot({ e: p, d: undefined, dim, player: p }, "orb", { from: V.add(p.getHeadLocation(), V.mul(f, 1)), dir: f, speed: 1.35, dmg: 0, col: "sonic", life: 80, only: true, onLand: (at, victim) => landed(p, dim, at, victim) });
}
function landed(p, dim, at, victim) {
  if (!ok(p)) return;
  let best, bd = 5.5;
  for (const m of mobs.values()) if (m.fallen && ok(m.e) && m.dim.id === dim.id) { const d = victim?.id === m.e.id ? 0 : V.dist(pos(m), at) - m.d.w * 0.5; if (d < bd) { bd = d; best = m; } }
  if (!best) { const k = victim && mobs.get(victim.id); if (k?.d.egg) bar(p, tr("rw.orb.dragon")); else if (k?.d.boss) bar(p, tr("rw.orb.first")); else bar(p, tr("rw.orb.none")); return back(p, dim, at); }
  bind(p, best, at);
}
const giveFlute = (p) => { const inv = p.getComponent("minecraft:inventory").container; for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === "rw:bond_flute") return; const left = inv.addItem(new ItemStack("rw:bond_flute", 1)); if (left) quiet(() => p.dimension.spawnItem(left, p.location)); };
/** the orb hangs over the body, closes three rings on it, and it is done */
export function bind(p, m, at) {
  const r = roster(p), refuse = (k) => { bar(p, tr(k)); back(p, m.dim, at); return false; };
  if (DATA[m.id].egg) return refuse("rw.orb.dragon");
  if (!DATA[m.id].pet) return refuse("rw.orb.none");
  if (!m.who?.has(p.id)) return refuse("rw.orb.help");
  if (r.ids[m.id] !== undefined) return refuse("rw.orb.have");
  if (m.binding) return refuse("rw.orb.busy");
  m.binding = true; m.fallen = Math.max(m.fallen, 200);
  const a = { ...pos(m) }; if (m.d.lie) a.y -= m.d.lie;
  for (let i = 0; i < 3; i++) later(i * 16, () => { fx(m.dim, "vortex", V.up(a, 0.4), "sonic", m.d.w * 2.4 - i); fx(m.dim, "ring", V.up(a, 0.2 + i * 0.6), i % 2 ? "gold" : "sonic", m.d.w * 2 - i * 0.8); fx(m.dim, "glint", V.up(a, 3), "gold", 3 + i); sfx(m.dim, "block.enchanting_table.use", a, 1.4, 0.8 + i * 0.25); sfx(m.dim, "random.orb", a, 1, 0.7 + i * 0.3); });
  later(52, () => {
    if (!ok(p)) { m.binding = false; return; }
    const q = roster(p); q.ids[m.id] = 0; q.last = m.id; save(p, q);
    fx(m.dim, "burst", V.up(a, 1.4), m.d.realm, 6); fx(m.dim, "burst", V.up(a, 1.4), "gold", 4); sfx(m.dim, "random.levelup", a, 1.6, 0.8); sfx(m.dim, "beacon.power", a, 1.2, 1.4);
    quiet(() => p.onScreenDisplay.setTitle(tr("rw.orb.done"), { subtitle: name(m.id), fadeInDuration: 8, stayDuration: 60, fadeOutDuration: 16 }));
    giveFlute(p);
    later(70, () => ok(p) && p.sendMessage(tr("rw.orb.flute")));
    // someone else who fought may still want theirs
    if (world.getAllPlayers().some((u) => u.id !== p.id && m.who.has(u.id) && u.dimension.id === m.dim.id && V.dist(u.location, a) < 64 && roster(u).ids[m.id] === undefined)) m.binding = false; else vanish(m);
  });
  return true;
}

// ---- out and home
const now = () => world.getAbsoluteTime();
function body(e, p, id) {
  const d = DATA[id], k = d.pet;
  const m = { e, id, dim: e.dimension, pet: true, owner: p, pid: p.id, act: "", t: 0, cd: {}, gcd: 30, n: 0, home: { ...e.location }, seed: rnd(0, 100), hitby: new Map(), age: 0, shield: false,
    d: { ...d, boss: false, w: d.w * k, h: d.h * k, dmg: d.dmg * 0.6, speed: Math.max(d.speed, 0.3), pitch: d.pitch * 1.5, keep: d.keep ? 3.4 : 0, hover: d.hover ? 1 : 0, lie: undefined } };
  const a = roster(p).age[id]; if (a !== undefined) { m.young = true; m.grown = a; m.d.pitch *= 1.5; quiet(() => { e.setProperty("rw:grow", stage(a)); e.triggerEvent("rw:young"); }); }
  else if (d.egg) quiet(() => { e.setProperty("rw:grow", 10); e.triggerEvent("rw:saddle"); }); // it swells to its full size as it arrives, and lets you up
  else quiet(() => e.triggerEvent("rw:saddle"));
  mobs.set(e.id, m); pets.set(e.id, m); return m;
}
// ---- raising one: eight minutes at your side, or sooner for every piece of meat
export const RAISE = 480, stage = (a) => Math.min(9, Math.floor((a / RAISE) * 10));
const keepAge = (m) => { const p = m.owner; if (!m.young || !ok(p)) return; const r = roster(p); if (r.age[m.id] === undefined) return; r.age[m.id] = Math.round(m.grown); save(p, r); };
export function grow(m, secs) {
  if (!m.young || !ok(m.e)) return; const was = stage(m.grown); m.grown += secs;
  if (m.grown >= RAISE) {
    m.young = false; const p = m.owner; if (ok(p)) { const r = roster(p); delete r.age[m.id]; save(p, r); quiet(() => p.onScreenDisplay.setTitle(tr("rw.young.up"), { subtitle: name(m.id), fadeInDuration: 8, stayDuration: 60, fadeOutDuration: 16 })); }
    quiet(() => { m.e.setProperty("rw:grow", 10); m.e.triggerEvent("rw:grown"); m.e.triggerEvent("rw:saddle"); }); later(80, () => ok(p) && p.sendMessage(tr("rw.ride.tip"))); const a = pos(m); fx(m.dim, "vortex", a, m.d.realm, 4); fx(m.dim, "burst", V.up(a, 1), "gold", 5); fx(m.dim, "ring", V.up(a, 0.2), m.d.realm, 5); sfx(m.dim, "random.levelup", a, 1.4, 0.7); later(12, () => ok(m.e) && !m.act && start(m, "roar"));
    return;
  }
  const now1 = stage(m.grown); if (now1 !== was) { quiet(() => m.e.setProperty("rw:grow", now1)); fx(m.dim, "burst", V.up(pos(m), 0.6), "gold", 1.4); keepAge(m); }
}
export function feed(m) {
  if (!m?.young || (m.ate ?? -99) > system.currentTick - 8) return false; m.ate = system.currentTick; const a = V.up(pos(m), m.d.h * 0.7);
  for (let i = 0; i < 4; i++) quiet(() => m.dim.spawnParticle("minecraft:heart_particle", V.add(a, { x: rnd(-0.6, 0.6), y: rnd(0, 0.5), z: rnd(-0.6, 0.6) }))); voice(m, "say"); grow(m, 48);
  if (m.young) bar(m.owner, mix(name(m.id), " ", tr("rw.young.pct", [String(Math.floor((m.grown / RAISE) * 100))]))); return true;
}
world.afterEvents.dataDrivenEntityTrigger.subscribe((ev) => { if (ev.eventId === "rw:fed") feed(pets.get(ev.entity.id)); });
export function call(p, id, spot) {
  let r = roster(p); if (r.ids[id] === undefined) return;
  const wait = r.ids[id] - now(); if (wait > 0 && wait <= REST) { bar(p, mix(name(id), " ", tr("rw.pet.rest", [String(Math.ceil(wait / 20))]))); return; }
  home(p, true); r = roster(p);
  const dim = p.dimension, f = V.yaw(p.getRotation().y); let at = spot ?? V.add(p.location, V.mul(f, DATA[id].egg && r.age[id] === undefined ? 5 : 3)); const g = ground(dim, at, 3, 8); if (g === undefined) at = { ...p.location }; else at.y = g; if (DATA[id].hover) at.y += 0.6;
  let e; try { e = dim.spawnEntity("rw:pet_" + id, at); } catch { bar(p, tr("rw.pet.nowhere")); return; }
  e.setDynamicProperty("rw:owner", p.id); e.addTag("rwp" + p.id); quiet(() => e.getComponent("minecraft:tameable")?.tame(p)); quiet(() => e.triggerEvent("rw:tamed"));
  const m = body(e, p, id); quiet(() => e.setRotation({ x: 0, y: p.getRotation().y }));
  r.out = id; r.last = id; save(p, r);
  fx(dim, "vortex", at, DATA[id].realm, 3); fx(dim, "burst", V.up(at, 0.8), "gold", 2.4); voice(m, "big"); later(8, () => ok(m.e) && !m.act && start(m, "roar"));
  return m;
}
export function home(p, quietly) {
  const m = mine(p); if (m) keepAge(m); const r = roster(p); if (r.out) { r.out = null; save(p, r); }
  for (const x of pets.values()) if (x.pid === p.id) gone(x);
  if (m && !quietly) sfx(p.dimension, "block.enchanting_table.use", p.location, 1, 0.7);
  return !!m;
}
function gone(m) { if (m.rider) hooks.off?.(m); mobs.delete(m.e.id); pets.delete(m.e.id); if (!ok(m.e)) return; fx(m.dim, "burst", V.up(pos(m), 0.8), m.d.realm, 2.4); quiet(() => m.e.remove()); }
hooks.faint = (m) => {
  if (m.fainted) return; m.fainted = true; const p = m.owner;
  if (ok(p)) { const r = roster(p); r.ids[m.id] = now() + REST; r.out = null; save(p, r); bar(p, mix(name(m.id), " ", tr("rw.pet.faint"))); sfx(m.dim, "random.fizz", pos(m), 1, 0.7); }
  system.run(() => gone(m));
};
export async function flute(p) {
  if (mine(p)?.rider) { hooks.breath?.(mine(p)); return; } // in the saddle it asks for fire
  const r = roster(p), ids = Object.keys(r.ids).filter((k) => DATA[k]?.pet);
  if (!ids.length) { bar(p, tr("rw.pet.empty")); return; }
  sfx(p.dimension, "note.flute", p.location, 0.8, 1);
  if (p.isSneaking) { if (mine(p)) home(p); else call(p, r.last && ids.includes(r.last) ? r.last : ids[0]); return; } // quick: the last one, in or out
  const out = mine(p), f = new ActionFormData().title(tr("item.rw:bond_flute")).body(tr("rw.pet.pick"));
  const up = out?.d.ride && !out.young ? 1 : 0; if (up) f.button(mix(tr("rw.ride.up"), "\n", name(out.id)), `textures/items/rw/egg_${out.id}`);
  if (out) f.button(mix(tr("rw.pet.home"), "\n", name(out.id)), "textures/items/rw/bond_flute");
  const rest = ids.filter((k) => k !== out?.id);
  for (const k of rest) { const w = r.ids[k] - now(); f.button(r.age[k] !== undefined ? mix(name(k), "\n", tr("rw.young.pct", [String(Math.floor((r.age[k] / RAISE) * 100))])) : w > 0 && w <= REST ? mix(name(k), "\n", tr("rw.pet.rest", [String(Math.ceil(w / 20))])) : name(k), `textures/items/rw/egg_${k}`); }
  let q; for (let i = 0; i < 20; i++) { q = await f.show(p); if (q.cancelationReason !== "UserBusy") break; await system.waitTicks(5); }
  if (q.canceled || !ok(p)) return;
  if (up && q.selection === 0) hooks.ride?.(p); else if (out && q.selection === up) home(p); else { const k = rest[q.selection - (out ? 1 + up : 0)]; if (k) call(p, k); }
}
world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId;
  if (id === "rw:bond_flute") flute(p).catch(() => {});
  if (id === "rw:soul_orb") { if (!throwOrb(p)) return; if (p.getGameMode() !== "Creative") { const c = p.getComponent("minecraft:inventory").container, s = c.getItem(p.selectedSlotIndex); if (s?.typeId === id) { if (s.amount > 1) { s.amount--; c.setItem(p.selectedSlotIndex, s); } else c.setItem(p.selectedSlotIndex, undefined); } } }
});
// it goes for what you hit
world.afterEvents.entityHurt.subscribe((ev) => { const s = ev.damageSource.damagingEntity; if (quiet(() => s.typeId) !== "minecraft:player") return; const m = mine(s); if (m && ok(ev.hurtEntity) && ev.hurtEntity.id !== m.e.id) m.want = ev.hurtEntity; });
system.runInterval(() => {
  for (const [id, m] of pets) {
    if (!ok(m.e)) { if ((m.lost = (m.lost ?? 0) + 1) > 2) { pets.delete(id); mobs.delete(id); if (ok(m.owner)) { const r = roster(m.owner); if (r.out === m.id) { keepAge(m); call(m.owner, m.id); } } } continue; } // its chunk went to sleep: it comes to you
    m.lost = 0; const p = m.owner; if (!ok(p)) { gone(m); continue; } if (m.rider) continue;
    if (p.dimension.id !== m.e.dimension.id || V.dist(p.location, m.e.location) > 26) { const a = V.add(p.location, V.mul(V.yaw(p.getRotation().y), m.young ? -2 : -1.4 - m.d.w * 0.6)), g = ground(p.dimension, a, 3, 6); quiet(() => m.e.teleport({ x: a.x, y: (g ?? p.location.y) + m.d.hover, z: a.z }, { dimension: p.dimension })); m.dim = p.dimension; m.tgt = undefined; m.want = undefined; }
    if (m.young) { grow(m, 1); if (m.young && Math.floor(m.grown) % 10 === 0) keepAge(m); }
    const h = m.e.getComponent("minecraft:health"); if (h && !m.tgt && h.currentValue < h.effectiveMax) quiet(() => h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 2)));
  }
}, 20);
// ---- leaving and coming back: the roster remembers who was out
const stray = (e) => { const id = isPet(quiet(() => e.typeId)); if (!id || pets.has(e.id)) return; const o = quiet(() => e.getDynamicProperty("rw:owner")); const p = world.getAllPlayers().find((u) => u.id === o); if (p && !mine(p) && roster(p).out === id) body(e, p, id); else quiet(() => e.remove()); };
world.afterEvents.entityLoad.subscribe((ev) => { const e = ev.entity; if (isPet(quiet(() => e.typeId))) later(80, () => ok(e) && stray(e)); });
world.afterEvents.playerLeave.subscribe((ev) => { for (const m of [...pets.values()]) if (m.pid === ev.playerId) gone(m); });
export function comeBack(p) { if (!ok(p)) return; const r = roster(p); if (r.out && !mine(p)) { for (const e of p.dimension.getEntities({ tags: ["rwp" + p.id] })) quiet(() => e.remove()); return call(p, r.out); } }
world.afterEvents.playerSpawn.subscribe((ev) => { if (ev.initialSpawn) later(100, () => comeBack(ev.player)); });

// ---- the eggs
export const NESTS = new Map();
const EGG = /^rw:egg_(\w+)$/, ITEM = /^rw:dragon_egg_(\w+)$/, HATCH = 1200;
const nest = (e) => { const id = EGG.exec(quiet(() => e.typeId) ?? "")?.[1]; if (id && DATA[id]?.egg && !NESTS.has(e.id)) NESTS.set(e.id, { e, id, n: 0, left: quiet(() => e.getDynamicProperty("rw:left")), pid: quiet(() => e.getDynamicProperty("rw:owner")) }); return NESTS.get(e.id); };
const wetOrHot = (dim, a) => /lava|water|void/.test(quiet(() => dim.getBlock(a)?.typeId) ?? "");
/** where an egg can lie: solid and dry ground here, or else at the feet of whoever is nearest */
function dry(dim, at, who) {
  const g = ground(dim, V.up(at, 1), 2, 24); if (g !== undefined && !wetOrHot(dim, { x: at.x, y: g + 0.2, z: at.z })) return { x: at.x, y: g + 0.1, z: at.z };
  const p = ok(who) && who.dimension.id === dim.id ? who : near(dim, at, 80)[0]; return p ? { ...p.location } : at;
}
/** a slain dragon leaves its egg where it fell */
hooks.boss.push((m, at) => { if (!m.d.egg || m.pet) return; const a = dry(m.dim, at, m.killer), e = quiet(() => m.dim.spawnEntity("rw:egg_" + m.id, a)); if (!e) return; nest(e); fx(m.dim, "vortex", a, m.d.realm, 2.4); sfx(m.dim, "random.levelup", a, 1, 1.5); for (const p of near(m.dim, a, 48)) later(60, () => ok(p) && bar(p, tr("rw.egg.drop"))); });
export function layEgg(p, id) {
  if (!DATA[id]?.egg) return false; if (roster(p).ids[id] !== undefined) { bar(p, tr("rw.orb.have")); return false; }
  const dim = p.dimension, at = V.add(p.location, V.mul(V.yaw(p.getRotation().y), 2)), g = ground(dim, at, 2, 4); if (g === undefined || wetOrHot(dim, { x: at.x, y: g + 0.2, z: at.z })) { bar(p, tr("rw.egg.ground")); return false; }
  for (const k of NESTS.values()) if (k.pid === p.id && k.id === id && ok(k.e)) { bar(p, tr("rw.egg.one")); return false; }
  const a = { x: at.x, y: g + 0.05, z: at.z }, e = quiet(() => dim.spawnEntity("rw:egg_" + id, a)); if (!e) return false;
  e.setDynamicProperty("rw:owner", p.id); e.setDynamicProperty("rw:left", HATCH); NESTS.delete(e.id); nest(e); quiet(() => e.setProperty("rw:warm", 1)); fx(dim, "ring", V.up(a, 0.2), DATA[id].realm, 2); sfx(dim, "dig.stone", a, 1, 0.7); bar(p, tr("rw.egg.set")); return true;
}
function hatch(k, p) {
  const a = { ...k.e.location }, dim = k.e.dimension, r = DATA[k.id].realm; NESTS.delete(k.e.id); quiet(() => k.e.remove()); if (roster(p).ids[k.id] !== undefined) return;
  fx(dim, "burst", V.up(a, 0.6), r, 5); fx(dim, "burst", V.up(a, 0.8), "gold", 3); fx(dim, "vortex", a, r, 2.6); sfx(dim, "random.glass", a, 1.2, 0.7); sfx(dim, "random.levelup", a, 1.2, 1.3);
  const q = roster(p); q.ids[k.id] = 0; q.age[k.id] = 0; q.last = k.id; save(p, q); giveFlute(p);
  quiet(() => p.onScreenDisplay.setTitle(tr("rw.egg.hatched"), { subtitle: name(k.id), fadeInDuration: 8, stayDuration: 60, fadeOutDuration: 16 })); later(70, () => ok(p) && p.sendMessage(tr("rw.egg.raise"))); return call(p, k.id, a);
}
system.runInterval(() => {
  for (const [key, k] of NESTS) quiet(() => {
    if (!ok(k.e)) { NESTS.delete(key); return; } const a = k.e.location, dim = k.e.dimension, r = DATA[k.id].realm; k.n++;
    if (k.left === undefined) { // lying free: walk up to it and it is in your bag
      if (k.n % 2 === 0) { fx(dim, "wisp", V.up(a, rnd(0.2, 1.4)), k.n % 4 ? "gold" : r, 1.6); if (k.n % 6 === 0) fx(dim, "ring", V.up(a, 0.1), r, 1.6); }
      if (wetOrHot(dim, a)) k.e.teleport(dry(dim, a)); if (k.n < 5) return;
      for (const p of near(dim, a, 2)) { if (p.getGameMode() === "Spectator") continue; const left = p.getComponent("minecraft:inventory").container.addItem(new ItemStack("rw:dragon_egg_" + k.id, 1)); if (left) { bar(p, tr("rw.egg.full")); continue; } NESTS.delete(key); k.e.remove(); sfx(dim, "random.pop", a, 1, 0.8); fx(dim, "burst", V.up(a, 0.6), "gold", 1.6); bar(p, tr("rw.egg.got")); return; }
      return;
    }
    const p = world.getAllPlayers().find((u) => u.id === k.pid), here = p && p.dimension.id === dim.id && V.dist(p.location, a) < 32;
    if (k.left > 0) { k.left -= 10; if (k.n % 10 === 0) k.e.setDynamicProperty("rw:left", k.left); }
    const w = k.left > HATCH * 0.6 ? 1 : k.left > HATCH * 0.25 ? 2 : 3; if (k.e.getProperty("rw:warm") !== w) { k.e.setProperty("rw:warm", w); fx(dim, "burst", V.up(a, 0.6), r, 1.6); sfx(dim, "dig.stone", a, 1, 1.4); }
    if (k.n % (w === 3 ? 2 : 5) === 0) { fx(dim, "wisp", V.up(a, rnd(0.3, 1.2)), r, 1.4); sfx(dim, "random.click", a, 0.35, 0.6 + w * 0.2); }
    if (here && k.n % 2 === 0 && V.dist(p.location, a) < 8 && k.left > 0) bar(p, tr("rw.egg.wait", [String(Math.ceil(k.left / 20))]));
    if (k.left <= 0 && here) hatch(k, p);
  });
}, 10);
world.afterEvents.entityLoad.subscribe((ev) => { if (EGG.test(quiet(() => ev.entity.typeId) ?? "")) later(5, () => ok(ev.entity) && nest(ev.entity)); });
world.afterEvents.worldLoad.subscribe(() => { for (const d of ["overworld", "nether", "the_end", "rw:skylands"]) quiet(() => { for (const e of world.getDimension(d).getEntities({ families: ["rw_egg"] })) nest(e); }); });
world.afterEvents.itemUse.subscribe((ev) => { const p = ev.source, id = ITEM.exec(ev.itemStack?.typeId ?? "")?.[1]; if (!id || !layEgg(p, id)) return; const c = p.getComponent("minecraft:inventory").container; if (p.getGameMode() !== "Creative" && c.getItem(p.selectedSlotIndex)?.typeId === ev.itemStack.typeId) c.setItem(p.selectedSlotIndex, undefined); });
