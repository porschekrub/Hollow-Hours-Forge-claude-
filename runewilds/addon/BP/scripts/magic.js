// One element for each player, chosen once: six spells each, mana, the Grimoire and the Focus.
import { world, system, ItemStack, ItemLockMode } from "@minecraft/server";
import { ActionFormData, MessageFormData } from "@minecraft/server-ui";
import { V, rnd, irnd, pick, clamp, wrap, ok, quiet, later, fx, sfx, shake, near, ground, DODGE, sees } from "./util.js";
import { bolts, mobs, hooks } from "./engine.js";
import { foe, foes, strike, look, push, cone, area, act, heal, spike, row, smash, throwIt, landing } from "./weapons.js";
import { growth, needed, raise, unlearn, STATS, TOP } from "./growth.js";

export const ELEMENTS = ["fire", "water", "wind", "earth", "dark"];
const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const bar = (p, t) => quiet(() => p.onScreenDisplay.setActionBar(t));
const show = async (p, f) => { for (let i = 0; i < 40; i++) { const r = await f.show(p); if (r.cancelationReason !== "UserBusy") return r; await system.waitTicks(10); if (!ok(p)) break; } return { canceled: true }; };
export const element = (p) => { const e = p.getDynamicProperty("rw:el"); return ELEMENTS.includes(e) ? e : undefined; };
/** how hard a spell hits: it grows a little with every level; damage points come on top in growth.js */
const pw = (p) => 1 + (growth(p).l - 1) * 0.025;
/** the place someone looks at, on the ground */
export const aim = (p, far) => { const f = p.getViewDirection(), a = p.getHeadLocation(), e = quiet(() => p.dimension.getEntitiesFromRay(a, f, { maxDistance: far }))?.map((x) => x.entity).find(foe); if (e) return { ...e.location }; const b = quiet(() => p.dimension.getBlockFromRay(a, f, { maxDistance: far, includePassableBlocks: false })), at = b ? V.add(a, V.mul(f, Math.max(0, V.dist(V.add(b.block.location, { x: 0.5, y: 0.5, z: 0.5 }), a) - 0.8))) : V.add(a, V.mul(f, far)); const y = ground(p.dimension, at, 2, 24); return { x: at.x, y: y ?? p.location.y, z: at.z }; };
export const loop = (every, times, f) => { let n = 0; const id = system.runInterval(() => { if (n++ >= times) return system.clearRun(id); try { if (f(n) === false) system.clearRun(id); } catch { system.clearRun(id); } }, every); };
export const pull = (dim, at, r, k, up = 0.12) => { for (const e of foes(dim, at, r)) { if (mobs.get(e.id)?.d.boss) continue; const d = V.sub(at, e.location), l = Math.hypot(d.x, d.z) || 1; if (l > 0.9) quiet(() => e.applyKnockback({ x: (d.x / l) * Math.min(k, l * 0.25), z: (d.z / l) * Math.min(k, l * 0.25) }, up)); } };
export const still = (e, s) => { if (!mobs.get(e.id)?.d.boss) for (const [n, a] of [["slowness", 6], ["weakness", 1]]) quiet(() => e.addEffect(n, s * 20, { amplifier: a, showParticles: false })); else quiet(() => e.addEffect("slowness", s * 10, { amplifier: 1, showParticles: false })); };
export const friends = (p, at, r) => near(p.dimension, at, r).concat([...mobs.values()].filter((m) => m.pet && m.owner === p && ok(m.e) && m.dim === p.dimension && V.dist(m.e.location, at) < r + 2).map((m) => m.e));
export const burst = (p, at, r, col, n = 10) => { for (let i = 0; i < n; i++) fx(p.dimension, "burst", V.add(at, { x: rnd(-r, r), y: rnd(0.2, r * 0.6), z: rnd(-r, r) }), col, rnd(1, 2.2)); };
export const wave = (p, at, r, col) => { fx(p.dimension, "ring", V.up(at, 0.15), col, r); fx(p.dimension, "dust", V.up(at, 0.2), col, r); };

/** lv: level it opens at; mana; cd in ticks */
export const SPELLS = {
  // ---- fire: burns, and burns what stands close together
  firebolt: { el: "fire", lv: 1, mana: 10, cd: 12, f: (p, k) => { act(p, "fire_shot"); throwIt(p, "fire", { dmg: 9 * k, blast: 1.7, fire: 4, speed: 1.6, col: "fire" }); } },
  flame_wave: { el: "fire", lv: 1, mana: 22, cd: 80, f: (p, k) => { act(p, "fire_wave"); sfx(p.dimension, "mob.ghast.fireball", p.location, 1, 0.8); for (const t of [-20, 0, 20]) row(p, "flame", "fire", 7, 8 * k, { turn: t, fire: 5 }); } },
  blazing_step: { el: "fire", lv: 1, mana: 16, cd: 60, f: (p, k) => { act(p, "step"); DODGE.set(p.id, system.currentTick + 10); push(p, 2.9, 0.24); sfx(p.dimension, "mob.blaze.shoot", p.location, 0.8, 1.4); loop(2, 6, () => { const a = { ...p.location }; fx(p.dimension, "trail", V.up(a, 0.8), "fire", 3); spike(p, "flame", a, "fire", 7 * k, { tel: 8, r: 1.5, fire: 4 }); }); } },
  ember_ward: { el: "fire", lv: 5, mana: 28, cd: 320, f: (p, k) => { act(p, "ward"); quiet(() => p.addEffect("fire_resistance", 240, { showParticles: false })); sfx(p.dimension, "mob.blaze.breathe", p.location, 1, 0.8); loop(4, 50, (n) => { const a = p.location; for (let i = 0; i < 4; i++) fx(p.dimension, "trail", V.add(V.up(a, 1 + 0.3 * Math.sin(n * 0.5 + i)), V.mul(V.yaw(n * 26 + i * 90), 2)), "fire", 2.6); if (n % 3 === 0) area(p, a, 2.9, 5 * k, { fire: 3, kb: 0.5, col: "fire" }); }); } },
  meteor: { el: "fire", lv: 10, mana: 45, cd: 260, f: (p, k) => { act(p, "fire_big"); const at = aim(p, 26), from = V.add(at, { x: rnd(-7, 7), y: 20, z: rnd(-7, 7) }); fx(p.dimension, "warn", V.up(at, 0.1), "fire", 5, { t: 1.2 }); sfx(p.dimension, "mob.ghast.charge", at, 1.4, 0.6); loop(1, 24, (n) => { const q = V.add(from, V.mul(V.sub(at, from), n / 24)); fx(p.dimension, "burst", q, "fire", 2.4); fx(p.dimension, "trail", q, "gold", 5); if (n % 2) fx(p.dimension, "cloud", q, "fire", 0.8); if (n === 24) { smash(p, at, 5.5, "fire"); shake(p.dimension, at, 24, 0.7, 0.5); burst(p, at, 4, "fire", 16); area(p, at, 5.5, 30 * k, { up: 0.8, kb: 0.9, fire: 7, col: "fire" }); for (let i = 0; i < 9; i++) spike(p, "flame", V.add(at, V.mul(V.yaw(i * 40), 4)), "fire", 8 * k, { tel: 4, fire: 5 }); } }); } },
  inferno: { el: "fire", lv: 18, mana: 80, cd: 1100, f: (p, k) => { act(p, "fire_big"); const at = { ...p.location }; sfx(p.dimension, "mob.enderdragon.growl", at, 1, 1.5); quiet(() => p.addEffect("resistance", 130, { amplifier: 1, showParticles: false })); loop(8, 15, (n) => { const c = p.location, r = 2.5 + (n % 5) * 2.1, m = Math.round(r * 2.4); for (let i = 0; i < m; i++) spike(p, "flame", V.add(c, V.mul(V.yaw((i * 360) / m + n * 17), r)), "fire", 11 * k, { tel: 5, r: 1.5, fire: 6 }); wave(p, c, r, "fire"); if (n % 3 === 0) sfx(p.dimension, "mob.ghast.fireball", c, 1, 0.6); }); } },
  // ---- water: heals, holds and washes away
  water_lance: { el: "water", lv: 1, mana: 10, cd: 14, f: (p, k) => { act(p, "water_shot"); for (let i = 0; i < 3; i++) later(1 + i * 3, () => ok(p) && throwIt(p, "water", { dmg: 5 * k, speed: 2, eff: [["slowness", 2, 1]], col: "water" })); } },
  tidal_push: { el: "water", lv: 1, mana: 20, cd: 90, f: (p, k) => { act(p, "water_wave"); sfx(p.dimension, "ambient.weather.thunder", p.location, 0.15, 2); sfx(p.dimension, "random.splash", p.location, 1.4, 0.6); const f = look(p), a = { ...p.location }; quiet(() => p.extinguishFire()); loop(2, 8, (n) => { for (let i = -3; i <= 3; i++) { const q = V.add(a, V.mul(V.turn(f, i * 13), n * 1.25)); fx(p.dimension, "burst", V.up(q, 0.8 + 0.5 * Math.cos(i * 0.5)), "water", 2); fx(p.dimension, "trail", V.up(q, 1.5), "white", 2); } }); later(4, () => ok(p) && cone(p, 9, 95, 8 * k, { kb: 2.3, up: 0.45, col: "water", eff: [["slowness", 3, 1]] })); } },
  healing_spring: { el: "water", lv: 1, mana: 30, cd: 400, f: (p) => { act(p, "ward"); const at = { ...p.location }; sfx(p.dimension, "beacon.activate", at, 1, 1.5); loop(10, 16, (n) => { fx(p.dimension, "ring", V.up(at, 0.12), "water", 4.2); fx(p.dimension, "wisp", V.up(at, 0.4), "sonic", 6); for (const q of friends(p, at, 4.2)) { heal(q, 1 + growth(p).l * 0.04); if (n % 2) fx(p.dimension, "wisp", V.up(q.location, 1), "water", 1); quiet(() => q.extinguishFire()); } if (n % 4 === 1) sfx(p.dimension, "bubble.pop", at, 1, 1); }); } },
  bubble_prison: { el: "water", lv: 5, mana: 26, cd: 200, f: (p, k) => { act(p, "water_shot"); const at = aim(p, 18), l = foes(p.dimension, at, 3.4).slice(0, 4); sfx(p.dimension, "bubble.up", at, 1.4, 0.8); fx(p.dimension, "ring", V.up(at, 0.2), "water", 3); for (const e of l) { strike(p, e, 6 * k, { col: "water" }); still(e, 4); if (!mobs.get(e.id)?.d.boss) quiet(() => e.addEffect("levitation", 50, { amplifier: 0, showParticles: false })); loop(5, 15, (n) => { if (!ok(e)) return false; for (let i = 0; i < 4; i++) fx(e.dimension, "trail", V.add(V.up(e.location, 1 + Math.sin(n + i * 1.57) * 0.8), V.mul(V.yaw(n * 40 + i * 90), 1.2)), "water", 2.4); }); } } },
  whirlpool: { el: "water", lv: 10, mana: 42, cd: 300, f: (p, k) => { act(p, "water_big"); const at = aim(p, 22); sfx(p.dimension, "ambient.weather.rain", at, 1, 1); loop(5, 20, (n) => { for (let i = 0; i < 6; i++) { const r = 5.5 - ((n + i) % 6) * 0.8; fx(p.dimension, "trail", V.add(V.up(at, 0.3), V.mul(V.yaw(n * 34 + i * 60), r)), "water", 3.4); } fx(p.dimension, "vortex", V.up(at, 0.1), "water", 5); pull(p.dimension, at, 7, 0.9); if (n % 2 === 0) area(p, at, 3.6, 5 * k, { col: "water", kb: 0, eff: [["slowness", 2, 2]] }); if (n === 20) { spike(p, "water", at, "water", 16 * k, { tel: 2, r: 3.4, up: 0.9 }); } }); } },
  leviathan: { el: "water", lv: 18, mana: 80, cd: 1000, f: (p, k) => { act(p, "water_big"); const f = look(p), a = { ...p.location }; sfx(p.dimension, "mob.elderguardian.curse", a, 0.7, 0.9); sfx(p.dimension, "ambient.weather.thunder", a, 0.4, 1.4); shake(p.dimension, a, 20, 0.5, 1.2); loop(3, 17, (n) => { const side = V.turn(f, 90), c = V.add(V.add(a, V.mul(f, n * 1.7)), V.mul(side, Math.sin(n * 0.75) * 2.6)); spike(p, "water", c, "water", 26 * k, { tel: 2, r: 3, up: 0.95, kb: 0.6, eff: [["slowness", 4, 2]] }); for (let h = 0; h < 4; h++) fx(p.dimension, "burst", V.up(c, 0.5 + h * 1.2), h % 2 ? "white" : "water", 2.6); if (n % 3 === 0) sfx(p.dimension, "random.splash", c, 1.6, 0.5); }); } },
  // ---- wind: fast, never where it was
  gale_blades: { el: "wind", lv: 1, mana: 9, cd: 11, f: (p, k) => { act(p, "wind_shot"); const d = p.getViewDirection(); for (const t of [-7, 0, 7]) throwIt(p, "wind", { dir: V.norm(V.turn(d, t)), dmg: 5 * k, speed: 2.1, kb: 0.5, life: 22, col: "wind" }); sfx(p.dimension, "mob.phantom.flap", p.location, 0.9, 1.5); } },
  updraft: { el: "wind", lv: 1, mana: 18, cd: 90, f: (p, k) => { act(p, "wind_lift"); wave(p, p.location, 4, "wind"); area(p, p.location, 4, 6 * k, { up: 1, kb: 0.3, col: "wind" }); sfx(p.dimension, "wind_charge.burst", p.location, 1, 0.8); push(p, 0.5, 1.15); DODGE.set(p.id, system.currentTick + 8); quiet(() => p.addEffect("slow_falling", 110, { showParticles: false })); loop(2, 14, () => fx(p.dimension, "vortex", p.location, "wind", 1.2)); } },
  wind_step: { el: "wind", lv: 1, mana: 14, cd: 45, f: (p, k) => { act(p, "step"); DODGE.set(p.id, system.currentTick + 10); push(p, 3.7, 0.2); sfx(p.dimension, "mob.phantom.swoop", p.location, 1, 1.5); const hit = new Set(); loop(1, 8, (n) => { fx(p.dimension, "slash", V.up(p.location, 1), "wind", 2, { a: p.getRotation().y + n * 45 }); for (const e of foes(p.dimension, p.location, 2.5)) if (!hit.has(e.id)) { hit.add(e.id); strike(p, e, 9 * k, { kb: 0.4, up: 0.3, col: "wind" }); } }); } },
  cyclone: { el: "wind", lv: 5, mana: 30, cd: 220, f: (p, k) => { act(p, "wind_big"); const f = look(p); let c = V.add(p.location, V.mul(f, 2.5)); sfx(p.dimension, "wind_charge.burst", c, 1, 0.5); loop(3, 30, (n) => { c = V.add(c, V.mul(f, 0.5)); c.y = ground(p.dimension, c, 3, 6) ?? c.y; for (let h = 0; h < 6; h++) fx(p.dimension, "trail", V.add(V.up(c, 0.3 + h * 0.75), V.mul(V.yaw(n * 52 + h * 64), 0.6 + h * 0.34)), h % 2 ? "white" : "wind", 3); fx(p.dimension, "vortex", V.up(c, 0.1), "wind", 2.6); pull(p.dimension, c, 5, 0.8, 0.42); if (n % 3 === 0) area(p, c, 2.9, 5 * k, { kb: 0, up: 0.5, col: "wind" }); if (n % 8 === 0) sfx(p.dimension, "mob.phantom.flap", c, 1, 0.6); }); } },
  feather_veil: { el: "wind", lv: 10, mana: 36, cd: 420, f: (p) => { act(p, "ward"); DODGE.set(p.id, system.currentTick + 70); quiet(() => p.addEffect("jump_boost", 200, { amplifier: 1, showParticles: false })); sfx(p.dimension, "beacon.power", p.location, 0.8, 1.9); loop(3, 24, (n) => { for (let i = 0; i < 5; i++) fx(p.dimension, "trail", V.add(V.up(p.location, 0.4 + (i * 0.4 + n * 0.1) % 2), V.mul(V.yaw(n * 31 + i * 72), 1.1)), i % 2 ? "white" : "wind", 2); }); } },
  storm_eye: { el: "wind", lv: 18, mana: 80, cd: 1000, f: (p, k) => { act(p, "wind_big"); sfx(p.dimension, "ambient.weather.thunder", p.location, 1, 0.8); quiet(() => p.addEffect("slow_falling", 200, { showParticles: false })); loop(6, 24, (n) => { const a = p.location; fx(p.dimension, "ring", V.up(a, 6), "wind", 12); fx(p.dimension, "cloud", V.up(a, 7), "white", 6); const l = foes(p.dimension, a, 14), e = l[irnd(0, l.length - 1)], at = e ? e.location : V.add(a, V.mul(V.yaw(rnd(0, 360)), rnd(3, 11))); let q = V.up(at, 8); for (let h = 0; h < 8; h++) { const z = V.add(V.up(at, 7 - h), { x: rnd(-0.6, 0.6), y: 0, z: rnd(-0.6, 0.6) }); for (let j = 0; j < 3; j++) fx(p.dimension, "trail", V.add(q, V.mul(V.sub(z, q), j / 3)), j ? "white" : "wind", 3.4); q = z; } wave(p, at, 2.4, "wind"); sfx(p.dimension, "ambient.weather.lightning.impact", at, 0.9, 1.3); area(p, at, 2.4, 17 * k, { up: 0.5, kb: 0.4, col: "wind" }); }); } },
  // ---- earth: stands, and makes others fall
  rock_shot: { el: "earth", lv: 1, mana: 11, cd: 16, f: (p, k) => { act(p, "earth_shot"); sfx(p.dimension, "mob.irongolem.throw", p.location, 1, 1.1); throwIt(p, "stone", { dmg: 12 * k, blast: 1.5, kb: 1, speed: 1.5, col: "earth" }); } },
  stone_spikes: { el: "earth", lv: 1, mana: 20, cd: 75, f: (p, k) => { act(p, "earth_stomp"); row(p, "stone", "earth", 10, 10 * k, { up: 0.7 }); for (const t of [-9, 9]) row(p, "stone", "earth", 7, 7 * k, { turn: t, delay: 3 }); } },
  stoneskin: { el: "earth", lv: 1, mana: 24, cd: 360, f: (p) => { act(p, "ward"); const a = growth(p).l; quiet(() => { p.addEffect("resistance", 200, { amplifier: a >= 15 ? 2 : 1, showParticles: false }); p.addEffect("absorption", 300, { amplifier: a >= 10 ? 2 : 1, showParticles: false }); }); sfx(p.dimension, "dig.stone", p.location, 1.4, 0.6); wave(p, p.location, 2.4, "earth"); loop(8, 25, (n) => { for (let i = 0; i < 3; i++) fx(p.dimension, "burst", V.add(V.up(p.location, 0.9), V.mul(V.yaw(n * 24 + i * 120), 0.9)), "earth", 0.5); }); } },
  earthquake: { el: "earth", lv: 5, mana: 30, cd: 200, f: (p, k) => { act(p, "earth_stomp"); later(6, () => { const a = { ...p.location }; shake(p.dimension, a, 18, 0.6, 1); for (let i = 1; i <= 3; i++) later(1 + i * 5, () => { wave(p, a, i * 2.6, "earth"); sfx(p.dimension, "random.explode", a, 0.7, 0.6); for (const e of foes(p.dimension, a, i * 2.6 + 0.6)) if (V.flat(e.location, a) > (i - 1) * 2.6 - 0.8) strike(p, e, 11 * k, { up: 0.6, kb: 0.2, col: "earth", eff: [["slowness", 4, 2]] }); }); }); } },
  bulwark: { el: "earth", lv: 10, mana: 38, cd: 380, f: (p, k) => { act(p, "earth_stomp"); const a = { ...p.location }; sfx(p.dimension, "mob.irongolem.repair", a, 1, 0.5); for (let j = 0; j < 4; j++) later(1 + j * 30, () => { for (let i = 0; i < 12; i++) spike(p, "stone", V.add(a, V.mul(V.yaw(i * 30 + j * 15), 3.4)), "earth", 9 * k, { tel: 3, r: 1.5, kb: 1.3, up: 0.45 }); wave(p, a, 4, "earth"); for (const q of friends(p, a, 3.4)) quiet(() => q.addEffect("resistance", 60, { amplifier: 2, showParticles: false })); }); } },
  titan_fall: { el: "earth", lv: 18, mana: 80, cd: 900, f: (p, k) => { act(p, "earth_big"); push(p, 1.4, 1.5); DODGE.set(p.id, system.currentTick + 45); sfx(p.dimension, "mob.irongolem.throw", p.location, 1.2, 0.5); loop(2, 20, () => fx(p.dimension, "burst", p.location, "earth", 1.4)); later(18, () => quiet(() => p.applyKnockback({ x: 0, z: 0 }, -1.6))); landing(p, (a) => { smash(p, a, 8, "earth"); shake(p.dimension, a, 30, 0.9, 0.7); burst(p, a, 6, "earth", 18); area(p, a, 8, 36 * k, { up: 0.9, kb: 1, col: "earth", eff: [["slowness", 4, 3]] }); for (const r of [3, 6]) for (let i = 0; i < r * 3; i++) spike(p, "stone", V.add(a, V.mul(V.yaw((i * 120) / r), r)), "earth", 10 * k, { tel: 3 + r, r: 1.6 }); }, 70); } },
  // ---- darkness: takes, and hides
  shadow_orb: { el: "dark", lv: 1, mana: 11, cd: 15, f: (p, k) => { act(p, "dark_shot"); const c = foes(p.dimension, V.add(p.location, V.mul(p.getViewDirection(), 9)), 10).sort((a, b) => V.dist(a.location, p.location) - V.dist(b.location, p.location))[0]; throwIt(p, "shadow", { dmg: 9 * k, speed: 1.1, home: c, life: 50, blast: 1.3, eff: [["wither", 3, 0]], col: "dark" }); } },
  grasp: { el: "dark", lv: 1, mana: 22, cd: 110, f: (p, k) => { act(p, "dark_grasp"); const at = aim(p, 16); sfx(p.dimension, "mob.wither.hurt", at, 0.5, 0.6); for (let i = 0; i < 7; i++) spike(p, "shadow", i ? V.add(at, V.mul(V.yaw(i * 60), 2)) : at, "dark", 7 * k, { tel: 5 + i, r: 1.5, up: 0.05, kb: 0 }); later(7, () => { for (const e of foes(p.dimension, at, 3.6)) still(e, 3); }); } },
  shade_step: { el: "dark", lv: 1, mana: 16, cd: 60, f: (p) => { act(p, "step"); const f = p.getViewDirection(), a = { ...p.location }, h = quiet(() => p.dimension.getEntitiesFromRay(p.getHeadLocation(), f, { maxDistance: 18 }))?.map((x) => x.entity).find(foe); let to, face; if (h) { to = V.sub(h.location, V.mul(V.yaw(h.getRotation().y), 1.2 + (mobs.get(h.id)?.d.w ?? 1) / 2)); face = h.location; } else { const r = quiet(() => p.dimension.getBlockFromRay(p.getHeadLocation(), f, { maxDistance: 10, includePassableBlocks: false })); to = V.add(p.location, V.mul(f, r ? Math.max(0, V.dist(r.block.location, p.location) - 1.8) : 9)); } const y = ground(p.dimension, to, 2, 6); if (y !== undefined) to.y = y; burst(p, a, 0.8, "dark", 4); sfx(p.dimension, "mob.endermen.portal", a, 0.8, 0.7); DODGE.set(p.id, system.currentTick + 12); if (quiet(() => p.tryTeleport(to, { checkForBlocks: true, keepVelocity: false, ...(face ? { facingLocation: V.up(face, 1) } : {}) }))) { burst(p, to, 0.8, "dark", 4); quiet(() => p.addEffect("strength", 50, { amplifier: 1, showParticles: false })); } } },
  soul_drain: { el: "dark", lv: 5, mana: 28, cd: 180, f: (p, k) => { act(p, "dark_grasp"); sfx(p.dimension, "mob.wither.shoot", p.location, 0.4, 0.6); loop(6, 10, () => { const c = foes(p.dimension, V.add(p.location, V.mul(look(p), 5)), 7).filter((e) => sees(p.dimension, p.getHeadLocation(), V.up(e.location, 0.8))).slice(0, 3); for (const e of c) { const a = V.up(e.location, 1), b = V.up(p.location, 1.1); for (let i = 0; i < 6; i++) fx(p.dimension, "trail", V.add(a, V.mul(V.sub(b, a), i / 6)), i % 2 ? "red" : "dark", 2); if (strike(p, e, 4 * k, { col: "dark", kb: 0 }) !== false) heal(p, 1); } }); } },
  night_veil: { el: "dark", lv: 10, mana: 36, cd: 440, f: (p) => { act(p, "ward"); burst(p, p.location, 1.2, "dark", 10); fx(p.dimension, "cloud", V.up(p.location, 1), "dark", 3); sfx(p.dimension, "mob.endermen.portal", p.location, 1, 0.5); quiet(() => { p.addEffect("invisibility", 160, { showParticles: false }); p.addEffect("strength", 160, { amplifier: 2, showParticles: false }); }); p.rwVeil = system.currentTick + 160; for (const m of mobs.values()) if (m.tgt === p && !m.d.boss) { m.tgt = undefined; m.gcd = Math.max(m.gcd, 60); } for (const e of foes(p.dimension, p.location, 9)) still(e, 2); } },
  black_sun: { el: "dark", lv: 18, mana: 80, cd: 1100, f: (p, k) => { act(p, "dark_big"); const g = aim(p, 20), at = V.up(g, 3.4); sfx(p.dimension, "mob.wither.spawn", at, 0.5, 0.7); loop(5, 20, (n) => { const s = Math.min(1, n / 5); for (let i = 0; i < 7; i++) fx(p.dimension, "trail", V.add(at, V.mul({ ...V.yaw(n * 41 + i * 51), y: Math.sin(n * 0.7 + i * 2) * 0.6 }, 1.6 * s)), i % 3 ? "dark" : "red", 4); fx(p.dimension, "burst", at, "dark", 3 * s); fx(p.dimension, "vortex", V.up(g, 0.1), "dark", 8); pull(p.dimension, g, 10, 1, 0.16); if (n % 2 === 0) area(p, g, 5, 6 * k, { col: "dark", kb: 0, eff: [["wither", 2, 1]] }); if (n === 20) { smash(p, g, 7, "dark"); burst(p, at, 4, "dark", 20); area(p, g, 7, 30 * k, { up: 0.8, kb: 1.2, col: "dark" }); } }); } },
};
export const spellsOf = (el) => Object.keys(SPELLS).filter((k) => SPELLS[k].el === el);
export const known = (p) => { const el = element(p), l = growth(p).l; return el ? spellsOf(el).filter((k) => SPELLS[k].lv <= l) : []; };
hooks.unlocked = (p, l) => { const el = element(p), k = el && spellsOf(el).find((s) => SPELLS[s].lv === l); return k ? "rw.lv.spell" : "rw.lv.point"; };

// ---- mana and casting
const pool = new Map(), ready = new Map();
export const most = (p) => 100 + (growth(p).l - 1) * 3;
export const mana = (p) => pool.get(p.id) ?? most(p);
const gauge = (p) => { const n = Math.round((mana(p) / most(p)) * 12); return "§b" + "|".repeat(n) + "§8" + "|".repeat(12 - n) + `§r ${Math.floor(mana(p))}`; };
export const wait = (p, id) => Math.max(0, (ready.get(p.id + id) ?? 0) - system.currentTick);
export function cast(p, id) {
  const s = SPELLS[id], el = element(p); if (!s) return false;
  const no = (k, w) => { bar(p, tr(k, w)); quiet(() => p.playSound("note.bass", { pitch: 0.7, volume: 0.6 })); return false; };
  if (!el) { choose(p).catch(() => {}); return false; }
  if (s.el !== el) return no("rw.sp.other");
  if (growth(p).l < s.lv) return no("rw.sp.locked", [String(s.lv)]);
  const w = wait(p, id); if (w > 0) return no("rw.sp.wait", [(w / 20).toFixed(1)]);
  const free = p.getGameMode() === "Creative"; if (!free && mana(p) < s.mana) return no("rw.sp.mana", [String(s.mana), String(Math.floor(mana(p)))]);
  if (!free) pool.set(p.id, mana(p) - s.mana);
  ready.set(p.id + id, system.currentTick + s.cd); quiet(() => p.startItemCooldown("rw_sp_" + id, s.cd));
  s.f(p, pw(p)); bar(p, mix(tr(`item.rw:spell_${id}`), "  ", gauge(p))); return true;
}
const key = (id) => (id?.startsWith("rw:spell_") ? id.slice(9) : undefined);
const sel = (p) => { const k = known(p), s = p.getDynamicProperty("rw:sel"); return k.includes(s) ? s : k[0]; };
world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, t = ev.itemStack?.typeId, id = key(t);
  try {
    if (id) cast(p, id);
    else if (t === "rw:grimoire") act(p, "read"), grimoire(p).catch(() => {});
    else if (t === "rw:focus") {
      const k = known(p); if (!k.length) { choose(p).catch(() => {}); return; }
      if (p.isSneaking) { const n = k[(k.indexOf(sel(p)) + 1) % k.length]; p.setDynamicProperty("rw:sel", n); quiet(() => p.playSound("random.click", { pitch: 1.4, volume: 0.6 })); bar(p, mix("§l", tr(`item.rw:spell_${n}`), "§r  ", gauge(p))); } else cast(p, sel(p));
    }
  } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] spell " + t + " " + e + e.stack); }
});
system.runInterval(() => {
  for (const p of world.getAllPlayers()) quiet(() => {
    const top = most(p), was = mana(p); if (was < top) pool.set(p.id, Math.min(top, was + 2.5 + growth(p).l * 0.03));
    const t = p.getComponent("minecraft:equippable")?.getEquipment("Mainhand")?.typeId; if (t !== "rw:focus" && !key(t)) return;
    const id = key(t) ?? sel(p); if (id && (was < top || system.currentTick % 40 < 10)) { const w = wait(p, id); bar(p, mix(tr(`item.rw:spell_${id}`), w > 0 ? `  §7${(w / 20).toFixed(1)}s§r  ` : "  ", gauge(p))); }
  });
}, 10);
world.afterEvents.playerLeave.subscribe((ev) => pool.delete(ev.playerId));
// under the Night Veil creatures look through you until you strike
hooks.hidden = (p) => (p.rwVeil ?? 0) > system.currentTick;
world.afterEvents.entityHitEntity.subscribe((ev) => { const p = ev.damagingEntity; if (ok(p) && p.rwVeil) { p.rwVeil = 0; quiet(() => p.removeEffect("invisibility")); } });

// ---- choosing
const open = new Set();
export async function choose(p) {
  if (!ok(p) || element(p) || open.has(p.id)) return; open.add(p.id);
  try {
    for (;;) {
      const f = new ActionFormData().title(tr("rw.el.title")).body(tr("rw.el.body")); for (const e of ELEMENTS) f.button(mix(tr(`rw.el.${e}`), "\n", tr(`rw.el.${e}.short`)), `textures/items/rw/el_${e}`);
      const r = await show(p, f); if (r.canceled) { if (ok(p)) bar(p, tr("rw.el.later")); return; }
      const e = ELEMENTS[r.selection], m = new MessageFormData().title(tr(`rw.el.${e}`)).body(mix(tr(`rw.el.${e}.long`), "\n\n", tr("rw.el.sure"))).button1(tr("rw.el.yes")).button2(tr("rw.back")), a = await show(p, m);
      if (a.canceled || a.selection !== 0) { if (!ok(p)) return; continue; }
      attune(p, e); return;
    }
  } finally { open.delete(p.id); }
}
export function attune(p, e) {
  if (!ELEMENTS.includes(e)) return; p.setDynamicProperty("rw:el", e); give(p, "rw:focus"); p.setDynamicProperty("rw:sel", spellsOf(e)[0]);
  quiet(() => p.onScreenDisplay.setTitle(tr(`rw.el.${e}`), { subtitle: tr("rw.el.done"), fadeInDuration: 8, stayDuration: 70, fadeOutDuration: 20 }));
  sfx(p.dimension, "random.totem", p.location, 0.7, 1.2); for (let i = 0; i < 20; i++) later(i * 2, () => { if (ok(p)) { fx(p.dimension, "trail", V.add(V.up(p.location, i * 0.12), V.mul(V.yaw(i * 50), 1.4)), e, 4); if (i % 5 === 0) fx(p.dimension, "ring", V.up(p.location, 0.2), e, 3); } });
  p.sendMessage(tr("rw.el.howto"));
}
const has = (p, id) => { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === id) return true; return false; };
export function give(p, id) { if (has(p, id)) return true; const it = new ItemStack(id, 1); if (id !== "rw:grimoire") it.keepOnDeath = true; const left = p.getComponent("minecraft:inventory").container.addItem(it); if (left) { bar(p, tr("rw.sp.full")); return false; } return true; }
world.afterEvents.playerSpawn.subscribe((ev) => later(ev.initialSpawn ? 70 : 20, () => {
  const p = ev.player; if (!ok(p) || globalThis.RW_NOPICK) return;
  if (!p.getDynamicProperty("rw:grim")) { if (give(p, "rw:grimoire")) p.setDynamicProperty("rw:grim", true); }
  if (!element(p)) choose(p).catch(() => {});
}));

// ---- the Grimoire: who you are, your spells and your points
export async function grimoire(p) {
  const el = element(p); if (!el) return choose(p);
  const g = growth(p), f = new ActionFormData().title(tr("item.rw:grimoire")).body(mix(tr("rw.g.head", [String(g.l), String(Math.round(g.x)), g.l >= TOP ? "-" : String(needed(g)), String(g.pt)]), "\n", tr(`rw.el.${el}`), "  ", gauge(p)));
  f.button(tr("rw.g.stats", [String(g.pt)]), "textures/items/rw/wild_heart").button(tr("rw.g.spells"), `textures/items/rw/el_${el}`).button(tr("rw.g.focus"), "textures/items/rw/focus").button(tr("rw.g.help"), "textures/items/rw/journal");
  const r = await show(p, f); if (r.canceled) return;
  if (r.selection === 0) return stats(p); if (r.selection === 1) return book(p); if (r.selection === 2) { give(p, "rw:focus"); return; }
  const h = await show(p, new ActionFormData().title(tr("rw.g.help")).body(tr("rw.g.guide")).button(tr("rw.back"))); if (!h.canceled) return grimoire(p);
}
async function stats(p) {
  const g = growth(p), f = new ActionFormData().title(tr("rw.g.title_stats")).body(mix(tr("rw.g.points", [String(g.pt)]), "\n\n", tr("rw.g.now", [String(g.speed * 20), String(g.damage * 5), String(g.health * 2)])));
  for (const [k, ic] of [["speed", "el_wind"], ["damage", "starfall"], ["health", "wild_heart"]]) f.button(tr(`rw.g.${k}`, [String(g[k]), String(STATS[k][0]), String(STATS[k][1])]), `textures/items/rw/${ic}`);
  f.button(tr("rw.g.reset")).button(tr("rw.back"));
  const r = await show(p, f); if (r.canceled) return; if (r.selection === 4) return grimoire(p);
  if (r.selection === 3) { const a = await show(p, new MessageFormData().title(tr("rw.g.reset")).body(tr("rw.g.reset_sure")).button1(tr("rw.g.reset_yes")).button2(tr("rw.back"))); if (!a.canceled && a.selection === 0 && !unlearn(p)) bar(p, tr("rw.g.poor")); return stats(p); }
  if (!raise(p, ["speed", "damage", "health"][r.selection])) bar(p, tr("rw.g.cannot")); return stats(p);
}
async function book(p) {
  const el = element(p), l = growth(p).l, ids = spellsOf(el), f = new ActionFormData().title(tr("rw.g.spells")).body(tr("rw.g.spells_body"));
  for (const k of ids) f.button(SPELLS[k].lv <= l ? mix(tr(`item.rw:spell_${k}`), "\n", tr("rw.sp.cost", [String(SPELLS[k].mana), String(Math.round(SPELLS[k].cd / 20 * 10) / 10)])) : mix("§8", tr(`item.rw:spell_${k}`), "§r\n", tr("rw.sp.at", [String(SPELLS[k].lv)])), `textures/items/rw/spell_${k}`);
  f.button(tr("rw.g.all")).button(tr("rw.back"));
  const r = await show(p, f); if (r.canceled) return; if (r.selection === ids.length + 1) return grimoire(p);
  if (r.selection === ids.length) { for (const k of known(p)) if (!give(p, "rw:spell_" + k)) break; return; }
  const k = ids[r.selection], s = SPELLS[k], q = new ActionFormData().title(tr(`item.rw:spell_${k}`)).body(tr(`rw.sp.${k}`)); if (s.lv <= l) q.button(tr("rw.g.take")).button(tr("rw.g.set")); q.button(tr("rw.back"));
  const a = await show(p, q); if (a.canceled) return; if (s.lv <= l && a.selection === 0) { give(p, "rw:spell_" + k); return; } if (s.lv <= l && a.selection === 1) { p.setDynamicProperty("rw:sel", k); give(p, "rw:focus"); return; } return book(p);
}
