// Places to find: one sanctum per big cell of the map (altar, guards, treasure, a mimic) and small shrines between them.
// Where they stand is decided by a hash of the world seed-free cell, so nothing is stored but "already built".
import { world, system, BlockVolume, BlockPermutation, ItemStack } from "@minecraft/server";
import { DATA } from "./data.js";
import { MOBS_OF } from "./realms.js";
import { V, rnd, irnd, pick, clamp, ok, quiet, later, fx, sfx, near, shake, canHit } from "./util.js";
import { mobs, hooks, adopt, crown, start, pos } from "./engine.js";
import { putToSleep } from "./moves.js";
import { KINDS, SANCTA, shrineAt, LIFT } from "./sites.js";
import { REALMS, BOSS_OF, treasure, fill, book } from "./loot.js";

export const CELL = 288, MINI = 136;
const hash = (a, b, s) => { let h = (Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(s, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
let salt = 7;
world.afterEvents.worldLoad.subscribe(() => { salt = world.getDynamicProperty("rw:salt") ?? 0; if (!salt) { salt = irnd(10, 9e5); world.setDynamicProperty("rw:salt", salt); } });
/** how many of the cells of each grid hold something */
const RARE = { sanctum: 0.34, shrine: 0.3, place: 0.5, boss: 0.28 }, BOSSY = new Set(["den", "arena", "isle", "boneyard", "stormgate", "roost"]);
const flag = (k, v) => (v === undefined ? world.getDynamicProperty(k) : world.setDynamicProperty(k, v));
export function sanctum(cx, cz) {
  const key = `rw:s${cx},${cz}`, moved = quiet(() => flag(key)), r = REALMS[Math.floor(hash(cx, cz, salt) * 5)];
  if (moved === undefined && hash(cx, cz, salt + 21) > RARE.sanctum) return; // most cells stay empty; whatever a world has built already stays where it is
  const s = { key, cx, cz, realm: r, x: Math.round((cx + 0.2 + hash(cx, cz, salt + 1) * 0.6) * CELL), z: Math.round((cz + 0.2 + hash(cx, cz, salt + 2) * 0.6) * CELL), done: false };
  if (typeof moved === "string") { const [x, y, z] = moved.split(",").map(Number); Object.assign(s, { x, y, z, done: true }); }
  return s;
}
export function shrine(cx, cz) {
  const h = hash(cx, cz, salt + 5); if (h > 0.6) return;
  const key = `rw:m${cx},${cz}`, v = quiet(() => flag(key)); if (v === undefined && h > RARE.shrine) return;
  return { key, cx, cz, realm: REALMS[Math.floor(hash(cx, cz, salt + 6) * 5)], x: Math.round((cx + 0.15 + hash(cx, cz, salt + 7) * 0.7) * MINI), z: Math.round((cz + 0.15 + hash(cx, cz, salt + 8) * 0.7) * MINI), done: v !== undefined, mini: true };
}
// bigger places, one in most cells of their own grid
export const SITE = 216, ORDER = ["castle", "den", "arena", "isle", "nest", "titan", "airship", "boneyard", "mushrooms", "stormgate", "wizard", "roost", "windmill", "graveyard", "castle", "isle"];
const FIRST = ["castle", "wizard", "arena", "graveyard", "nest", "titan", "airship", "windmill", "mushrooms", "castle"], wrap = (a, n) => ((a % n) + n) % n;
export function site(cx, cz) {
  const h = hash(cx, cz, salt + 15); if (h > 0.85) return;
  const key = `rw:p${cx},${cz}`, v = quiet(() => flag(key)); let at, kind;
  if (typeof v === "string") { at = v.split(","); kind = at[3] ?? FIRST[(Math.floor(hash(Math.floor(cx / 3), Math.floor(cz / 3), salt + 16) * 10) + wrap(cx, 3) * 3 + wrap(cz, 3)) % 10]; } // a place from before 1.2 did not write down what it was
  else kind = ORDER[(Math.floor(hash(Math.floor(cx / 4), Math.floor(cz / 4), salt + 16) * 16) + wrap(cx, 4) * 5 + wrap(cz, 4) * 4 + (wrap(cx, 4) >> 1)) % 16];
  if (!at && h > (BOSSY.has(kind) ? RARE.boss : RARE.place)) return;
  const s = { key, cx, cz, kind, r: KINDS[kind].r, realm: KINDS[kind].realm, x: Math.round((cx + 0.25 + hash(cx, cz, salt + 17) * 0.5) * SITE), z: Math.round((cz + 0.25 + hash(cx, cz, salt + 18) * 0.5) * SITE), done: false };
  if (at) { const [x, y, z] = at.map(Number); Object.assign(s, { x, y, z, done: true, fresh: at[3] !== undefined }); }
  return s;
}
export function nearestSite(at, kind, fresh) {
  const cx = Math.floor(at.x / SITE), cz = Math.floor(at.z / SITE); let best, bd = 1e9;
  for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) { const s = site(cx + i, cz + j); if (!s || s.y === -999 || (kind && (Array.isArray(kind) ? !kind.includes(s.kind) : s.kind !== kind)) || (fresh && s.done)) continue; const d = Math.hypot(s.x - at.x, s.z - at.z); if (d < bd) { bd = d; best = s; } }
  return best && { ...best, dist: bd };
}
export function nearest(at, realm) {
  const cx = Math.floor(at.x / CELL), cz = Math.floor(at.z / CELL);
  let best, bd = 1e9;
  for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) { const s = sanctum(cx + i, cz + j); if (!s) continue; if (realm && s.realm !== realm) continue; const d = Math.hypot(s.x - at.x, s.z - at.z); if (d < bd) { bd = d; best = s; } }
  return best && { ...best, dist: bd };
}

const MADE = /planks|door|glass|wool|concrete|_bed$|:bed|chest|barrel|torch|furnace|farmland|fence|stairs|_slab|crafting|path|carpet|lantern|hay_block|polished|bricks|quartz|rail|sign|wheat|carrots|potatoes|beetroot|bookshelf|campfire|scaffolding|ladder|rw:|composter|bell/;
const SOFT = /air|leaves|log$|_log|wood$|snow_layer|grass$|short_grass|tall|flower|fern|bush|vine|mushroom|tulip|daisy|poppy|dandelion|bluet|orchid|allium|lily|cornflower|sapling|bamboo|cactus|reeds|kelp|seagrass|azalea|pumpkin|melon|cocoa|bee_nest|petals|litter|root|sweet_berry|cobweb|lilac|peony|double_plant|deadbush|waterlily|dripleaf|firefly|eyeblossom|moss_carpet/;
/** real ground height under trees and plants; water counts as ground at its surface */
export function surface(dim, x, z) {
  let b = dim.getTopmostBlock({ x, z }), k = 0;
  while (b && k++ < 40 && SOFT.test(b.typeId) && !MADE.test(b.typeId)) b = b.below();
  for (k = 0; b && k < 70; k++) { const u = b.above(); if (!u || !(u.isLiquid || /kelp|seagrass|coral|sea_pickle/.test(u.typeId))) break; b = u; } // the sea counts from its surface
  return b;
}
/** checks the ground; returns the floor height, or undefined when someone lives here or it is too steep */
function survey(dim, x, z, r) {
  const ys = []; let wet = 0;
  for (let i = -r; i <= r; i += Math.max(2, Math.floor(r / 4))) for (let j = -r; j <= r; j += Math.max(2, Math.floor(r / 4))) {
    if (i * i + j * j > r * r * 1.3) continue;
    const t = dim.getTopmostBlock({ x: x + i, z: z + j });
    if (!t) return undefined;
    if (MADE.test(t.typeId)) return "used";
    const b = surface(dim, x + i, z + j);
    if (!b || MADE.test(b.typeId)) return "used";
    if (b.isLiquid) wet++;
    ys.push(b.location.y);
  }
  ys.sort((a, b) => a - b);
  if (ys[Math.floor(ys.length * 0.9)] - ys[Math.floor(ys.length * 0.1)] > (r > 20 ? 18 : r > 8 ? 13 : 6)) return "steep";
  if (wet > ys.length * 0.35) return "wet";
  return ys[Math.floor(ys.length / 2)];
}
const mc = (s) => (s.includes(":") ? s : "minecraft:" + s);
function* raise(dim, s, y) {
  const x0 = s.x, z0 = s.z, h = (x, z, n) => hash(x, z, n + 31), c = kit(dim, s, x0, y, z0);
  if (s.mini) yield* shrineAt(c, s.realm); else yield* SANCTA[s.realm](c);
  // treasure and the one that bites
  const at = (x, z) => ({ x: x0 + x, y: y + 1, z: z0 + z });
  const spots = s.mini ? [[0, 0]] : [[-6, 1], [6, 2], [-2, -6], [2, 7]];
  const bad = s.mini ? (h(1, 1, 20) < 0.28 ? 0 : -1) : Math.floor(h(1, 1, 20) * 4);
  for (let i = 0; i < spots.length; i++) {
    const p = at(...spots[i]);
    if (i === bad) { const e = quiet(() => dim.spawnEntity("rw:mimic", { x: p.x + 0.5, y: p.y, z: p.z + 0.5 })); if (e) { adopt(e); e.setRotation({ x: 0, y: irnd(0, 3) * 90 }); putToSleep(e); } continue; }
    if (!s.mini && i === (bad + 1) % 4) continue;
    quiet(() => dim.setBlockType(p, "minecraft:chest")); yield; fill(dim, p, treasure(s.realm, !s.mini));
  }
  // guards
  const n = s.mini ? irnd(2, 3) : irnd(5, 6), kinds = MOBS_OF[s.realm];
  let lead = !s.mini;
  for (let i = 0; i < n; i++) { const a = rnd(0, 6.28), r = s.mini ? 3 : rnd(5, 10), p = at(Math.round(Math.cos(a) * r), Math.round(Math.sin(a) * r)); const e = quiet(() => dim.spawnEntity("rw:" + pick(kinds), { x: p.x + 0.5, y: p.y + 0.1, z: p.z + 0.5 })); if (e) { e.triggerEvent("rw:stay"); const m = adopt(e); if (lead && m) { crown(m); lead = false; } } yield; }
}
/** what the land is covered with around here */
const NAT = (dim, x, z) => { const n = {}; for (const [a, b] of [[0, 0], [9, 0], [-9, 0], [0, 9], [0, -9]]) { const t = quiet(() => surface(dim, x + a, z + b).typeId.slice(10)); if (t && !/water|lava|leaves|ice/.test(t)) n[t] = (n[t] ?? 0) + 1; } const k = Object.keys(n).sort((a, b) => n[b] - n[a])[0]; return k && !/stone$|gravel|ore|deepslate|bricks|planks/.test(k) ? k : "grass_block"; };
/** the tools a place is built with */
export function kit(dim, s, x0, y, z0) {
  const h = (a, b, n) => hash(a + x0 * 7, b + z0 * 13, n + 131), at = (x, yy, z) => ({ x: x0 + x, y: y + yy, z: z0 + z });
  const put = (x, yy, z, id, st) => { try { const p = at(x, yy, z); if (st || id.includes("leaves")) dim.setBlockPermutation(p, BlockPermutation.resolve(mc(id), st ?? { persistent_bit: true })); else dim.setBlockType(p, mc(id)); } catch (e) { if (globalThis.RW_DEBUG && !/Unloaded|unloaded|bounds/i.test(String(e))) globalThis.RW_BAD?.add(id + " " + String(e).slice(0, 90)); } };
  const mob = (id, x, yy, z, champ) => { const e = quiet(() => dim.spawnEntity("rw:" + id, { x: x0 + x + 0.5, y: y + yy + 0.1, z: z0 + z + 0.5 })); if (!e) return; quiet(() => e.triggerEvent("rw:stay")); const m = adopt(e); if (champ && m) crown(m); return e; };
  return {
    h, put, mob,
    chest: (x, yy, z, realm, big, call) => { put(x, yy, z, "chest"); fill(dim, at(x, yy, z), treasure(realm, big, call)); },
    mimic: (x, yy, z) => { const e = mob("mimic", x, yy, z); if (e) putToSleep(e); },
    at: (x, yy, z) => { const b = quiet(() => dim.getBlock(at(x, yy, z)).typeId); return b ? b.slice(b.indexOf(":") + 1) : "?"; },
    free: (x, yy, z) => /^air$|leaves|short_grass|tall_grass|fern|vine/.test(quiet(() => dim.getBlock(at(x, yy, z)).typeId.slice(10)) ?? "?"),
    nat: s.nat ?? NAT(dim, x0, z0),
    low: (x, z) => { const b = quiet(() => surface(dim, x0 + x, z0 + z)); return b ? b.location.y - y : 1; },
    /** level ground in the middle, then a skirt that climbs or falls to meet the land around it */
    *floor(R, round, pal, base, clear, skirt = 7) {
      const M = R + skirt, id = typeof pal === "function" ? pal : (x, z) => pal[Math.floor(h(x, z, 3) * pal.length)];
      for (let x = -M; x <= M; x++) {
        for (let z = -M; z <= M; z++) {
          const d = (round ? Math.hypot(x, z) : Math.max(Math.abs(x), Math.abs(z), Math.hypot(x, z) * 0.8)) + Math.sin(Math.atan2(z, x) * 3 + x0) * 0.8 + Math.sin(Math.atan2(z, x) * 7 + z0) * 0.4; if (d > M) continue;
          if (d > R) { // the skirt: keep what grows there, only at a gentler height
            const b = quiet(() => surface(dim, x0 + x, z0 + z)); if (!b || b.isLiquid || MADE.test(b.typeId)) continue; const hy = b.location.y - y, t = (d - R) / skirt, to = Math.round(hy * t * t * (3 - 2 * t)); if (to === hy) continue; const nat = b.typeId;
            if (hy > to) { try { dim.fillBlocks(new BlockVolume(at(x, to + 1, z), at(x, Math.max(hy, to + Math.ceil(clear * (1 - t))), z)), "minecraft:air"); } catch { /* unloaded */ } quiet(() => dim.setBlockType(at(x, to, z), nat)); }
            else for (let k = hy; k <= to; k++) quiet(() => dim.setBlockType(at(x, k, z), k === to ? nat : /grass|podzol|mycel/.test(nat) ? "minecraft:dirt" : nat));
            continue;
          }
          try { dim.fillBlocks(new BlockVolume(at(x, 1, z), at(x, clear - Math.max(0, Math.floor((d - R + 4) * 2)), z)), "minecraft:air"); } catch { /* unloaded */ }
          put(x, 0, z, id(x, z));
          for (let k = 1; k <= 16; k++) { const b = quiet(() => dim.getBlock(at(x, -k, z))); if (!b || !(b.isAir || b.isLiquid || SOFT.test(b.typeId))) break; if (k < 16 - Math.max(0, d - R + 6)) b.setType(mc(k < 3 && /grass|podzol|dirt|moss|mycel/.test(id(x, z)) ? "dirt" : base)); }
        }
        yield;
      }
    },
  };
}
const busy = new Set();
export function build(dim, s, done) {
  if (busy.has(s.key)) return false;
  let y, x = s.x, z = s.z;
  const R0 = s.mini ? 6 : s.r ?? 16, floats = KINDS[s.kind]?.floats;
  const tries = s.mini ? [[0, 0], [18, 6], [-14, 16]] : [[0, 0], [34, 10], [-30, 26], [12, -38], [-22, -34]];
  let why;
  for (const [a, b] of tries) { try { y = survey(dim, s.x + a, s.z + b, R0); } catch (e) { return false; } if (y === undefined) { return false; } if (floats && y !== "used") { const q = quiet(() => surface(dim, s.x + a, s.z + b)); if (!q) return false; y = q.location.y; if (s.r > 10) for (let i = -30; i <= 30; i += 15) for (let j = -30; j <= 30; j += 15) { const t = quiet(() => dim.getTopmostBlock({ x: s.x + a + i, z: s.z + b + j })); if (t && t.location.y > y + 24) y = "steep"; } } if (typeof y === "number") { x = s.x + a; z = s.z + b; break; } why = y; }
  if (typeof y !== "number") { if ((why === "steep" || why === "wet") && !s.mini && !s.kind) { const b = surface(dim, s.x, s.z); if (!b) return false; y = b.location.y; } else { if (globalThis.RW_DEBUG) globalThis.RW_WHY = why; flag(s.key, s.mini ? 1 : `${s.x},-999,${s.z}${s.kind ? "," + s.kind : ""}`); return false; } }
  busy.add(s.key);
  const at = { ...s, x, y, z };
  flag(s.key, s.mini ? 1 : `${x},${y},${z}${s.kind ? "," + s.kind : ""}`);
  system.runJob((function* () { try { if (s.kind) yield* KINDS[s.kind].make(kit(dim, s, x, y, z)); else yield* raise(dim, at, y); } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] build " + e + e.stack); } busy.delete(s.key); if (done) done(at); })());
  return at;
}
export function forget(s) { world.setDynamicProperty(s.key, undefined); }
const loaded = (dim, x, z, r) => { try { return [[-r, -r], [r, -r], [-r, r], [r, r], [0, 0]].every(([a, b]) => { const t = dim.getTopmostBlock({ x: x + a, z: z + b }); return t && t.typeId && t.location.y < dim.heightRange.max - 4; }); } catch { return false; } };
let areas = 0, serial = 0;
// a world that was closed in the middle of something keeps its piece of land awake: let go of ours, and only ours
world.afterEvents.worldLoad.subscribe(() => later(5, () => { for (const d of ["overworld", "rw:skylands", "rw:spire"]) quiet(() => { const dim = world.getDimension(d); for (let i = 1; i <= 40; i++) quiet(() => dim.runCommand("tickingarea remove rwb" + i)); }); }));
/** keeps a piece of land loaded while f works on it. At most two at a time: the game allows ten for everyone. */
export function hold(dim, x, z, r, f, ready = () => loaded(dim, x, z, r > 61 ? 71 : Math.min(r, 60)), late) {
  if (areas >= 2) return false;
  const name = "rwb" + (++serial), cmd = (c) => quiet(() => dim.runCommand(c)); areas++;
  const r1 = cmd(r > 61 ? `tickingarea add ${x - 71} 60 ${z - 71} ${x + 71} 60 ${z + 71} ${name}` : `tickingarea add circle ${x} 80 ${z} ${Math.min(4, Math.ceil(r / 16))} ${name}`); // the big ones look around further for a flat spot: ten chunks square is the most one area may hold
  const end = () => { areas--; cmd("tickingarea remove " + name); };
  let t = 0; const id = system.runInterval(() => { t += 10; let ok1 = false; try { ok1 = ready(); } catch { /* not yet */ } if (!ok1 && t < 400) return; system.clearRun(id); if (!ok1) { late?.(); return end(); } try { f(end); } catch { end(); } }, 10);
  return !!r1 || true;
}
const greeted = new Map();
const hello = (p, s, title, sub) => { if (greeted.get(p.id) === s.key) return; greeted.set(p.id, s.key); quiet(() => p.onScreenDisplay.setTitle({ translate: title }, { subtitle: { translate: sub }, fadeInDuration: 12, stayDuration: 50, fadeOutDuration: 16 })); quiet(() => p.playSound("beacon.activate", { pitch: 0.7 })); };
const asked = new Map();
export function scout(p) {
  if (p.dimension.id !== "minecraft:overworld" || globalThis.RW_STILL) return;
  const a = p.location, home = world.getDefaultSpawnLocation(), dim = p.dimension, now = system.currentTick;
  const go = (s, r) => { if (busy.has(s.key) || (asked.get(s.key) ?? 0) > now) return false; if (areas >= 2) return false; asked.set(s.key, now + 460); return hold(dim, s.x, s.z, r, (end) => { let n = 0; const attempt = () => { const b = build(dim, s, () => later(10, end)); if (!b) { if (n++ < 6 && !flag(s.key)) later(20, attempt); else end(); } }; attempt(); }, undefined, () => asked.delete(s.key)); };
  const cx = Math.floor(a.x / CELL), cz = Math.floor(a.z / CELL);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = sanctum(cx + i, cz + j); if (!s) continue; const d = Math.hypot(s.x - a.x, s.z - a.z);
    if (s.done) { if (s.y !== -999 && d < 40) for (let k = 0; k < 3; k++) later(k * 10, () => fx(dim, "wisp", { x: s.x + 0.5, y: s.y + 4.2, z: s.z + 0.5 }, s.realm, 1.6)); if (d < 20 && s.y !== -999) hello(p, s, `rw.realm.${s.realm}`, "rw.sanctum"); if (d < 42 && s.y !== -999) guard(p, s); continue; }
    if (d < 120 && d > 20 && Math.hypot(s.x - home.x, s.z - home.z) > 60 && go(s, 56)) return;
  }
  const px = Math.floor(a.x / SITE), pz = Math.floor(a.z / SITE);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = site(px + i, pz + j); if (!s) continue;
    const d = Math.hypot(s.x - a.x, s.z - a.z);
    if (s.done) { if (d < s.r + 5 && s.y !== -999) hello(p, s, `rw.place.${s.kind}`, `rw.placeof.${s.kind}`); if (d < 42 && s.y !== -999 && PLACES[s.kind]) guard(p, s); if (d < 40 && s.fresh && s.y !== -999 && KINDS[s.kind].lair) lair(p, s); continue; }
    if (d > 130 || d < s.r + 6 || Math.hypot(s.x - home.x, s.z - home.z) < 60) continue;
    if ((nearest({ x: s.x, z: s.z })?.dist ?? 1e9) < s.r + 24) { flag(s.key, `${s.x},-999,${s.z},${s.kind}`); continue; }
    if (go(s, s.r > 20 ? 71 : s.r + 40)) return;
  }
  const mx = Math.floor(a.x / MINI), mz = Math.floor(a.z / MINI);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = shrine(mx + i, mz + j);
    if (!s || s.done) continue;
    const d = Math.hypot(s.x - a.x, s.z - a.z);
    if (d < 90 && d > 16 && Math.hypot(s.x - home.x, s.z - home.z) > 40) { if ((nearest({ x: s.x, z: s.z })?.dist ?? 1e9) < 40 || (nearestSite({ x: s.x, z: s.z })?.dist ?? 99) < 38) { flag(s.key, 1); continue; } if (go(s, 24)) return; }
  }
}
system.runInterval(() => { for (const p of world.getAllPlayers()) quiet(() => scout(p)); }, 30);

// ---- bosses: an altar and a sigil, an item that calls one from anywhere, or a lair whose owner comes by itself
const fighting = (dim, at) => dim.getEntities({ location: at, maxDistance: 60, families: ["rw_boss"] }).some((e) => !mobs.get(e.id)?.fallen); // one that lies beaten is not in the way
/** who serves whom. Small and quick ones, so a lone player can deal with them */
export const COURT = { hrimvald: ["frostfang", "rimeharpy", "hoarram"], terravok: ["needleback", "dunescorpion", "geodetortoise"], pelagyr: ["glaciercrab", "iciclewraith", "snowlurker"], nyxoth: ["gazer", "screech", "ribcrawler"], silkhara: ["briarstalker", "thornling", "thornling"], morvane: ["glaciercrab", "iciclewraith", "frostfang"], brasshorn: ["bombscarab", "needleback", "dunescorpion"], nocthar: ["ribcrawler", "screech", "gazer"], eldroot: ["thornling", "briarstalker", "sporecap"], skarn: ["frostfang", "hoarram", "frostfang"], khepra: ["bombscarab", "tombjackal", "sandserpent"], umbrath: ["ribcrawler", "screech", "ribcrawler"], ignarok: ["cinderimp", "cinderknight", "cinderimp"], astraeon: ["starjelly", "riftweaver", "starjelly"], vythra: ["sporecap", "thornling", "thornling"], ossuron: ["ribcrawler", "gazer", "ribcrawler"], tempesta: ["iciclewraith", "frostfang", "rimeharpy"], aurelwyn: ["starjelly", "gloamwing", "starjelly"] };
const PLACES = { arena: "khepra", boneyard: "ossuron", stormgate: "tempesta", den: "vythra", roost: "aurelwyn" };
const around = (dim, at, r) => { const out = []; for (const m of mobs.values()) if (!m.pet && !m.d.boss && !m.asleep && m.id !== "mimic" && m.dead === undefined && ok(m.e) && m.dim.id === dim.id && Math.abs(pos(m).y - at.y) < 14 && V.flat(pos(m), at) < r) out.push(m); return out; };
/** brings the number of servants near a boss's place up to n, on real ground, never right beside a player. Returns how many came */
export function muster(dim, at, boss, n, o = {}) {
  const have = around(dim, at, 26), kinds = COURT[boss]; let made = 0; if (!kinds) return 0;
  if (o.serve) for (const m of have) m.lord = boss;
  for (let i = 0, k = 0; have.length + made < n && i < 24; i++) {
    const a = rnd(0, 6.28), r = rnd(o.r ?? 6, (o.r ?? 6) + 5), q = { x: at.x + Math.cos(a) * r, y: at.y, z: at.z + Math.sin(a) * r }, b = quiet(() => dim.getBlockBelow({ x: q.x, y: at.y + 5, z: q.z }, { maxDistance: 11, includePassableBlocks: false, includeLiquidBlocks: true })); if (!b || b.isLiquid) continue;
    q.y = b.location.y + 1.05; if (near(dim, q, 5).length || !quiet(() => dim.getBlock(q).isAir && dim.getBlock(V.up(q, 1)).isAir)) continue;
    const id = kinds[k++ % kinds.length], e = quiet(() => dim.spawnEntity("rw:" + id, V.up(q, DATA[id].hover ?? 0))); if (!e) continue;
    made++; quiet(() => e.triggerEvent("rw:stay")); const m = adopt(e); if (m && o.serve) m.lord = boss; fx(dim, "burst", V.up(q, 0.8), DATA[boss].realm, 2.2); fx(dim, "ring", V.up(q, 0.2), DATA[boss].realm, 1.6);
  }
  return made;
}
/** a boss place that has lost its guards gets them back once a day */
export function guard(p, s) {
  const boss = s.kind ? PLACES[s.kind] : BOSS_OF[s.realm], L = s.kind && KINDS[s.kind].lair?.at; if (!boss) return;
  const at = { x: s.x + (L?.[0] ?? 0) + 0.5, y: s.y + (L?.[1] ?? 1), z: s.z + (L?.[2] ?? 0) + 0.5 }, key = "rw:g" + s.key.slice(3), now = world.getAbsoluteTime(), last = flag(key);
  if (V.dist(p.location, at) > 42 || V.dist(p.location, at) < 12 || !canHit(p) || (last !== undefined && now - last < DAY && now >= last) || fighting(p.dimension, at) || !quiet(() => p.dimension.getBlock(at))) return;
  flag(key, now); return muster(p.dimension, at, boss, 4);
}
// with their lord gone they fade, so nothing bothers whoever goes to the body
hooks.death.push((b) => { if (!b.d.boss || b.pet) return; for (const m of around(b.dim, pos(b), 40)) if (m.lord === b.id) { fx(m.dim, "burst", V.up(pos(m), 0.8), m.d.realm, 2.4); mobs.delete(m.e.id); quiet(() => m.e.remove()); } });
let lastCall = new Map();
export const CALLS = { "rw:grave_bell": "ossuron", "rw:storm_pearl": "tempesta", "rw:silk_idol": "silkhara", "rw:drowned_bell": "morvane", "rw:brass_key": "brasshorn", "rw:black_candle": "nocthar", "rw:frozen_horn": "hrimvald", "rw:mountain_seed": "terravok", "rw:tide_shell": "pelagyr", "rw:eclipse_disc": "nyxoth" };
/** a sign first, then the boss. o: at the exact spot, or `gap` blocks away on the player's side */
export function callBoss(dim, at, who, p, o = {}) {
  const id = BOSS_OF[who] ?? who, realm = DATA[id].realm;
  if (fighting(dim, at) || (lastCall.get(dim.id) ?? -999) > system.currentTick - 70) { quiet(() => p?.onScreenDisplay.setActionBar({ translate: "rw.busy" })); return false; }
  lastCall.set(dim.id, system.currentTick);
  const c = { x: at.x + 0.5, y: at.y + 0.5, z: at.z + 0.5 };
  sfx(dim, "beacon.activate", c, 2, 0.6);
  for (let i = 0; i < 30; i++) later(i * 1.6, () => { const a = i * 0.7; fx(dim, "burst", V.add(c, { x: Math.cos(a) * (3 - i * 0.08), y: i * 0.12, z: Math.sin(a) * (3 - i * 0.08) }), realm, 1.1); if (i % 6 === 0) { shake(dim, c, 24, 0.2 + i * 0.01, 0.4); sfx(dim, "random.explode", c, 0.4, 0.5); } });
  fx(dim, "vortex", c, realm, 6);
  later(50, () => {
    const f = p && ok(p) ? V.norm({ x: p.location.x - c.x, y: 0, z: p.location.z - c.z }) : { x: 0, y: 0, z: 1 };
    let q = o.here ? { x: c.x, y: at.y, z: c.z } : V.add({ x: c.x, y: at.y, z: c.z }, V.mul(f, -7));
    const g = quiet(() => dim.getBlockBelow({ x: q.x, y: at.y + (o.here ? 2 : 6), z: q.z }, { maxDistance: 14, includePassableBlocks: false }));
    q.y = g ? g.location.y + 1 : at.y;
    const e = dim.spawnEntity("rw:" + id, q), m = adopt(e);
    e.setRotation({ x: 0, y: V.toYaw(f) }); m.tgt = p; start(m, "rise"); later(44, () => ok(e) && m.dead === undefined && muster(dim, q, id, 3, { serve: true, r: 7 }));
    fx(dim, "ring", V.up(q, 0.2), realm, 8); sfx(dim, "ambient.weather.thunder", q, 2, 0.8);
    for (const u of near(dim, q, 64)) quiet(() => u.onScreenDisplay.setTitle({ translate: `entity.rw:${id}.name` }, { subtitle: { translate: `rw.boss.${id}` }, fadeInDuration: 10, stayDuration: 60, fadeOutDuration: 20 }));
  });
  return true;
}
const spend = (p, id) => { if (p.getGameMode() === "Creative") return; const inv = p.getComponent("minecraft:inventory").container, it = inv.getItem(p.selectedSlotIndex); if (it?.typeId !== id) return; if (it.amount > 1) { it.amount--; inv.setItem(p.selectedSlotIndex, it); } else inv.setItem(p.selectedSlotIndex, undefined); };
export function offer(p, block) {
  const id = p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex)?.typeId ?? "", who = CALLS[id] ?? /^rw:sigil_(\w+)$/.exec(id)?.[1];
  if (!who) { quiet(() => p.onScreenDisplay.setActionBar({ translate: "rw.altar_help" })); quiet(() => p.playSound("block.enchanting_table.use")); return false; }
  if (!callBoss(p.dimension, block.location, who, p)) return false;
  spend(p, id); return true;
}
/** the bells, the pearl and the rest also work under open sky, away from any altar */
export function ringOut(p, id) {
  const dim = p.dimension, a = p.location, t = quiet(() => dim.getTopmostBlock({ x: Math.floor(a.x), z: Math.floor(a.z) }));
  if (!t || t.location.y > a.y + 3 || !p.isOnGround) { p.onScreenDisplay.setActionBar({ translate: "rw.open_sky" }); return false; }
  const at = V.add(a, V.mul(V.yaw(p.getRotation().y), 5)); at.x = Math.floor(at.x); at.y = Math.floor(a.y); at.z = Math.floor(at.z);
  if (!callBoss(dim, at, CALLS[id], p)) return false;
  sfx(dim, id === "rw:grave_bell" || id === "rw:drowned_bell" ? "block.bell.hit" : "ambient.weather.thunder", a, 1.6, 0.6); spend(p, id); return true;
}
world.afterEvents.itemUse.subscribe((ev) => { const id = ev.itemStack?.typeId, p = ev.source; if (!CALLS[id]) return; later(2, () => { if (ok(p) && (lastCall.get(p.dimension.id) ?? -999) < system.currentTick - 6) ringOut(p, id); }); });
const DAY = 24000;
/** its owner wakes when someone comes close, and again a day later */
export function lair(p, s) {
  const L = KINDS[s.kind].lair, at = { x: s.x + L.at[0], y: s.y + L.at[1], z: s.z + L.at[2] }, key = s.key.replace("rw:p", "rw:l"), now = world.getAbsoluteTime(), last = flag(key);
  if (V.dist(p.location, at) > 17 || !canHit(p) || (last !== undefined && now - last < DAY && now >= last)) return false;
  if (!callBoss(p.dimension, at, L.id, p, { here: true })) return false;
  flag(key, now); return true;
}
// ---- the rings that lift you to what floats
system.runInterval(() => {
  for (const p of world.getAllPlayers()) quiet(() => {
    if (p.dimension.id !== "minecraft:overworld") return; const a = p.location, px = Math.floor(a.x / SITE), pz = Math.floor(a.z / SITE), s = site(px, pz); if (!s?.fresh || s.y === -999 || !LIFT[s.kind]) return;
    const L = LIFT[s.kind], dx = a.x - s.x - L.x - 0.5, dz = a.z - s.z - L.z - 0.5, d = Math.hypot(dx, dz), top = s.y + L.top + 1; if (d > 48) return;
    const c = { x: s.x + L.x + 0.5, y: s.y, z: s.z + L.z + 0.5 }; if (system.currentTick % 12 === 0) for (let k = 0; k < 3; k++) fx(p.dimension, "wisp", V.up(c, rnd(0, L.top)), "frost", 1.8);
    if (d < 2.6 && a.y < top + 1.6 && a.y > s.y - 45 && !p.isSneaking && !p.isFlying) {
      if (a.y > top + 0.4) { p.removeEffect("levitation"); p.teleport({ x: c.x, y: top + 0.1, z: c.z - 4 }); fx(p.dimension, "ring", p.location, "frost", 2); p.onScreenDisplay.setActionBar({ translate: "rw.lift.down" }); }
      else { p.addEffect("levitation", 9, { amplifier: a.y > top - 5 ? 5 : 13, showParticles: false }); fx(p.dimension, "ring", a, "frost", 1.4); if (system.currentTick % 16 === 0) sfx(p.dimension, "mob.phantom.swoop", a, 0.5, 1.6); }
    } else if (p.getVelocity().y < -0.7 && a.y > s.y - 45) { const g = p.dimension.getBlockBelow(a, { maxDistance: 26 }); if (g) p.addEffect("slow_falling", 50, { showParticles: false }); } // nobody falls to their death from an island
  });
}, 4);
system.beforeEvents.startup.subscribe((ev) => { ev.blockComponentRegistry.registerCustomComponent("rw:altar", { onPlayerInteract: (e) => { if (e.player) quiet(() => offer(e.player, e.block)); } }); });

// ---- rift horn: five waves, anywhere
const runs = new Map();
export function rift(p) {
  if (runs.has(p.id)) return false;
  const dim = p.dimension, c = { ...p.location }, all = Object.keys(DATA).filter((k) => !DATA[k].boss && k !== "mimic" && k !== "snowlurker");
  const run = { w: 0, alive: [], idle: 0 };
  runs.set(p.id, run); sfx(dim, "raid.horn", c, 3, 1); sfx(dim, "horn.call.2", c, 2, 1);
  const next = () => { run.w++; const budget = 40 + run.w * 45; let k = budget, n = 0; quiet(() => p.onScreenDisplay.setTitle({ translate: "rw.wave", with: [String(run.w)] }, { fadeInDuration: 5, stayDuration: 30, fadeOutDuration: 10 }));
    while (k > 0 && n < 7) { const id = pick(all); if (DATA[id].hp > k + 25) { k -= 5; continue; } k -= DATA[id].hp; n++; later(n * 6, () => { const q = V.add(c, V.mul(V.yaw(rnd(0, 360)), rnd(6, 10))), g = dim.getBlockBelow({ x: q.x, y: c.y + 6, z: q.z }, { maxDistance: 16, includePassableBlocks: false }); if (!g) return; q.y = g.location.y + 1; fx(dim, "vortex", q, "star", 1.6); sfx(dim, "mob.endermen.portal", q, 1, 0.8); const e = dim.spawnEntity("rw:" + id, q), m = adopt(e); m.tgt = p; run.alive.push(e); }); }
    run.wait = 60; };
  next();
  const id = system.runInterval(() => {
    const over = (msg) => { system.clearRun(id); runs.delete(p.id); if (msg && ok(p)) p.onScreenDisplay.setActionBar({ translate: msg }); };
    if (!ok(p) || V.dist(p.location, c) > 60 || p.dimension.id !== dim.id || (p.getComponent("minecraft:health")?.currentValue ?? 0) <= 0) return over("rw.rift_lost");
    if (run.wait > 0) { run.wait -= 10; return; }
    run.alive = run.alive.filter((e) => ok(e) && mobs.get(e.id)?.dead === undefined);
    for (const e of run.alive) { const m = mobs.get(e.id); if (m && V.dist(e.location, p.location) > 30) quiet(() => e.teleport(V.add(p.location, { x: rnd(-6, 6), y: 1, z: rnd(-6, 6) }))); }
    p.onScreenDisplay.setActionBar({ translate: "rw.left", with: [String(run.w), String(run.alive.length)] });
    if (run.alive.length) return;
    if (run.w < 5) return next();
    over(); const a = V.up(p.location, 1); sfx(dim, "random.levelup", a, 1.5, 1);
    for (const f of hooks.rift) quiet(() => f(p)); p.onScreenDisplay.setTitle({ translate: "rw.rift_won" }, { fadeInDuration: 5, stayDuration: 50, fadeOutDuration: 15 });
    const r = pick(REALMS); for (const [i, n] of [["rw:essence_star", irnd(3, 5)], [`rw:sigil_${r}`, 1], ["minecraft:diamond", irnd(2, 4)], ["rw:essence_" + pick(REALMS), 3]]) dim.spawnItem(new ItemStack(i, n), a);
    if (Math.random() < 0.3) dim.spawnItem(new ItemStack("rw:wild_heart", 1), a);
  }, 10);
  return true;
}
