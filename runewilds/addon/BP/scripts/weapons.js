// Weapons: tap and hold (or right click) for the skill, plain hits carry a small extra.
import { world, system, EquipmentSlot, GameMode, EntityDamageCause, ButtonState, InputButton, EntityComponentTypes } from "@minecraft/server";
import { V, rnd, irnd, pick, clamp, wrap, ok, quiet, later, fx, sfx, shake, near, canHit, ground, DODGE, sees } from "./util.js";
import { bolts, shoot, hazard, PLAYER_HIT, mobs, blame } from "./engine.js";

export const foe = (e) => ok(e) && !mobs.get(e.id)?.asleep && e.typeId !== "minecraft:player" && mobs.get(e.id)?.dead === undefined && quiet(() => e.matches({ families: ["monster"] })) === true;
export const foes = (dim, at, r) => { try { return dim.getEntities({ location: at, maxDistance: r, families: ["monster"] }).filter(foe); } catch { return []; } };
export function strike(p, e, dmg, o = {}) {
  if (!foe(e)) return false;
  blame(e, p); const done = quiet(() => e.applyDamage(dmg, { cause: EntityDamageCause.entityAttack, damagingEntity: p }));
  if (!ok(e)) return true;
  if (o.kb || o.up) { const d = o.dir ?? V.sub(e.location, p.location), l = Math.hypot(d.x, d.z) || 1; quiet(() => e.applyKnockback({ x: (d.x / l) * (o.kb ?? 0), z: (d.z / l) * (o.kb ?? 0) }, o.up ?? 0.2)); }
  if (o.eff) for (const [id, s, a] of o.eff) quiet(() => e.addEffect(id, s * 20, { amplifier: a ?? 0 }));
  if (o.fire) quiet(() => e.setOnFire(o.fire));
  fx(p.dimension, "burst", V.up(e.location, 1), o.col ?? "white", 1);
  return done;
}
export const look = (p) => { const f = p.getViewDirection(), l = Math.hypot(f.x, f.z) || 1; return { x: f.x / l, y: 0, z: f.z / l }; };
export const push = (p, k, up) => { const f = look(p); quiet(() => p.applyKnockback({ x: f.x * k, z: f.z * k }, up)); };
export const cone = (p, r, deg, dmg, o = {}) => { const f = V.toYaw(look(p)); let n = 0; for (const e of foes(p.dimension, p.location, r + 1.5)) { const d = V.sub(e.location, p.location); if (V.flat(e.location, p.location) > 1.4 && Math.abs(wrap(V.toYaw(d) - f)) > deg / 2) continue; if (strike(p, e, dmg, o) !== false) n++; } return n; };
export const area = (p, at, r, dmg, o = {}) => { let n = 0; for (const e of foes(p.dimension, at, r)) if (strike(p, e, dmg, { dir: V.sub(e.location, at), ...o }) !== false) n++; return n; };
export const act = (p, name) => { const c = chain.get(p.id) ?? { n: 0, t: 0, busy: 0 }; chain.set(p.id, c); c.busy = system.currentTick + 9; quiet(() => p.playAnimation("animation.rw.use_" + name, { blendOutTime: 0.15 })); };
/** a light turn of the wrist for an ordinary swing, three different ones in a row */
const SWING = {"starfall": "blade", "briarfang": "blade", "frostfang_blades": "blade", "rift_dagger": "blade", "grovebreaker": "heavy", "avalanche_maul": "heavy", "cinder_cleaver": "heavy", "scorpion_glaive": "pole", "crown_reaper": "pole", "geode_staff": "staff", "focus": "staff", "sun_disc": "disc", "dragonmaw_cannon": "gun", "moonveil": "swift", "tidebreaker": "blade", "galesabre": "swift", "sunforged": "heavy", "duskfang": "blade", "oathkeeper": "blade", "cinder_tome": "tome", "hailglass_orb": "tome", "stormcaller": "staff", "wildroot_staff": "staff", "nullstar": "staff"}, chain = new Map();
world.afterEvents.playerSwingStart.subscribe((ev) => {
  const p = ev.player, kind = SWING[key(ev.heldItemStack?.typeId)]; if (!kind || !ok(p)) return; const now = system.currentTick, c = chain.get(p.id) ?? { n: 0, t: 0, busy: 0 }; chain.set(p.id, c);
  if (now < c.busy) return; if (now - c.t > 24) c.n = 0; if (now - c.t < 5) return; c.t = now; c.n = (c.n % 3) + 1; quiet(() => p.playAnimation(`animation.rw.swing_${kind}_${c.n}`, { blendOutTime: 0.1 }));
}, { swingSource: "Attack" });
world.afterEvents.playerLeave.subscribe((ev) => chain.delete(ev.playerId));
export const heal = (p, n) => quiet(() => { const h = p.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + n)); });
export const you = (p) => ({ e: p, d: undefined, dim: p.dimension, player: p, tgt: undefined });
/** ground spikes that hurt monsters */
export const spike = (p, kind, at, col, dmg, o = {}) => hazard({ ...you(p), d: { realm: col, dmg: 1 } }, kind, at, { tel: o.tel ?? 5, r: o.r ?? 1.4, col, by: (c, r) => area(p, c, r + 0.5, dmg, { up: 0.5, kb: 0.1, col, ...o }) });
export const row = (p, kind, col, n, dmg, o = {}) => { const f = V.turn(look(p), o.turn ?? 0), a = p.location; for (let i = 1; i <= n; i++) later(i * 1.5 + (o.delay ?? 0), () => spike(p, kind, V.add(a, V.mul(f, 1 + i * 1.3)), col, dmg, o)); };
export const smash = (p, at, r, col) => { fx(p.dimension, "ring", V.up(at, 0.12), col, r); fx(p.dimension, "dust", V.up(at, 0.2), col, r); sfx(p.dimension, "random.explode", at, 0.6, 1.1); sfx(p.dimension, "mob.irongolem.throw", at, 1, 0.6); shake(p.dimension, at, 10, 0.28, 0.25); };
export const throwIt = (p, kind, o) => { const f = p.getViewDirection(); return shoot(you(p), kind, { from: V.add(V.up(p.getHeadLocation(), -0.15), V.mul(f, 0.9)), dir: f, speed: 1.6, ...o }); };
/** when a leap lands */
export const landing = (p, f, max = 40) => { let t = 0; const id = system.runInterval(() => { t++; if (!ok(p) || t > max) return system.clearRun(id); if (t > 5 && p.isOnGround) { system.clearRun(id); DODGE.set(p.id, system.currentTick + 6); f(p.location); } }, 1); };

PLAYER_HIT.fn = (k, at, victim) => {
  const p = k.by, o = k.o;
  if (!ok(p)) return;
  if (victim && foe(victim)) strike(p, victim, o.dmg, { kb: 0.4, col: k.col, ...o });
  if (o.blast) for (const e of foes(k.dim, at, o.blast)) if (e !== victim) strike(p, e, o.dmg * 0.7, { kb: 0.5, up: 0.3, col: k.col, ...o, dir: V.sub(e.location, at) });
};

/** cd in ticks */
export const WEAPONS = {
  briarfang: { cd: 60, col: "gloam", hit: { eff: [["poison", 4, 0]] }, use: (p) => { act(p, "briarfang"); DODGE.set(p.id, system.currentTick + 8); push(p, 2.6, 0.22); const done = new Set(); for (let i = 0; i < 7; i++) later(1 + i, () => { fx(p.dimension, "slash", V.up(p.location, 1), "gloam", 1.8, { a: p.getRotation().y + i * 50 }); for (const e of foes(p.dimension, p.location, 2.6)) if (!done.has(e.id)) { done.add(e.id); strike(p, e, 11, { eff: [["poison", 5, 1]], kb: 0.3, col: "gloam" }); } }); sfx(p.dimension, "item.trident.riptide_1", p.location, 0.7, 1.5); } },
  grovebreaker: { cd: 130, col: "gloam", hit: { eff: [["slowness", 2, 1]] }, use: (p) => { act(p, "grovebreaker"); push(p, 0.9, 0.75); DODGE.set(p.id, system.currentTick + 12); landing(p, (a) => { smash(p, a, 5, "gloam"); area(p, a, 5, 16, { up: 0.7, kb: 0.5, col: "gloam" }); for (let i = 0; i < 10; i++) spike(p, "root", V.add(a, V.mul(V.yaw(i * 36), 4.6)), "gloam", 7, { tel: 6 }); }); } },
  frostfang_blades: { cd: 50, col: "frost", hit: { eff: [["slowness", 3, 1]] }, use: (p) => { act(p, "frostfang_blades"); const f = p.getViewDirection(); for (let i = -3; i <= 3; i++) throwIt(p, "ice", { dir: V.norm(V.turn(f, i * 8)), dmg: 7, speed: 1.7, eff: [["slowness", 4, 2]], col: "frost" }); } },
  avalanche_maul: { cd: 120, col: "frost", hit: { kb: 0.9 }, use: (p) => { act(p, "avalanche_maul"); later(7, () => { const a = V.add(p.location, V.mul(look(p), 2.4)); smash(p, a, 3.6, "frost"); area(p, a, 3.6, 17, { up: 0.6, kb: 0.8, col: "frost" }); for (const g of [-18, 0, 18]) row(p, "ice", "frost", 9, 9, { turn: g, eff: [["slowness", 4, 3]] }); }); } },
  scorpion_glaive: { cd: 70, col: "sun", hit: { eff: [["poison", 3, 1]] }, use: (p) => { act(p, "scorpion_glaive"); for (const t of [2, 13]) later(t, () => { fx(p.dimension, "slash", V.up(p.location, 1), "poison", 3.4, { a: t * 40 }); sfx(p.dimension, "game.player.attack.nodamage", p.location, 1, 1.2); area(p, p.location, 3.9, 12, { eff: [["poison", 4, 1]], kb: t > 10 ? 1 : 0.1, col: "poison" }); }); } },
  sun_disc: { cd: 45, col: "sun", hit: { fire: 3 }, use: (p) => { act(p, "sun_disc"); const f = p.getViewDirection(), hits = new Map(); throwIt(p, "disc", { dmg: 12, fire: 4, speed: 1.35, life: 16, col: "sun" }); let t = 0; const at0 = p.getHeadLocation(); const id = system.runInterval(() => { t++; if (!ok(p) || t > 30) return system.clearRun(id); const out = t < 15 ? t * 1.15 : Math.max(0, 30 - t) * 1.15, c = t < 15 ? V.add(at0, V.mul(f, out)) : V.add(V.up(p.location, 1.2), V.mul(V.norm(V.sub(V.add(at0, V.mul(f, 17)), p.location)), out)); fx(p.dimension, "trail", c, "gold", 2.2); if (t > 15) for (const e of foes(p.dimension, c, 2.2)) if (!hits.has(e.id)) { hits.set(e.id, 1); strike(p, e, 10, { fire: 4, kb: 0.2, col: "sun" }); } if (t === 30) sfx(p.dimension, "item.trident.return", p.location, 0.8, 1.3); }, 1); } },
  geode_staff: { cd: 26, col: "deep", hit: {}, use: (p) => { act(p, "geode_staff"); const c = foes(p.dimension, V.add(p.location, V.mul(p.getViewDirection(), 9)), 11).sort((a, b) => V.dist(a.location, p.location) - V.dist(b.location, p.location)); for (let i = -1; i <= 1; i++) throwIt(p, "void", { dir: V.norm(V.turn(p.getViewDirection(), i * 16)), speed: 1.05, dmg: 7, blast: 1.7, home: c.length ? c[(i + 1) % c.length] : undefined, life: 50, col: "deep" }); } },
  crown_reaper: { cd: 90, col: "deep", hit: { steal: 1 }, use: (p) => { act(p, "crown_reaper"); const a = p.location; fx(p.dimension, "vortex", V.up(a, 0.2), "deep", 7); sfx(p.dimension, "mob.wither.shoot", a, 0.5, 0.7); for (const e of foes(p.dimension, a, 8)) { const d = V.sub(a, e.location), l = Math.hypot(d.x, d.z) || 1; if (l > 2) quiet(() => e.applyKnockback({ x: (d.x / l) * Math.min(1.8, l * 0.3), z: (d.z / l) * Math.min(1.8, l * 0.3) }, 0.3)); } later(9, () => { fx(p.dimension, "slash", V.up(p.location, 1), "deep", 4.2, { a: 0 }); fx(p.dimension, "slash", V.up(p.location, 1.2), "star", 3.6, { a: 180 }); const n = area(p, p.location, 4.6, 16, { eff: [["wither", 4, 1]], kb: 0.4, col: "deep" }); if (n) { heal(p, Math.min(8, n * 2.5)); fx(p.dimension, "burst", V.up(p.location, 1), "red", 1.6); } }); } },
  cinder_cleaver: { cd: 60, col: "ember", hit: { fire: 4 }, use: (p) => { act(p, "cinder_cleaver"); later(5, () => { fx(p.dimension, "slash", V.up(V.add(p.location, V.mul(look(p), 1.6)), 1), "ember", 3, { a: p.getRotation().y }); cone(p, 3.6, 130, 10, { fire: 5, kb: 0.4, col: "ember" }); row(p, "flame", "ember", 9, 9, { fire: 5 }); }); } },
  dragonmaw_cannon: { cd: 90, col: "ember", hit: { fire: 3 }, use: (p) => { act(p, "dragonmaw_cannon"); for (let i = 0; i < 9; i++) later(2 + i * 3, () => { if (!ok(p)) return; const f = p.getViewDirection(), a = V.add(V.up(p.getHeadLocation(), -0.4), V.mul(f, 1)); fx(p.dimension, "flame", a, "ember", 1, { dx: f.x, dy: f.y, dz: f.z }); if (i % 3 === 0) sfx(p.dimension, "mob.ghast.fireball", a, 0.7, 0.7); const yaw = V.toYaw(look(p)); for (const e of foes(p.dimension, p.location, 9)) if (Math.abs(wrap(V.toYaw(V.sub(e.location, p.location)) - yaw)) < 28) strike(p, e, 5, { fire: 5, col: "ember" }); }); later(30, () => throwIt(p, "fire", { dmg: 16, blast: 3.4, fire: 5, speed: 1.4, col: "ember" })); } },
  rift_dagger: { cd: 55, col: "star", hit: {}, use: (p) => { const f = p.getViewDirection(); const h = quiet(() => p.dimension.getEntitiesFromRay(p.getHeadLocation(), f, { maxDistance: 16, families: ["monster"] }))?.map((x) => x.entity).find(foe); const a = { ...p.location }; let to, face; if (h) { const b = V.yaw(h.getRotation().y); to = V.sub(h.location, V.mul(b, 1.6)); face = h.location; } else { const r = quiet(() => p.dimension.getBlockFromRay(p.getHeadLocation(), f, { maxDistance: 9 })); const d = r ? Math.max(0, V.dist(r.block.location, p.location) - 1.6) : 8; to = V.add(p.location, V.mul(f, d)); } fx(p.dimension, "burst", V.up(a, 1), "star", 2); sfx(p.dimension, "mob.endermen.portal", a, 1, 1.4); if (quiet(() => p.tryTeleport(to, { checkForBlocks: true, facingLocation: face ? V.up(face, 1) : undefined, keepVelocity: false }))) { DODGE.set(p.id, system.currentTick + 10); fx(p.dimension, "burst", V.up(to, 1), "star", 2); if (h) later(2, () => { act(p, "rift_dagger"); strike(p, h, 20, { kb: 0.3, eff: [["weakness", 4, 0]], col: "star" }); fx(p.dimension, "slash", V.up(h.location, 1), "star", 2, { a: 45 }); }); else area(p, to, 2.6, 8, { kb: 0.5, col: "star" }); } } },
  starfall: { cd: 100, col: "star", hit: { bolt: true }, use: (p) => { act(p, "starfall"); const f = look(p); const list = foes(p.dimension, V.add(p.location, V.mul(f, 9)), 13).slice(0, 7); sfx(p.dimension, "beacon.power", p.location, 1.2, 1.5); if (!list.length) for (let i = 1; i <= 5; i++) spike(p, "star", V.add(p.location, V.mul(f, i * 2.6)), "star", 18, { tel: 6 + i * 3, r: 2 }); list.forEach((e, i) => later(i * 2, () => ok(e) && spike(p, "star", e.location, "star", 22, { tel: 8, r: 2.2 }))); for (let i = -2; i <= 2; i++) later(4, () => ok(p) && throwIt(p, "lance", { dir: V.norm(V.turn(p.getViewDirection(), i * 9)), dmg: 13, speed: 2, col: "star" })); } },
};
const key = (id) => (id?.startsWith("rw:") ? id.slice(3) : "");
const ready = new Map();
export function useWeapon(p, id) {
  const w = WEAPONS[id];
  const now = system.currentTick, k = p.id + id;
  if (!w || (ready.get(k) ?? 0) > now) return false;
  ready.set(k, now + w.cd - 2);
  quiet(() => p.startItemCooldown("rw_" + id, w.cd));
  w.use(p);
  wear(p, 2);
  return true;
}
function wear(p, n) { if (p.getGameMode() === GameMode.Creative) return; quiet(() => { const eq = p.getComponent("minecraft:equippable"), s = eq.getEquipment(EquipmentSlot.Mainhand), d = s?.getComponent("minecraft:durability"); if (!d) return; if (d.damage + n >= d.maxDurability) { eq.setEquipment(EquipmentSlot.Mainhand, undefined); p.playSound("random.break"); } else { d.damage += n; eq.setEquipment(EquipmentSlot.Mainhand, s); } }); }
world.afterEvents.itemUse.subscribe((ev) => { const id = key(ev.itemStack?.typeId); if (WEAPONS[id]) try { useWeapon(ev.source, id); } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] weapon " + id + " " + e + e.stack); } });
world.afterEvents.entityHitEntity.subscribe((ev) => {
  const p = ev.damagingEntity;
  if (!ok(p) || p.typeId !== "minecraft:player" || !foe(ev.hitEntity)) return;
  const id = key(p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId), w = WEAPONS[id];
  if (!w) return;
  const e = ev.hitEntity, h = w.hit;
  fx(p.dimension, "slash", V.up(V.add(p.location, V.mul(look(p), 1.4)), 1.1), w.col, 1.3, { a: p.getRotation().y + rnd(-25, 25) });
  if (h.eff) for (const [n, s, a] of h.eff) quiet(() => e.addEffect(n, s * 20, { amplifier: a }));
  if (h.fire) quiet(() => e.setOnFire(h.fire));
  if (h.steal) heal(p, h.steal);
  if (h.kb) { const d = V.sub(e.location, p.location), l = Math.hypot(d.x, d.z) || 1; quiet(() => e.applyKnockback({ x: (d.x / l) * h.kb, z: (d.z / l) * h.kb }, 0.3)); }
  if (h.bolt && Math.random() < 0.3) spike(p, "star", e.location, "star", 8, { tel: 4, r: 1.6 });
});

// ---- dodge: sneak twice (or jump twice) quickly to dash; blows pass through you for a moment
const taps = new Map(), rest = new Map();
export function dodge(p, air = false) {
  const now = system.currentTick;
  if ((rest.get(p.id) ?? 0) > now || !canHit(p) || (!air && !quiet(() => p.isOnGround))) return false;
  let mv = quiet(() => p.inputInfo.getMovementVector()) ?? { x: 0, y: 0 };
  const f = look(p), l = Math.hypot(mv.x, mv.y);
  const d = l < 0.15 ? V.mul(f, air ? 1 : -1) : { x: (f.x * mv.y + f.z * mv.x) / l, y: 0, z: (f.z * mv.y - f.x * mv.x) / l };
  rest.set(p.id, now + 26); DODGE.set(p.id, now + 11);
  quiet(() => p.applyKnockback({ x: d.x * (air ? 1.5 : 2.1), z: d.z * (air ? 1.5 : 2.1) }, air ? 0.3 : 0.16));
  sfx(p.dimension, "mob.phantom.swoop", p.location, 0.5, 1.7); act(p, "roll");
  for (let i = 0; i < 5; i++) later(i + 1, () => fx(p.dimension, "wisp", V.up(p.location, 0.7), "white", 0.7));
  return true;
}
const quick = (p, k, gap) => { const now = system.currentTick, id = p.id + k, was = taps.get(id) ?? -99; taps.set(id, now); if (now - was >= gap) return false; taps.set(id, -99); return true; };
world.afterEvents.playerButtonInput.subscribe((ev) => {
  if (ev.newButtonState !== ButtonState.Pressed) return;
  const p = ev.player;
  if (ev.button === InputButton.Sneak && quick(p, "s", 9)) quiet(() => dodge(p));
  // two quick taps on jump: a dash through the air, easy to reach on a touch screen
  else if (ev.button === InputButton.Jump && quick(p, "j", 8)) later(1, () => { if (!p.isOnGround && !p.isInWater && !p.isGliding && !p.isFlying) dodge(p, true); });
});

// ---- Runeguard set: runes answer when you are hurt
world.afterEvents.entityHurt.subscribe((ev) => {
  const p = ev.hurtEntity;
  if (!ok(p) || p.typeId !== "minecraft:player") return;
  const eq = p.getComponent("minecraft:equippable");
  if (!eq || ![EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet].every((s) => eq.getEquipment(s)?.typeId?.startsWith("rw:runeguard"))) return;
  const h = p.getComponent("minecraft:health"), now = system.currentTick;
  if (h.currentValue > 0 && h.currentValue < h.effectiveMax * 0.35 && (p.rwNova ?? 0) < now) { p.rwNova = now + 900; fx(p.dimension, "ring", V.up(p.location, 0.2), "sonic", 6); sfx(p.dimension, "beacon.activate", p.location, 1, 1.6); quiet(() => p.addEffect("absorption", 300, { amplifier: 2 })); quiet(() => p.addEffect("regeneration", 120, { amplifier: 1 })); area(p, p.location, 6, 8, { kb: 1.6, up: 0.4, col: "sonic" }); }
});
