// The Guild: a board of quests that changes every day, ranks, and a store that sells for marks. Marks come from quests and from nowhere else,
// so everything on its shelves does too.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, MessageFormData } from "@minecraft/server-ui";
import { DATA } from "./data.js";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx } from "./util.js";
import { hooks, mobs } from "./engine.js";
import { REALMS } from "./loot.js";
import { gain, growth, grant } from "./growth.js";
import { give, loop } from "./magic.js";
import { heal } from "./weapons.js";

const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const bar = (p, t) => quiet(() => p.onScreenDisplay.setActionBar(t));
const show = async (p, f) => { for (let i = 0; i < 40; i++) { const r = await f.show(p); if (r.cancelationReason !== "UserBusy") return r; await system.waitTicks(10); if (!ok(p)) break; } return { canceled: true }; };

/** standing needed for each rank */
export const RANKS = [0, 30, 90, 200, 380, 650];
export const rank = (g) => RANKS.reduce((a, n, i) => (g.s >= n ? i : a), 0);
/** id: [marks, rank, most one person can buy] */
export const STORE = { guild_tonic: [6, 0], recall_stone: [10, 0], insight_scroll: [35, 1, 10], guildmaster_boots: [40, 2], guildmaster_helmet: [45, 2], duskfang: [70, 2], guildmaster_leggings: [60, 3], guildmaster_chestplate: [80, 3], oathkeeper: [110, 3], nullstar: [180, 4] };
const ACTIVE = 3, cache = new Map();
/** s standing, m marks, d day of the board, b board, a taken quests, n quests done, x bought */
export function guild(p) {
  let g = cache.get(p.id);
  if (!g) { g = { s: 0, m: 0, d: -1, b: [], a: [], n: 0, x: {} }; try { Object.assign(g, JSON.parse(p.getDynamicProperty("rw:guild") ?? "{}")); } catch { /* a fresh start */ } cache.set(p.id, g); }
  return g;
}
const save = (p) => quiet(() => p.setDynamicProperty("rw:guild", JSON.stringify(guild(p))));
world.afterEvents.playerLeave.subscribe((ev) => cache.delete(ev.playerId));

// ---- quests: { k kind, t what, n how many, h so far, m marks }
const VANILLA = ["zombie", "skeleton", "spider", "creeper"];
const common = () => Object.keys(DATA).filter((id) => !DATA[id].boss && id !== "mimic" && DATA[id].realm !== "none");
const bosses = (r) => Object.keys(DATA).filter((id) => DATA[id].boss && (r > 3 || id !== "astraeon") && (r > 1 || !DATA[id].dragon));
const MAKE = {
  hunt: (r) => { if (r === 0 && Math.random() < 0.5) return { t: pick(VANILLA), n: irnd(6, 10), m: 4 }; const t = pick(common()); return { t, n: DATA[t].hp >= 60 ? irnd(2, 4) : irnd(4, 7), m: 6 }; },
  cull: (r) => ({ t: pick(REALMS), n: 8 + r * 2, m: 7 + r }),
  gather: () => ({ t: pick(REALMS), n: irnd(5, 9), m: 6 }),
  dodge: (r) => ({ t: "", n: 8 + r * 2, m: 6 }),
  elite: (r) => ({ t: "", n: 1 + (r > 2 ? 1 : 0), m: 8 + (r > 2 ? 6 : 0) }),
  rift: () => ({ t: "", n: 1, m: 14 }),
  boss: (r) => { const t = pick(bosses(r)); return { t, n: 1, m: t === "astraeon" ? 45 : DATA[t].dragon ? 30 : 22 }; },
};
export function quest(r, k) { return { k, h: 0, ...MAKE[k](r) }; }
/** six new ones: two easy, two of any kind, and one or two that take a fight worth telling */
export function board(p) {
  const g = guild(p), d = quiet(() => world.getDay()) ?? 0; if (g.d === d && g.b.length) return g.b;
  if (g.d === d && g.took) return g.b;
  const r = rank(g), out = [], add = (k) => { for (let i = 0; i < 6; i++) { const q = quest(r, k); if (![...out, ...g.a].some((o) => o.k === q.k && o.t === q.t)) { out.push(q); return; } } };
  add("hunt"); add("hunt"); add(pick(["cull", "gather"])); add(pick(["dodge", "gather", "cull"])); add(pick(r ? ["elite", "rift", "boss"] : ["elite", "rift"])); if (r) add("boss");
  g.b = out; g.d = d; g.took = 0; save(p); return out;
}
const named = (q) => (q.k === "hunt" ? tr(VANILLA.includes(q.t) ? `entity.${q.t}.name` : `entity.rw:${q.t}.name`) : q.k === "boss" ? tr(`entity.rw:${q.t}.name`) : q.k === "cull" ? tr(`rw.realm.${q.t}`) : q.k === "gather" ? tr(`item.rw:essence_${q.t}`) : "");
const face = (q) => (q.k === "hunt" ? (VANILLA.includes(q.t) ? "textures/items/rw/guild_badge" : `textures/items/rw/egg_${q.t}`) : q.k === "boss" ? `textures/items/rw/egg_${q.t}` : q.k === "cull" ? `textures/items/rw/sigil_${q.t}` : q.k === "gather" ? `textures/items/rw/essence_${q.t}` : `textures/items/rw/${{ dodge: "el_wind", elite: "wild_heart", rift: "rift_horn" }[q.k]}`);
const carried = (p, id) => { const c = p.getComponent("minecraft:inventory").container; let n = 0; for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s?.typeId === id) n += s.amount; } return n; };
const take = (p, id, n) => { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size && n > 0; i++) { const s = c.getItem(i); if (s?.typeId !== id) continue; const k = Math.min(n, s.amount); n -= k; if (s.amount > k) { s.amount -= k; c.setItem(i, s); } else c.setItem(i, undefined); } };
const so = (p, q) => (q.k === "gather" ? Math.min(q.n, carried(p, `rw:essence_${q.t}`)) : q.h);
const done = (p, q) => so(p, q) >= q.n;

/** something happened that a quest may be counting */
export function tally(p, f) {
  if (!ok(p)) return; const g = guild(p); let hit;
  for (const q of g.a) { if (q.h >= q.n || !f(q)) continue; q.h++; hit = q; if (q.h >= q.n) { hit = undefined; later(20, () => { if (!ok(p)) return; quiet(() => p.onScreenDisplay.setTitle(tr("rw.q.ready"), { subtitle: tr("rw.q.ready_sub"), fadeInDuration: 6, stayDuration: 50, fadeOutDuration: 14 })); sfx(p.dimension, "random.levelup", p.location, 0.8, 1.3); fx(p.dimension, "ring", V.up(p.location, 0.2), "gold", 2.6); }); } save(p); }
  if (hit) later(24, () => ok(p) && bar(p, mix("§e", tr(`rw.q.${hit.k}`), " ", named(hit), `  §f${hit.h}/${hit.n}`)));
}
hooks.death.push((m, killer) => {
  if (m.pet) return; const at = quiet(() => m.e.location), who = new Set(); const by = ok(killer) && killer.typeId === "minecraft:player" ? killer : mobs.get(killer?.id)?.owner; if (by) who.add(by);
  if (m.d.boss && at) for (const p of m.dim.getPlayers({ location: at, maxDistance: 64 })) who.add(p);
  for (const p of who) tally(p, (q) => (q.k === "boss" && q.t === m.id) || (!m.d.boss && ((q.k === "hunt" && q.t === m.id) || (q.k === "cull" && q.t === m.d.realm) || (q.k === "elite" && m.elite))));
});
world.afterEvents.entityDie.subscribe((ev) => { const id = quiet(() => ev.deadEntity.typeId), k = ev.damageSource.damagingEntity; if (!id?.startsWith("minecraft:") || !ok(k)) return; const p = k.typeId === "minecraft:player" ? k : mobs.get(k.id)?.owner; if (p) tally(p, (q) => q.k === "hunt" && "minecraft:" + q.t === id); });
hooks.rift.push((p) => tally(p, (q) => q.k === "rift"));
hooks.dodge.push((p) => tally(p, (q) => q.k === "dodge"));

/** hand a finished quest in. Returns false when it is not finished */
export function claim(p, q) {
  const g = guild(p), i = g.a.indexOf(q); if (i < 0 || !done(p, q)) return false;
  if (q.k === "gather") take(p, `rw:essence_${q.t}`, q.n);
  const was = rank(g); g.a.splice(i, 1); g.m += q.m; g.s += q.m; g.n++; save(p);
  sfx(p.dimension, "random.orb", p.location, 1, 0.8); sfx(p.dimension, "random.levelup", p.location, 0.7, 1.1); loop(2, 10, (n) => { if (!ok(p)) return false; fx(p.dimension, "trail", V.add(V.up(p.location, n * 0.2), V.mul(V.yaw(n * 60), 1.1)), "gold", 4); });
  gain(p, q.m * 6); const now = rank(g);
  later(30, () => { if (!ok(p)) return; if (now > was) { quiet(() => p.onScreenDisplay.setTitle(tr(`rw.rank.${now}`), { subtitle: tr("rw.q.rank_up"), fadeInDuration: 6, stayDuration: 60, fadeOutDuration: 18 })); sfx(p.dimension, "random.totem", p.location, 0.6, 1.2); for (let k = 0; k < 4; k++) later(k * 5, () => ok(p) && fx(p.dimension, "ring", V.up(p.location, 0.2 + k * 0.6), "gold", 3.2 - k * 0.6)); } else bar(p, tr("rw.q.paid", [String(q.m), String(g.m)])); });
  return true;
}
/** buy from the store. Returns the word for what stopped it, or nothing */
export function buy(p, id) {
  const g = guild(p), [cost, r, most] = STORE[id]; if (rank(g) < r) return "rw.s.rank"; if (most && (g.x[id] ?? 0) >= most) return "rw.s.enough"; if (g.m < cost) return "rw.s.poor";
  if (p.getComponent("minecraft:inventory").container.emptySlotsCount < 1) return "rw.sp.full";
  p.getComponent("minecraft:inventory").container.addItem(new ItemStack("rw:" + id, 1)); g.m -= cost; if (most) g.x[id] = (g.x[id] ?? 0) + 1; save(p);
  sfx(p.dimension, "random.orb", p.location, 1, 1.4); fx(p.dimension, "burst", V.up(p.location, 1.2), "gold", 2); return undefined;
}

// ---- the badge
const head = (g) => { const r = rank(g), nx = RANKS[r + 1]; return mix("§6", tr(`rw.rank.${r}`), "§r   ", tr("rw.q.marks", [String(g.m)]), "\n", nx ? tr("rw.q.next", [String(g.s), String(nx)]) : tr("rw.q.top"), "\n", tr("rw.q.count", [String(g.n)])); };
const line = (p, q, paid = true) => mix(tr(`rw.q.${q.k}`), " ", named(q), paid ? `  ${so(p, q)}/${q.n}` : `  x${q.n}`, "\n§8", tr("rw.q.pay", [String(q.m)]));
export async function hall(p) {
  const g = guild(p), ready = g.a.filter((q) => done(p, q)).length, f = new ActionFormData().title(tr("rw.q.title")).body(head(g));
  f.button(tr("rw.q.board", [String(board(p).length)]), "textures/items/rw/guild_badge").button(ready ? mix(tr("rw.q.mine", [String(g.a.length), String(ACTIVE)]), "\n§2", tr("rw.q.ready")) : tr("rw.q.mine", [String(g.a.length), String(ACTIVE)]), "textures/items/rw/journal").button(tr("rw.q.store"), "textures/items/rw/duskfang").button(tr("rw.q.help"), "textures/items/rw/grimoire");
  const r = await show(p, f); if (r.canceled) return; if (r.selection === 0) return notices(p); if (r.selection === 1) return mine(p); if (r.selection === 2) return store(p);
  const h = await show(p, new ActionFormData().title(tr("rw.q.help")).body(tr("rw.q.guide")).button(tr("rw.back"))); if (!h.canceled) return hall(p);
}
async function notices(p) {
  const g = guild(p), l = board(p), f = new ActionFormData().title(tr("rw.q.board_title")).body(mix(tr("rw.q.board_body"), "\n", tr("rw.q.mine", [String(g.a.length), String(ACTIVE)]))); for (const q of l) f.button(line(p, q, false), face(q)); f.button(tr("rw.back"));
  const r = await show(p, f); if (r.canceled) return; const q = l[r.selection]; if (!q) return hall(p);
  const a = await show(p, new MessageFormData().title(tr("rw.q.title")).body(mix(line(p, q, false), "§r\n\n", tr(`rw.q.${q.k}.long`))).button1(tr("rw.q.take")).button2(tr("rw.back"))); if (a.canceled) return;
  if (a.selection === 0) { if (g.a.length >= ACTIVE) { bar(p, tr("rw.q.full")); return mine(p); } const i = g.b.indexOf(q); if (i >= 0) { g.b.splice(i, 1); g.took = 1; g.a.push(q); save(p); sfx(p.dimension, "item.book.page_turn", p.location, 1.2, 1); } }
  return notices(p);
}
async function mine(p) {
  const g = guild(p), l = [...g.a], f = new ActionFormData().title(tr("rw.q.mine_title")).body(l.length ? tr("rw.q.mine_body") : tr("rw.q.none")); for (const q of l) f.button(done(p, q) ? mix(line(p, q), "  §2", tr("rw.q.ready")) : line(p, q), face(q)); f.button(tr("rw.back"));
  const r = await show(p, f); if (r.canceled) return; const q = l[r.selection]; if (!q) return hall(p); if (done(p, q)) { claim(p, q); return; }
  const a = await show(p, new MessageFormData().title(tr("rw.q.title")).body(mix(line(p, q), "§r\n\n", tr(`rw.q.${q.k}.long`))).button1(tr("rw.back")).button2(tr("rw.q.drop"))); if (a.canceled) return; if (a.selection === 1) { const i = g.a.indexOf(q); if (i >= 0) g.a.splice(i, 1); save(p); } return mine(p);
}
async function store(p) {
  const g = guild(p), ids = Object.keys(STORE), f = new ActionFormData().title(tr("rw.q.store")).body(mix(tr("rw.q.marks", [String(g.m)]), "\n", tr("rw.q.store_body"))); for (const id of ids) { const [c, r] = STORE[id], open = rank(g) >= r; f.button(mix(open ? "" : "§8", tr(`item.rw:${id}`), "§r\n", open ? tr("rw.s.cost", [String(c)]) : mixed(r)), `textures/items/rw/${id}`); } f.button(tr("rw.back"));
  const a = await show(p, f); if (a.canceled) return; const id = ids[a.selection]; if (!id) return hall(p);
  const s = await show(p, new MessageFormData().title(tr(`item.rw:${id}`)).body(mix(tr(`rw.s.${id.startsWith("guildmaster") ? "guildmaster" : id}`), "\n\n", tr("rw.s.cost", [String(STORE[id][0])]), "\n", tr("rw.q.marks", [String(g.m)]))).button1(tr("rw.s.buy")).button2(tr("rw.back"))); if (s.canceled) return;
  if (s.selection === 0) { const no = buy(p, id); if (no) bar(p, tr(no)); } return store(p);
}
const mixed = (r) => mix("§8", tr(`rw.rank.${r}`));
hooks.guild = (p) => hall(p).catch(() => {});

const spend = (p, id) => { if (p.getGameMode() === "Creative") return; const c = p.getComponent("minecraft:inventory").container, s = c.getItem(p.selectedSlotIndex); if (s?.typeId !== id) return; if (s.amount > 1) { s.amount--; c.setItem(p.selectedSlotIndex, s); } else c.setItem(p.selectedSlotIndex, undefined); };
const going = new Set();
/** home, if nothing hits you for three seconds */
function recall(p) {
  if (going.has(p.id)) return; going.add(p.id); const at = { ...p.location }, hp = p.getComponent("minecraft:health").currentValue; sfx(p.dimension, "portal.trigger", at, 0.3, 1.6);
  loop(4, 15, (n) => {
    if (!ok(p)) { going.delete(p.id); return false; } if (V.dist(p.location, at) > 1.6 || p.getComponent("minecraft:health").currentValue < hp - 0.5) { going.delete(p.id); bar(p, tr("rw.s.broken")); return false; }
    for (let i = 0; i < 4; i++) fx(p.dimension, "trail", V.add(V.up(at, n * 0.14), V.mul(V.yaw(n * 34 + i * 90), 1.3)), i % 2 ? "gold" : "sonic", 3); fx(p.dimension, "ring", V.up(at, 0.15), "gold", 2.4 - n * 0.1);
    if (n === 15) { going.delete(p.id); const s = quiet(() => p.getSpawnPoint()), w = world.getDefaultSpawnLocation(), dim = s?.dimension ?? world.getDimension("overworld"); const to = s ? { x: s.x + 0.5, y: s.y + 0.6, z: s.z + 0.5 } : { x: w.x + 0.5, y: w.y > 300 ? 200 : w.y, z: w.z + 0.5 }; if (!s && w.y > 300) quiet(() => p.addEffect("slow_falling", 600, { showParticles: false })); if (quiet(() => { p.teleport(to, { dimension: dim }); return true; })) { spend(p, "rw:recall_stone"); later(3, () => { if (ok(p)) { fx(p.dimension, "burst", V.up(p.location, 1), "gold", 2.4); sfx(p.dimension, "mob.endermen.portal", p.location, 1, 1.2); } }); } }
  });
}
world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId; if (!ok(p)) return;
  if (id === "rw:guild_badge") hall(p).catch(() => {});
  else if (id === "rw:guild_tonic") { spend(p, id); heal(p, 200); quiet(() => { p.addEffect("regeneration", 200, { amplifier: 1 }); p.addEffect("absorption", 1200, { amplifier: 1 }); p.addEffect("saturation", 20); }); fx(p.dimension, "vortex", V.up(p.location, 0.1), "gold", 1.6); sfx(p.dimension, "random.drink", p.location, 1, 1); }
  else if (id === "rw:recall_stone") recall(p);
  else if (id === "rw:insight_scroll") { spend(p, id); grant(p); bar(p, tr("rw.s.insight")); sfx(p.dimension, "random.levelup", p.location, 1, 1.4); fx(p.dimension, "ring", V.up(p.location, 0.3), "star", 2.6); }
});
world.afterEvents.playerSpawn.subscribe((ev) => later(ev.initialSpawn ? 90 : 25, () => { const p = ev.player; if (!ok(p) || globalThis.RW_NOPICK || p.getDynamicProperty("rw:badge")) return; if (give(p, "rw:guild_badge")) { p.setDynamicProperty("rw:badge", true); p.sendMessage(tr("rw.q.welcome")); } }));
