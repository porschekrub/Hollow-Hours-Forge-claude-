// What makes a boss a boss: several health bars, and a storm over the whole arena each time one breaks; a stagger for whoever presses hard;
// and answers to running away, hiding, greed and eating in its face.
import { world, system } from "@minecraft/server";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx, shake, near, canHit, hurt, ground, onDodge } from "./util.js";
import { mobs, hooks, start, stop, die, voice, pos, eye, facing, ring, quake, lead, shoot, hazard, line, foes, blink, reach, pets } from "./engine.js";

const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const health = (m) => m.e.getComponent("minecraft:health");
const bar = (p, k) => quiet(() => p.onScreenDisplay.setActionBar(tr(k)));
const POISON = [["poison", 3, 0]], SLOW = [["slowness", 3, 1]], WITHER = [["wither", 3, 0]];
/** what each one strikes with: the mark on the ground, and what it throws */
const ART = {
  eldroot: ["root", "thorn", { eff: POISON }], skarn: ["ice", "ice", { eff: SLOW }], khepra: ["sun", "needle", { fire: 3 }], umbrath: ["crystal", "void", { eff: WITHER }], ignarok: ["flame", "fire", { fire: 4 }], astraeon: ["star", "star", {}],
  hrimvald: ["ice", "ice", { eff: SLOW }], terravok: ["stone", "rock", {}], pelagyr: ["water", "water", { eff: SLOW, col: "water" }], nyxoth: ["shadow", "void", { eff: WITHER }],
  silkhara: ["root", "thorn", { eff: POISON }], morvane: ["water", "water", { eff: SLOW, col: "water" }], brasshorn: ["sun", "disc", { fire: 3, col: "gold" }], nocthar: ["shadow", "shadow", { eff: WITHER }],
  vythra: ["root", "venom", { eff: POISON }], ossuron: ["crystal", "sonic", { eff: WITHER, col: "sonic" }], tempesta: ["star", "star", { col: "frost" }], aurelwyn: ["sun", "lance", { col: "gold" }],
};
const spin = (m, deg, r) => V.add(m.channel.at, V.mul(V.yaw(deg), r));
/** storms. Each is called every tick with t from 1; len is how long it lasts */
const STORM = {
  /** rings run outward, each with one gap a little further round than the last */
  rings: { len: 104, f: (m, t, [k, , o]) => { if (t % 15 !== 1) return; const j = Math.floor(t / 15); if (j > 5) return; const r = 3 + j * 2.5, n = Math.round(r * 2), g = m.channel.a + j * 42; for (let i = 0; i < n; i++) { const a = (i * 360) / n; if (Math.abs(((((a - g + 180) % 360) + 360) % 360) - 180) < 32) continue; hazard(m, k, spin(m, a, r), { tel: 20, r: 1.35, dmg: 0.75, ...o }); } } },
  /** a cage closes around whoever it looks at; the door stays on one side */
  cage: { len: 96, f: (m, t, [k, , o]) => { if (t % 17 !== 1 || t > 70) return; const j = Math.floor(t / 17), T = m.channel; for (const p of foes(m, pos(m), 30).slice(0, 3)) { T.hold ??= new Map(); if (!T.hold.has(p.id)) T.hold.set(p.id, [{ ...p.location }, rnd(0, 360)]); const [c, door] = T.hold.get(p.id), r = 8 - j * 1.75, n = Math.max(5, Math.round(r * 2.1)); for (let i = 0; i < n; i++) { const a = (i * 360) / n; if (Math.abs(((((a - door + 180) % 360) + 360) % 360) - 180) < 30 + j * 6) continue; hazard(m, k, V.add(c, V.mul(V.yaw(a), r)), { tel: 17, r: 1.3, dmg: 0.75, ...o }); } } } },
  /** the whole floor is about to go; three pools of light are safe */
  light: { len: 100, f: (m, t, [, , o]) => {
    const T = m.channel; if (t === 1) { T.safe = []; const a0 = rnd(0, 360); for (let i = 0; i < 3; i++) for (let d = 9; d > 3; d -= 2) { const q = spin(m, a0 + i * 120, d), y = ground(m.dim, q, 4, 6); if (y !== undefined) { T.safe.push({ x: q.x, y, z: q.z }); break; } } if (!T.safe.length) T.safe.push({ ...T.at }); for (const p of near(m.dim, pos(m), 30)) bar(p, "rw.storm.light"); }
    if (t < 80 && t % 6 === 1) { for (const s of T.safe) { fx(m.dim, "ring", V.up(s, 0.15), "gold", 2.6); for (let i = 0; i < 3; i++) fx(m.dim, "wisp", V.up(s, rnd(0, 5)), "gold", 2); } if (t % 18 === 1) { fx(m.dim, "warn", V.up(T.at, 0.1), "red", 18, { t: 0.9 }); sfx(m.dim, "beacon.power", T.at, 1, 0.5 + t / 100); } }
    if (t === 82) { quake(m, T.at, 14); for (let i = 0; i < 26; i++) { const q = spin(m, rnd(0, 360), rnd(2, 17)); if (T.safe.every((s) => V.flat(s, q) > 3)) fx(m.dim, "burst", V.up(q, 0.6), o.col ?? m.d.realm, 2.6); } for (const p of foes(m, T.at, 22)) if (T.safe.every((s) => V.flat(s, p.location) > 2.9)) hurt(m.e, p, 1.5 * m.d.dmg, { ...o, up: 0.6, kb: 0.4, dir: V.sub(p.location, T.at) }); }
  } },
  /** arms of strikes that turn around it: walk with them */
  spiral: { len: 110, f: (m, t, [k, , o]) => { if (t % 8 !== 1 || t > 92) return; const arms = m.phase > 1 ? 3 : 2, T = m.channel; for (let a = 0; a < arms; a++) for (let i = 0; i < 5; i++) hazard(m, k, spin(m, T.a + (a * 360) / arms + t * 1.5 * T.way - i * 4 * T.way, 3 + i * 2.5), { tel: 15, r: 1.3, dmg: 0.7, ...o }); } },
  /** strikes that follow your steps */
  rain: { len: 92, f: (m, t, [k, , o]) => { if (t % 7 !== 1 || t > 80) return; for (const p of foes(m, pos(m), 30).slice(0, 4)) hazard(m, k, t % 21 === 1 ? V.add(p.location, { x: rnd(-4, 4), y: 0, z: rnd(-4, 4) }) : lead(p, 15), { tel: 18, r: 1.7, dmg: 0.7, ...o }); } },
  /** four lines at once, turned a little every time */
  cross: { len: 100, f: (m, t, [k, , o]) => { if (t % 26 !== 1 || t > 80) return; for (let i = 0; i < 4; i++) line(m, k, V.yaw(m.channel.a + i * 90 + Math.floor(t / 26) * 32), 9, { from: m.channel.at, step: 1.9, tel: 14, r: 1.35, dmg: 0.75, ...o }); } },
  /** rings of bolts at knee height, one in two straight at you: step into the gap, or jump */
  volleys: { len: 92, f: (m, t, [k, b, o]) => { if (t % 13 !== 1 || t > 80) return; for (const p of foes(m, pos(m), m.d.w * 0.72 + 1.8)) hazard(m, k, p.location, { tel: 12, r: 1.5, dmg: 0.7, ...o }); const n = 14, who = near(m.dim, pos(m), 30)[0], off = (who ? V.toYaw(V.sub(who.location, pos(m))) : m.channel.a) + (t % 26 === 1 ? 0 : 180 / n), y = ground(m.dim, pos(m), 2, 8) ?? pos(m).y; const w = who ? V.sub(who.location, pos(m)) : { x: 0, y: 0, z: 1 }, far = Math.hypot(w.x, w.z) || 1, to = { x: w.x / far, z: w.z / far }, tilt = who ? Math.max(-0.5, Math.min(0.5, (who.location.y - y) / Math.max(1, far - m.d.w * 0.72 - 0.6))) : 0; /* uphill and downhill too */ for (let i = 0; i < n; i++) { const d = V.yaw(off + (i * 360) / n); shoot(m, b, { from: V.add({ ...pos(m), y: y + 0.9 }, V.mul(d, m.d.w * 0.72 + 0.6)), dir: { x: d.x, y: who && d.x * to.x + d.z * to.z > 0.7 ? tilt : 0.01, z: d.z }, speed: 0.6, dmg: 0.55, life: 34, ...o }); } } },
};
/** which storm comes at which broken bar. Two names run together */
const PLAN = {
  eldroot: [["cage"], ["rings", "rain"]], skarn: [["light"], ["spiral", "rain"]], khepra: [["rings"], ["cross", "rain"]], umbrath: [["volleys"], ["light"], ["spiral", "volleys"]], ignarok: [["cross"], ["light"], ["spiral", "rain"]], astraeon: [["volleys"], ["spiral"], ["light", "volleys"], ["rings", "rain"]],
  hrimvald: [["rings"], ["light"], ["spiral", "rain"]], terravok: [["cross"], ["rain", "rings"], ["cage", "light"]], pelagyr: [["volleys"], ["rings"], ["spiral", "light"]], nyxoth: [["cage"], ["volleys"], ["light", "rain"], ["spiral", "rings"]],
  silkhara: [["cage"], ["volleys", "rain"]], morvane: [["cross"], ["light"], ["rings", "rain"]], brasshorn: [["spiral"], ["rings"], ["light", "volleys"]], nocthar: [["volleys"], ["cage", "rain"], ["light", "spiral"]],
  vythra: [["rain"], ["cage", "rings"]], ossuron: [["volleys"], ["cage", "spiral"]], tempesta: [["light"], ["spiral"], ["rain", "volleys"]], aurelwyn: [["volleys"], ["light"], ["rings", "volleys"]],
};

// ---- health bars
/** the last drop of a bar. Is there another one behind it? */
hooks.fatal = (m) => { if (m.pet || m.dead !== undefined || m.fallen || m.channel) return; if (m.bars > 1) crack(m); else { quiet(() => m.e.triggerEvent("rw:dying")); die(m); } };
export function crack(m) {
  if (m.act) stop(m);
  m.leap = m.glide = undefined; m.air = m.run = 0; m.bars--; m.phase = m.most - m.bars; m.poise = 0; m.chain = 0;
  m.d = { ...m.d, dmg: m.base * (1 + 0.13 * m.phase) };
  const h = health(m), plan = PLAN[m.id] ?? [["rain"]], names = plan[Math.min(m.phase, plan.length) - 1], at = { ...pos(m) }; at.y = ground(m.dim, at, 2, 8) ?? at.y;
  quiet(() => { h.resetToMaxValue(); m.e.setDynamicProperty("rw:bars", m.bars); m.e.triggerEvent("rw:bar" + m.bars); m.e.clearVelocity(); m.e.triggerEvent("rw:hold"); m.e.triggerEvent("rw:shield_on"); }); m.shield = true;
  m.channel = { t: 0, at, stay: { ...pos(m) }, a: rnd(0, 360), way: Math.random() < 0.5 ? 1 : -1, names, len: Math.max(...names.map((n) => STORM[n].len)) };
  sfx(m.dim, "random.glass", at, 2, 0.5); sfx(m.dim, "random.totem", at, 0.8, 0.6); voice(m, "big"); fx(m.dim, "burst", V.up(at, m.d.h * 0.6), "white", 5); fx(m.dim, "ring", V.up(at, 0.3), m.d.realm, 11); shake(m.dim, at, 40, 0.6, 0.7); ring(m, at, 5, 0.25, { kb: 1.9, up: 0.5, h: 7 });
  for (const p of near(m.dim, at, 64)) quiet(() => p.onScreenDisplay.setTitle(tr(m.bars > 1 ? "rw.bar.broke" : "rw.bar.last"), { subtitle: tr(`rw.fury.${m.id}`), fadeInDuration: 4, stayDuration: 40, fadeOutDuration: 12 }));
}
hooks.channel = (m) => {
  const c = m.channel, r = m.d.clips.roar, t = ++c.t; m.glide = { t: 2, sp: 0.3, to: () => c.stay };
  if (t === 1 || (t === r[1] + 5 && c.len - t > r[1])) quiet(() => m.e.setProperty("rw:act", r[0])); else if (t === r[1] + 1 || t === r[1] * 2 + 6) quiet(() => m.e.setProperty("rw:act", 0));
  if (t > 22) for (const n of c.names) STORM[n].f(m, t - 22, ART[m.id] ?? ["star", "star", {}]);
  if (t % 5 === 0) fx(m.dim, "wisp", V.up(pos(m), rnd(0.4, m.d.h)), m.d.realm, m.d.w * 1.5);
  if (t < c.len + 22) return;
  m.channel = m.glide = undefined; m.shield = false; m.gcd = 12; m.last = system.currentTick; quiet(() => { m.e.setProperty("rw:act", 0); m.e.triggerEvent("rw:free"); m.e.triggerEvent("rw:shield_off"); if (m.phase > 1) m.e.addEffect("speed", 20000000, { amplifier: m.phase - 2, showParticles: false }); });
};

// ---- stagger: a quarter of a bar in quick blows, or a few clean dodges, and it goes down on one knee
const NEED = 0.27;
function press(m, n) {
  if (m.shield || m.channel || m.reeling || m.act === "rise" || !m.d.clips.stun) return;
  m.poise = (m.poise ?? 0) + n; const need = health(m).effectiveMax * (m.need ??= NEED); if (m.poise < need) return;
  m.poise = 0; m.need = Math.min(0.6, m.need * 1.25); if (m.act) stop(m); m.leap = m.glide = undefined; m.air = m.run = 0; m.reeling = true; m.chain = 0;
  start(m, "stun", { tell: false, noface: true, end: (k) => { k.reeling = false; k.gcd = 6; } });
  const a = pos(m); fx(m.dim, "burst", V.up(a, m.d.h * 0.7), "gold", 5); fx(m.dim, "ring", V.up(a, 0.2), "gold", 6); sfx(m.dim, "random.anvil_land", a, 1.2, 0.6); sfx(m.dim, "random.totem", a, 0.5, 1.5);
  for (const p of near(m.dim, a, 40)) bar(p, "rw.stagger");
}
onDodge.fn = (src, p) => { for (const f of hooks.dodge) quiet(() => f(p, src)); const m = mobs.get(quiet(() => src.id)); if (m?.d.boss && !m.pet) press(m, health(m).effectiveMax * 0.045); };

/** every blow it takes */
hooks.struck = (m, ev) => {
  if (!m.d.boss || m.pet || m.dead !== undefined || m.fallen || m.channel) return;
  const h = health(m), now = system.currentTick, s = ev.damageSource.damagingEntity;
  if (m.reeling) { const more = ev.damage * 0.5; if (h.currentValue > more + 1) quiet(() => h.setCurrentValue(h.currentValue - more)); fx(m.dim, "glint", V.up(pos(m), m.d.h * rnd(0.3, 0.8)), "gold", 1.6); return; }
  press(m, ev.damage);
  m.took = (m.took ?? []).filter((x) => x[0] > now - 34); m.took.push([now, ev.damage]);
  const sum = m.took.reduce((a, x) => a + x[1], 0);
  if (m.reeling || m.act || sum < h.effectiveMax * 0.09) return;
  // greed: it does not wait its turn, and now and then it throws off whoever clings to it
  m.gcd = Math.min(m.gcd, 2);
  if (m.phase > 0 && (m.shove ?? 0) < now && ok(s) && V.flat(s.location, pos(m)) < m.d.w / 2 + 3) { m.shove = now + 260; m.took = []; const a = pos(m); fx(m.dim, "warn", V.up(a, 0.1), "red", 5, { t: 0.5 }); later(10, () => { if (!ok(m.e) || m.dead !== undefined || m.reeling) return; const b = pos(m); fx(m.dim, "ring", V.up(b, 0.3), m.d.realm, 5); sfx(m.dim, "random.explode", b, 0.8, 1.2); ring(m, b, 5, 0.45, { kb: 1.9, up: 0.5, h: 6 }); }); }
};
// it notices when it lands a blow
world.afterEvents.entityHurt.subscribe((ev) => { const m = mobs.get(quiet(() => ev.damageSource.damagingEntity?.id)); if (m?.d.boss) m.last = system.currentTick; });
// eating or drinking in front of it is an invitation
world.afterEvents.itemStartUse.subscribe((ev) => { const it = ev.itemStack; if (!it || !(quiet(() => it.getComponent("minecraft:food")) || /potion/.test(it.typeId))) return; for (const m of mobs.values()) if (m.d.boss && !m.pet && m.phase > 0 && m.tgt?.id === ev.source.id && !m.act && !m.channel && Math.random() < 0.65) m.gcd = 0; });

/** it comes to you: from too far, from a tower, from behind a wall */
function hunt(m) {
  const t = m.tgt, now = system.currentTick; if (!ok(t) || !canHit(t) || m.act || m.channel || m.asleep) return;
  const a = pos(m), d = V.flat(t.location, a), dy = Math.abs(t.location.y - a.y), idle = now - Math.max(m.last ?? 0, m.came ?? (m.came = now)); m.last ??= now;
  m.away = d > 18 || dy > m.d.h + 2 ? (m.away ?? 0) + 1 : 0;
  if (m.away < 4 && idle < 260) return; m.away = 0; m.last = now - 120;
  if (blink(m, m.d.w / 2 + 2.2, Math.random() < 0.5)) { m.gcd = 9; return; }
  const [k, b, o] = ART[m.id] ?? ["star", "star", {}]; voice(m, "big"); for (let i = 0; i < 5; i++) later(i * 5, () => ok(m.e) && ok(t) && m.dead === undefined && shoot(m, b, { speed: 1.5, spread: i ? 0.05 : 0, dmg: 0.6, blast: 1.6, home: t, ...o })); hazard(m, k, t.location, { tel: 24, r: 2, dmg: 0.9, up: 0.9, ...o });
}
system.runInterval(() => {
  for (const m of mobs.values()) if (m.d.boss && !m.pet && m.dead === undefined && !m.fallen && ok(m.e)) quiet(() => {
    const at = pos(m), who = near(m.dim, at, 48).filter(canHit); m.poise = Math.max(0, (m.poise ?? 0) - health(m).effectiveMax * 0.008);
    if (!near(m.dim, at, 72).length) { if (++m.lonely === 45 && !m.channel) health(m).resetToMaxValue(); return; } m.lonely = 0; // left alone it mends the bar it is on, never a broken one
    if (who.length > 1) m.e.addEffect("resistance", 60, { amplifier: Math.min(2, who.length - 2), showParticles: false }); // it does not fall faster because you brought friends
    hunt(m);
  });
}, 20);
