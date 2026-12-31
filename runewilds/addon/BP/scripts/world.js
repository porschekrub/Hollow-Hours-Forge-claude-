// Places to find: one sanctum per big cell of the map (altar, guards, treasure, a mimic) and small shrines between them.
// Where they stand is decided by a hash of the world seed-free cell, so nothing is stored but "already built".
import { world, system, BlockVolume, BlockPermutation, ItemStack } from "@minecraft/server";
import { DATA } from "./data.js";
import { MOBS_OF } from "./realms.js";
import { V, rnd, irnd, pick, clamp, ok, quiet, later, fx, sfx, near, shake, canHit } from "./util.js";
import { mobs, adopt, crown, start, pos } from "./engine.js";
import { putToSleep } from "./moves.js";
import { KINDS } from "./sites.js";
import { REALMS, BOSS_OF, treasure, fill, book } from "./loot.js";

export const CELL = 288, MINI = 136;
const hash = (a, b, s) => { let h = (Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(s, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
let salt = 7;
world.afterEvents.worldLoad.subscribe(() => { salt = world.getDynamicProperty("rw:salt") ?? 0; if (!salt) { salt = irnd(10, 9e5); world.setDynamicProperty("rw:salt", salt); } });
const flag = (k, v) => (v === undefined ? world.getDynamicProperty(k) : world.setDynamicProperty(k, v));
export function sanctum(cx, cz) {
  const key = `rw:s${cx},${cz}`, moved = quiet(() => flag(key)), r = REALMS[Math.floor(hash(cx, cz, salt) * 5)];
  const s = { key, cx, cz, realm: r, x: Math.round((cx + 0.2 + hash(cx, cz, salt + 1) * 0.6) * CELL), z: Math.round((cz + 0.2 + hash(cx, cz, salt + 2) * 0.6) * CELL), done: false };
  if (typeof moved === "string") { const [x, y, z] = moved.split(",").map(Number); Object.assign(s, { x, y, z, done: true }); }
  return s;
}
export function shrine(cx, cz) {
  if (hash(cx, cz, salt + 5) > 0.6) return;
  const key = `rw:m${cx},${cz}`, v = quiet(() => flag(key));
  return { key, cx, cz, realm: REALMS[Math.floor(hash(cx, cz, salt + 6) * 5)], x: Math.round((cx + 0.15 + hash(cx, cz, salt + 7) * 0.7) * MINI), z: Math.round((cz + 0.15 + hash(cx, cz, salt + 8) * 0.7) * MINI), done: v !== undefined, mini: true };
}
// bigger places, one in most cells of their own grid
export const SITE = 216, ORDER = ["castle", "wizard", "arena", "graveyard", "nest", "titan", "airship", "windmill", "mushrooms", "castle"];
export function site(cx, cz) {
  if (hash(cx, cz, salt + 15) > 0.85) return;
  const key = `rw:p${cx},${cz}`, v = quiet(() => flag(key)), kind = ORDER[(Math.floor(hash(Math.floor(cx / 3), Math.floor(cz / 3), salt + 16) * 10) + (((cx % 3) + 3) % 3) * 3 + (((cz % 3) + 3) % 3)) % 10]; // every nine cells hold nine different places
  const s = { key, cx, cz, kind, r: KINDS[kind].r, realm: KINDS[kind].realm, x: Math.round((cx + 0.25 + hash(cx, cz, salt + 17) * 0.5) * SITE), z: Math.round((cz + 0.25 + hash(cx, cz, salt + 18) * 0.5) * SITE), done: false };
  if (typeof v === "string") { const [x, y, z] = v.split(",").map(Number); Object.assign(s, { x, y, z, done: true }); }
  return s;
}
export function nearestSite(at, kind, fresh) {
  const cx = Math.floor(at.x / SITE), cz = Math.floor(at.z / SITE); let best, bd = 1e9;
  for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) { const s = site(cx + i, cz + j); if (!s || s.y === -999 || (kind && s.kind !== kind) || (fresh && s.done)) continue; const d = Math.hypot(s.x - at.x, s.z - at.z); if (d < bd) { bd = d; best = s; } }
  return best && { ...best, dist: bd };
}
export function nearest(at, realm) {
  const cx = Math.floor(at.x / CELL), cz = Math.floor(at.z / CELL);
  let best, bd = 1e9;
  for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) { const s = sanctum(cx + i, cz + j); if (realm && s.realm !== realm) continue; const d = Math.hypot(s.x - at.x, s.z - at.z); if (d < bd) { bd = d; best = s; } }
  return best && { ...best, dist: bd };
}

// ---- palettes
const TH = {
  gloam: { floor: ["moss_block", "moss_block", "mossy_cobblestone", "podzol", "grass_block"], base: "mossy_cobblestone", wall: ["mossy_stone_bricks", "mossy_cobblestone", "stone_bricks"], step: "mossy_stone_bricks", light: "shroomlight", accent: "oak_log" },
  frost: { floor: ["snow", "snow", "snow", "calcite", "snow", "packed_ice"], base: "packed_ice", wall: ["packed_ice", "blue_ice", "snow"], step: "blue_ice", light: "sea_lantern", accent: "blue_ice" },
  sun: { floor: ["sandstone", "smooth_sandstone", "cut_sandstone", "sand"], base: "sandstone", wall: ["chiseled_sandstone", "cut_sandstone", "sandstone"], step: "smooth_sandstone", light: "glowstone", accent: "gold_block" },
  deep: { floor: ["deepslate", "cobbled_deepslate", "deepslate_tiles", "sculk", "deepslate_bricks"], base: "cobbled_deepslate", wall: ["deepslate_bricks", "deepslate_tiles", "polished_deepslate"], step: "polished_deepslate", light: "amethyst_block", accent: "amethyst_block" },
  ember: { floor: ["blackstone", "basalt", "blackstone", "netherrack", "polished_blackstone_bricks"], base: "blackstone", wall: ["polished_blackstone_bricks", "blackstone", "gilded_blackstone"], step: "polished_blackstone", light: "shroomlight", accent: "gilded_blackstone" },
  star: { floor: ["end_stone", "purpur_block", "end_bricks"], base: "end_stone", wall: ["purpur_block", "end_bricks"], step: "purpur_block", light: "sea_lantern", accent: "crying_obsidian" },
};
const MADE = /planks|door|glass|wool|concrete|_bed$|:bed|chest|barrel|torch|furnace|farmland|fence|stairs|_slab|crafting|path|carpet|lantern|hay_block|polished|bricks|quartz|rail|sign|wheat|carrots|potatoes|beetroot|bookshelf|campfire|scaffolding|ladder|rw:|composter|bell/;
const SOFT = /air|leaves|log$|_log|wood$|snow_layer|grass$|short_grass|tall|flower|fern|bush|vine|mushroom|tulip|daisy|poppy|dandelion|bluet|orchid|allium|lily|cornflower|sapling|bamboo|cactus|reeds|kelp|seagrass|azalea|pumpkin|melon|cocoa|bee_nest|petals|litter|root|sweet_berry|cobweb|lilac|peony|double_plant|deadbush|waterlily|dripleaf|firefly|eyeblossom|moss_carpet/;
/** real ground height under trees and plants; water counts as ground at its surface */
export function surface(dim, x, z) {
  let b = dim.getTopmostBlock({ x, z }), k = 0;
  while (b && k++ < 40 && SOFT.test(b.typeId) && !MADE.test(b.typeId)) b = b.below();
  for (k = 0; b && k < 70; k++) { const u = b.above(); if (!u?.isLiquid) break; b = u; } // the sea counts from its surface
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
  const t = TH[s.realm], R = s.mini ? 5 : 15, x0 = s.x, z0 = s.z, top = Math.min(y + (s.mini ? 7 : 20), dim.heightRange.max - 2);
  const h = (x, z, n) => hash(x, z, n + 31), pal = (a, x, z, n) => a[Math.floor(h(x, z, n) * a.length)];
  const put = (x, yy, z, id) => { try { const at = { x: x0 + x, y: y + yy, z: z0 + z }; if (id.includes("leaves")) dim.setBlockPermutation(at, BlockPermutation.resolve(mc(id), { persistent_bit: true })); else dim.setBlockType(at, mc(id)); } catch { /* edge of the loaded world */ } };
  const hill = (x, z) => Math.hypot(x, z) + h(x, z, 1) * 1.6;
  // ground: clear, floor, and a foundation so it never hangs in the air
  for (let x = -R; x <= R; x++) {
    for (let z = -R; z <= R; z++) {
      const d = hill(x, z);
      if (d > R) continue;
      try { dim.fillBlocks(new BlockVolume({ x: x0 + x, y: y + 1, z: z0 + z }, { x: x0 + x, y: top - Math.floor(d * 0.4), z: z0 + z }), "minecraft:air"); } catch { /* unloaded */ }
      if (d < R - 1.2 || h(x, z, 2) < 0.6) put(x, 0, z, pal(t.floor, x, z, 3));
      for (let k = 1; k <= 9; k++) { const b = quiet(() => dim.getBlock({ x: x0 + x, y: y - k, z: z0 + z })); if (!b || !(b.isAir || b.isLiquid || SOFT.test(b.typeId))) break; if (k < 9 - d * 0.35) b.setType(mc(t.base)); }
    }
    yield;
  }
  const column = (x, z, n, w = 0) => { for (let i = -w; i <= w; i++) for (let j = -w; j <= w; j++) for (let k = 1; k <= n - (Math.abs(i) + Math.abs(j)) * 2; k++) put(x + i, k, z + j, pal(t.wall, x + i + k * 7, z + j, 4)); };
  if (s.mini) {
    for (const [x, z] of [[-3, -3], [3, -3], [-3, 3], [3, 3]]) { const n = 1 + Math.floor(h(x, z, 5) * 4); column(x, z, n); if (n > 2) put(x, n + 1, z, t.light); }
    for (let i = -2; i <= 2; i++) if (h(i, 9, 6) < 0.6) { put(i, 1, -3, pal(t.wall, i, 0, 7)); if (h(i, 9, 8) < 0.4) put(i, 2, -3, pal(t.wall, i, 1, 7)); }
    put(0, 0, 0, t.accent); yield;
  } else {
    // dais and altar
    for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) { const d = Math.max(Math.abs(x), Math.abs(z)); if (d === 3 && Math.abs(x) === 3 && Math.abs(z) === 3) continue; put(x, 1, z, t.step); if (d <= 1) put(x, 2, z, d ? t.step : t.accent); }
    put(0, 3, 0, "rw:altar"); yield;
    // ring of pillars, each realm in its own shape
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4 + 0.39, x = Math.round(Math.cos(a) * 11), z = Math.round(Math.sin(a) * 11), n = 5 + Math.floor(h(i, 3, 9) * 4), broken = h(i, 4, 9) < 0.3;
      if (s.realm === "gloam") { // leaning giant trunks with a crown of leaves
        const H = broken ? 3 : n + 3; for (let k = 1; k <= H; k++) for (const [p, q] of [[0, 0], [1, 0], [0, 1], [1, 1]]) put(x + p - Math.round(k * 0.18 * Math.cos(a)), k, z + q - Math.round(k * 0.18 * Math.sin(a)), h(p, k, i) < 0.2 ? "mossy_cobblestone" : "dark_oak_log");
        if (!broken) for (let p = -3; p <= 3; p++) for (let q = -3; q <= 3; q++) for (let k = 0; k < 3; k++) if (Math.hypot(p, q, k * 1.6) < 3.3 && h(p + i * 9, q, k) < 0.85) put(x + p - Math.round(H * 0.18 * Math.cos(a)), H + k, z + q - Math.round(H * 0.18 * Math.sin(a)), h(p, q, i + 40) < 0.07 ? "shroomlight" : "azalea_leaves_flowered");
      } else if (s.realm === "frost") { // ice spires
        const H = n + 6; for (let k = 1; k <= H; k++) { const w = k < H * 0.35 ? 1.5 : k < H * 0.7 ? 0.9 : 0.4; for (let p = -2; p <= 2; p++) for (let q = -2; q <= 2; q++) if (Math.hypot(p, q) <= w) put(x + p + Math.round(k * 0.12 * Math.cos(a)), k, z + q + Math.round(k * 0.12 * Math.sin(a)), h(p + k, q, i) < 0.3 ? "blue_ice" : "packed_ice"); }
        if (i % 2) put(x, 1, z + 2, "sea_lantern");
      } else if (s.realm === "sun") { // obelisks
        const H = broken ? 4 : n + 4; for (let k = 1; k <= H; k++) { const w = k <= 2 ? 1 : 0; for (let p = -w; p <= w; p++) for (let q = -w; q <= w; q++) put(x + p, k, z + q, k === 2 ? "chiseled_sandstone" : k === H && !broken ? "gold_block" : k % 3 ? "cut_sandstone" : "chiseled_sandstone"); }
        put(Math.round(Math.cos(a) * 8), 1, Math.round(Math.sin(a) * 8), i % 2 ? "glowstone" : "smooth_sandstone");
      } else if (s.realm === "deep") { // broken arches with amethyst
        const H = broken ? 3 : 7; for (let k = 1; k <= H; k++) for (const p of [0, 1]) put(x + p, k, z, pal(t.wall, x + p, k, 5)); if (!broken) for (let k = 1; k <= 3; k++) put(x - Math.round(Math.cos(a) * k), H, z - Math.round(Math.sin(a) * k), k === 3 ? "amethyst_block" : "deepslate_tiles"); for (let p = 0; p < 4; p++) { const c = [Math.round(rnd(-2, 2)), Math.round(rnd(-2, 2))]; put(x + c[0], 1, z + c[1], pick(["amethyst_block", "sculk", "sculk_shrieker", "amethyst_block"]) === "sculk_shrieker" ? "sculk_catalyst" : "amethyst_block"); }
      } else { // basalt spikes and lava bowls
        const H = n + 2; for (let k = 1; k <= H; k++) { const w = k < 3 ? 1 : 0; for (let p = -w; p <= w; p++) for (let q = -w; q <= w; q++) if (w === 0 || h(p + k, q, i) < 0.75) put(x + p, k, z + q, k === H ? "magma" : "basalt"); }
        if (i % 2 === 0) { const bx = Math.round(Math.cos(a) * 7.4), bz = Math.round(Math.sin(a) * 7.4); for (let p = -1; p <= 1; p++) for (let q = -1; q <= 1; q++) put(bx + p, 0, bz + q, p || q ? "polished_blackstone" : "lava"); for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) put(bx + p, 0, bz + q, "gilded_blackstone"); }
      }
      yield;
    }
    // the landmark you can see from far away
    const blob = (cx, cy, cz, r, f, dens = 1) => { for (let x = -Math.ceil(r); x <= r; x++) for (let yy = -Math.ceil(r); yy <= r; yy++) for (let z = -Math.ceil(r); z <= r; z++) if (Math.hypot(x, yy * 1.35, z) <= r && h(x + cx, z + cz, yy + 60) < dens) put(cx + x, cy + yy, cz + z, f(x, yy, z)); };
    if (s.realm === "gloam") { // the mother tree
      for (let k = 1; k <= 17; k++) { const r = k < 4 ? 3.3 - k * 0.3 : 2.1 - k * 0.03; for (let x = -4; x <= 4; x++) for (let z = -4; z <= 4; z++) if (Math.hypot(x, z) <= r) put(x + Math.round(Math.sin(k * 0.3)), k, z - 12, h(x, z, k) < 0.12 ? "moss_block" : "dark_oak_log"); }
      yield;
      for (const [x, yy, z, r] of [[0, 20, -12, 6.2], [-6, 16, -10, 4], [6, 17, -11, 4.3], [1, 17, -6, 3.6]]) { blob(x, yy, z, r, (a, b, c) => (h(a + x, c, b + 5) < 0.05 ? "shroomlight" : h(a, c + z, b) < 0.4 ? "azalea_leaves_flowered" : "azalea_leaves"), 0.9); yield; }
      for (const a of [0.2, 0.9, 2.2, 2.9]) for (let k = 3; k < 9; k++) put(Math.round(Math.cos(a) * k), k < 5 ? 2 : 1, Math.round(-12 + Math.sin(a) * k), "dark_oak_log");
    } else if (s.realm === "frost") { // ribs of something that froze here
      for (let i = -2; i <= 2; i++) { const W = 12 - Math.abs(i) * 1.2, H = 13 - Math.abs(i) * 1.6; for (let t = 0; t <= 1; t += 0.012) { if (h(i, 3, 70) < 0.3 && t > 0.3 && t < 0.42) continue; const a = t * Math.PI, x = Math.round(Math.cos(a) * W), yy = Math.round(Math.sin(a) * H); if (yy < 1) continue; const m = t % 0.1 < 0.03 ? "blue_ice" : "bone_block"; put(x, yy, i * 5, m); if (yy < H * 0.6) put(x - Math.sign(x), yy, i * 5, m); } yield; }
      for (let z = -13; z <= 13; z++) put(0, Math.round(14 - Math.abs(z) * 0.32), z, z % 4 ? "bone_block" : "blue_ice");
    } else if (s.realm === "sun") { // stairs to the sun
      for (let k = 1; k <= 6; k++) for (let x = -(9 - k); x <= 9 - k; x++) for (let z = -16 + Math.floor(k / 3); z <= -9 - k * 0.7; z++) put(x, k, z, k % 3 === 0 && Math.abs(x) % 3 === 0 ? "chiseled_sandstone" : (x + z) % 2 ? "cut_sandstone" : "smooth_sandstone");
      yield; for (let x = -5; x <= 5; x++) for (let yy = -5; yy <= 5; yy++) { const d = Math.hypot(x, yy); if (d <= 2.2) put(x, 12 + yy, -14, "glowstone"); else if (d <= 4.4) put(x, 12 + yy, -14, d > 3.4 ? "gold_block" : "orange_terracotta"); else if (d <= 5.4 && (Math.abs(x) < 1 || Math.abs(yy) < 1 || Math.abs(Math.abs(x) - Math.abs(yy)) < 1)) put(x, 12 + yy, -14, "gold_block"); }
      for (const x of [-7, 7]) for (let k = 1; k <= 12; k++) put(x, k, -9, k === 12 ? "gold_block" : k % 4 ? "cut_sandstone" : "chiseled_sandstone");
    } else if (s.realm === "deep") { // a broken ring that used to go somewhere
      for (let x = -9; x <= 9; x++) for (let yy = -9; yy <= 9; yy++) { const d = Math.hypot(x, yy), a = Math.atan2(yy, x); if (d > 8.6 || d < 5.6 || (a > 0.75 && a < 1.25)) continue; if (yy + 8 < 0) continue; for (let z = -13; z <= -12; z++) if (h(x, yy, z + 80) < 0.94) put(x, 8 + yy, z, d < 6.5 ? (h(x, yy, 81) < 0.6 ? "amethyst_block" : "crying_obsidian") : pal(t.wall, x, yy, 82)); }
      yield; for (const [x, yy, z] of [[7, 17, -11], [9, 18, -12], [8, 16, -14], [10, 16, -11]]) { put(x, yy, z, "deepslate_tiles"); put(x, yy + 1, z, "amethyst_block"); }
      for (const [x, z, n] of [[-6, -9, 4], [6, -9, 5], [-9, -7, 3], [4, -14, 3]]) for (let k = 1; k <= n; k++) { put(x, k, z, "amethyst_block"); if (k < n - 1) put(x + 1, k, z, "amethyst_block"); }
    } else if (s.realm === "ember") { // a small mountain with a fire inside
      for (let k = 1; k <= 12; k++) { const r = 7.4 - k * 0.45; for (let x = -8; x <= 8; x++) for (let z = -8; z <= 6; z++) { const d = Math.hypot(x, z) + h(x, z, 90) * 0.9; if (d > r) continue; if (k > 9 && d < 2.4) { if (k === 10) put(x, k, z - 13, "lava"); continue; } const vein = Math.abs(x - Math.sin(k * 0.8) * 1.6) < 0.8 && z > 0; put(x, k, z - 13, vein ? (k % 2 ? "shroomlight" : "magma") : h(x, k, z + 91) < 0.12 ? "gilded_blackstone" : h(x, k, z + 92) < 0.5 ? "blackstone" : "basalt"); } if (k % 3 === 0) yield; }
    }
    yield;
    // low broken walls
    for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, x = Math.round(Math.cos(a) * 13), z = Math.round(Math.sin(a) * 13); if (h(i, 1, 12) < 0.45) { const n = 1 + Math.floor(h(i, 2, 12) * 3); for (let k = 1; k <= n; k++) put(x, k, z, pal(t.wall, x, z + k, 13)); } }
    yield;
  }
  // treasure and the one that bites
  const at = (x, z) => ({ x: x0 + x, y: y + 1, z: z0 + z });
  const spots = s.mini ? [[0, 0]] : [[-7, 0], [7, 1], [0, -7], [1, 7]];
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
/** the tools a place is built with */
export function kit(dim, s, x0, y, z0) {
  const h = (a, b, n) => hash(a + x0 * 7, b + z0 * 13, n + 131), at = (x, yy, z) => ({ x: x0 + x, y: y + yy, z: z0 + z });
  const put = (x, yy, z, id, st) => { try { const p = at(x, yy, z); if (st || id.includes("leaves")) dim.setBlockPermutation(p, BlockPermutation.resolve(mc(id), st ?? { persistent_bit: true })); else dim.setBlockType(p, mc(id)); } catch (e) { if (globalThis.RW_DEBUG && !/Unloaded|unloaded|bounds/i.test(String(e))) globalThis.RW_BAD?.add(id + " " + String(e).slice(0, 90)); } };
  const mob = (id, x, yy, z, champ) => { const e = quiet(() => dim.spawnEntity("rw:" + id, { x: x0 + x + 0.5, y: y + yy + 0.1, z: z0 + z + 0.5 })); if (!e) return; quiet(() => e.triggerEvent("rw:stay")); const m = adopt(e); if (champ && m) crown(m); return e; };
  return {
    h, put, mob,
    chest: (x, yy, z, realm, big, extra) => { put(x, yy, z, "chest"); fill(dim, at(x, yy, z), [...treasure(realm === "star" ? pick(REALMS) : realm, big), ...(realm === "star" ? [["rw:essence_star", 3], ["rw:rift_key", 1]] : []), ...(extra ? [extra] : [])]); },
    mimic: (x, yy, z) => { const e = mob("mimic", x, yy, z); if (e) putToSleep(e); },
    low: (x, z) => { const b = quiet(() => surface(dim, x0 + x, z0 + z)); return b ? b.location.y - y : 1; },
    *floor(R, round, pal, base, clear) {
      for (let x = -R; x <= R; x++) {
        for (let z = -R; z <= R; z++) {
          const d = (round ? Math.hypot(x, z) : Math.max(Math.abs(x), Math.abs(z))) + h(x, z, 1) * 1.6; if (d > R) continue;
          try { dim.fillBlocks(new BlockVolume(at(x, 1, z), at(x, clear - Math.max(0, Math.floor((d - R + 4) * 2.4)), z)), "minecraft:air"); } catch { /* unloaded */ }
          if (d < R - 1.2 || h(x, z, 2) < 0.6) put(x, 0, z, pal[Math.floor(h(x, z, 3) * pal.length)]);
          for (let k = 1; k <= 16; k++) { const b = quiet(() => dim.getBlock(at(x, -k, z))); if (!b || !(b.isAir || b.isLiquid || SOFT.test(b.typeId))) break; if (k < 16 - Math.max(0, d - R + 6) * 2) b.setType(mc(base)); }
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
  const R0 = s.mini ? 6 : s.r ?? 16, floats = s.kind === "airship";
  const tries = s.mini ? [[0, 0], [18, 6], [-14, 16]] : [[0, 0], [34, 10], [-30, 26], [12, -38], [-22, -34]];
  let why;
  for (const [a, b] of tries) { try { y = survey(dim, s.x + a, s.z + b, R0); } catch (e) { return false; } if (y === undefined) { return false; } if (floats && y !== "used") { const q = quiet(() => surface(dim, s.x + a, s.z + b)); if (!q) return false; y = q.location.y; } if (typeof y === "number") { x = s.x + a; z = s.z + b; break; } why = y; }
  if (typeof y !== "number") { if ((why === "steep" || why === "wet") && !s.mini && !s.kind) { const b = surface(dim, s.x, s.z); if (!b) return false; y = b.location.y; } else { if (globalThis.RW_DEBUG) globalThis.RW_WHY = why; flag(s.key, s.mini ? 1 : `${s.x},-999,${s.z}`); return false; } }
  busy.add(s.key);
  const at = { ...s, x, y, z };
  flag(s.key, s.mini ? 1 : `${x},${y},${z}`);
  system.runJob((function* () { try { if (s.kind) yield* KINDS[s.kind].make(kit(dim, s, x, y, z)); else yield* raise(dim, at, y); } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] build " + e + e.stack); } busy.delete(s.key); if (done) done(at); })());
  return at;
}
export function forget(s) { world.setDynamicProperty(s.key, undefined); }
const loaded = (dim, x, z, r) => { try { return [[-r, -r], [r, -r], [-r, r], [r, r], [0, 0]].every(([a, b]) => { const t = dim.getTopmostBlock({ x: x + a, z: z + b }); return t && t.typeId && t.location.y < dim.heightRange.max - 4; }); } catch { return false; } };
let areas = 0, serial = 0;
/** keeps a piece of land loaded while f works on it. At most two at a time: the game allows ten for everyone. */
export function hold(dim, x, z, r, f, ready = () => loaded(dim, x, z, r > 61 ? 71 : Math.min(r, 60))) {
  if (areas >= 2) return false;
  const name = "rwb" + (++serial), cmd = (c) => quiet(() => dim.runCommand(c)); areas++;
  const r1 = cmd(r > 61 ? `tickingarea add ${x - 71} 60 ${z - 71} ${x + 71} 60 ${z + 71} ${name}` : `tickingarea add circle ${x} 80 ${z} ${Math.min(4, Math.ceil(r / 16))} ${name}`); // the big ones look around further for a flat spot: ten chunks square is the most one area may hold
  const end = () => { areas--; cmd("tickingarea remove " + name); };
  let t = 0; const id = system.runInterval(() => { t += 10; let ok1 = false; try { ok1 = ready(); } catch { /* not yet */ } if (!ok1 && t < 400) return; system.clearRun(id); if (!ok1) return end(); try { f(end); } catch { end(); } }, 10);
  return !!r1 || true;
}
const greeted = new Map();
const hello = (p, s, title, sub) => { if (greeted.get(p.id) === s.key) return; greeted.set(p.id, s.key); quiet(() => p.onScreenDisplay.setTitle({ translate: title }, { subtitle: { translate: sub }, fadeInDuration: 12, stayDuration: 50, fadeOutDuration: 16 })); quiet(() => p.playSound("beacon.activate", { pitch: 0.7 })); };
const asked = new Map();
export function scout(p) {
  if (p.dimension.id !== "minecraft:overworld") return;
  const a = p.location, home = world.getDefaultSpawnLocation(), dim = p.dimension, now = system.currentTick;
  const go = (s, r) => { if (busy.has(s.key) || (asked.get(s.key) ?? 0) > now) return false; asked.set(s.key, now + 600); return hold(dim, s.x, s.z, r, (end) => { let n = 0; const attempt = () => { const b = build(dim, s, () => later(10, end)); if (!b) { if (n++ < 6 && !flag(s.key)) later(20, attempt); else end(); } }; attempt(); }); };
  const cx = Math.floor(a.x / CELL), cz = Math.floor(a.z / CELL);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = sanctum(cx + i, cz + j), d = Math.hypot(s.x - a.x, s.z - a.z);
    if (s.done) { if (s.y !== -999 && d < 40) for (let k = 0; k < 3; k++) later(k * 10, () => fx(dim, "wisp", { x: s.x + 0.5, y: s.y + 4.2, z: s.z + 0.5 }, s.realm, 1.6)); if (d < 20 && s.y !== -999) hello(p, s, `rw.realm.${s.realm}`, "rw.sanctum"); continue; }
    if (d < 120 && d > 20 && Math.hypot(s.x - home.x, s.z - home.z) > 60 && go(s, 56)) return;
  }
  const px = Math.floor(a.x / SITE), pz = Math.floor(a.z / SITE);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = site(px + i, pz + j); if (!s) continue;
    const d = Math.hypot(s.x - a.x, s.z - a.z);
    if (s.done) { if (d < s.r + 5 && s.y !== -999) hello(p, s, `rw.place.${s.kind}`, `rw.placeof.${s.kind}`); continue; }
    if (d > 130 || d < s.r + 6 || Math.hypot(s.x - home.x, s.z - home.z) < 60) continue;
    if (nearest({ x: s.x, z: s.z }).dist < s.r + 24) { flag(s.key, `${s.x},-999,${s.z}`); continue; }
    if (go(s, s.r > 20 ? 71 : s.r + 40)) return;
  }
  const mx = Math.floor(a.x / MINI), mz = Math.floor(a.z / MINI);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const s = shrine(mx + i, mz + j);
    if (!s || s.done) continue;
    const d = Math.hypot(s.x - a.x, s.z - a.z);
    if (d < 90 && d > 16 && Math.hypot(s.x - home.x, s.z - home.z) > 40) { if (nearest({ x: s.x, z: s.z }).dist < 40 || (nearestSite({ x: s.x, z: s.z })?.dist ?? 99) < 38) { flag(s.key, 1); continue; } if (go(s, 24)) return; }
  }
}
system.runInterval(() => { for (const p of world.getAllPlayers()) quiet(() => scout(p)); }, 30);

// ---- the altar: offer a sigil, and its boss climbs out
export function callBoss(dim, at, realm, p) {
  const id = BOSS_OF[realm];
  if (dim.getEntities({ location: at, maxDistance: 60, families: ["rw_boss"] }).length) { quiet(() => p?.onScreenDisplay.setActionBar({ translate: "rw.busy" })); return false; }
  const c = { x: at.x + 0.5, y: at.y + 0.5, z: at.z + 0.5 };
  sfx(dim, "beacon.activate", c, 2, 0.6);
  for (let i = 0; i < 30; i++) later(i * 1.6, () => { const a = i * 0.7; fx(dim, "burst", V.add(c, { x: Math.cos(a) * (3 - i * 0.08), y: i * 0.12, z: Math.sin(a) * (3 - i * 0.08) }), realm, 1.1); if (i % 6 === 0) { shake(dim, c, 24, 0.2 + i * 0.01, 0.4); sfx(dim, "random.explode", c, 0.4, 0.5); } });
  fx(dim, "vortex", c, realm, 6);
  later(50, () => {
    const f = p && ok(p) ? V.norm({ x: p.location.x - c.x, y: 0, z: p.location.z - c.z }) : { x: 0, y: 0, z: 1 };
    let q = V.add({ x: c.x, y: at.y, z: c.z }, V.mul(f, -7));
    const g = quiet(() => dim.getBlockBelow({ x: q.x, y: at.y + 6, z: q.z }, { maxDistance: 14, includePassableBlocks: false }));
    q.y = g ? g.location.y + 1 : at.y;
    const e = dim.spawnEntity("rw:" + id, q), m = adopt(e);
    e.setRotation({ x: 0, y: V.toYaw(f) }); m.tgt = p; start(m, "rise");
    fx(dim, "ring", V.up(q, 0.2), realm, 8); sfx(dim, "ambient.weather.thunder", q, 2, 0.8);
    for (const u of near(dim, q, 64)) quiet(() => u.onScreenDisplay.setTitle({ translate: `entity.rw:${id}.name` }, { subtitle: { translate: `rw.boss.${id}` }, fadeInDuration: 10, stayDuration: 60, fadeOutDuration: 20 }));
  });
  return true;
}
export function offer(p, block) {
  const inv = p.getComponent("minecraft:inventory").container, it = inv.getItem(p.selectedSlotIndex), m = /^rw:sigil_(\w+)$/.exec(it?.typeId ?? "");
  if (!m) { quiet(() => p.onScreenDisplay.setActionBar({ translate: "rw.altar_help" })); quiet(() => p.playSound("block.enchanting_table.use")); return false; }
  if (!callBoss(p.dimension, block.location, m[1], p)) return false;
  if (p.getGameMode() !== "Creative") { if (it.amount > 1) { it.amount--; inv.setItem(p.selectedSlotIndex, it); } else inv.setItem(p.selectedSlotIndex, undefined); }
  return true;
}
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
    p.onScreenDisplay.setTitle({ translate: "rw.rift_won" }, { fadeInDuration: 5, stayDuration: 50, fadeOutDuration: 15 });
    const r = pick(REALMS); for (const [i, n] of [["rw:essence_star", irnd(3, 5)], [`rw:sigil_${r}`, 1], ["minecraft:diamond", irnd(2, 4)], ["rw:essence_" + pick(REALMS), 3]]) dim.spawnItem(new ItemStack(i, n), a);
    if (Math.random() < 0.3) dim.spawnItem(new ItemStack("rw:wild_heart", 1), a);
  }, 10);
  return true;
}
