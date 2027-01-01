// Rune Gates: every now and then one rises out of the ground near somebody. Behind it stands a tower in a dimension of its own, built anew for every visit:
// clear a floor and the bars to the stairs fall, and at the top, under the open dark, its lord is waiting. Whoever falls in there keeps what they carry.
import { world, system, BlockVolume } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { DATA } from "./data.js";
import { MOBS_OF } from "./realms.js";
import { kit, hold, surface, callBoss } from "./world.js";
import { stair, hang, E, W, S, N } from "./art.js";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx, near, canHit, shake } from "./util.js";
import { mobs, hooks } from "./engine.js";
import { REALMS } from "./loot.js";
import { gain, growth } from "./growth.js";

export const SPIRE = "rw:spire", HIGH = 10, BASE = 40, R = 14, SLOT = 512;
const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k }), mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const bar = (p, t) => quiet(() => p.onScreenDisplay.setActionBar(t)), title = (p, t, s, stay = 50) => quiet(() => p.onScreenDisplay.setTitle(t, { subtitle: s, fadeInDuration: 8, stayDuration: stay, fadeOutDuration: 16 }));
export const spire = () => { try { return world.getDimension(SPIRE); } catch { return undefined; } };
const inside = () => world.getAllPlayers().filter((p) => quiet(() => p.dimension.id) === SPIRE);

/** what each realm builds with: walls, a second and third stone among them, floor, its pattern, trim, light, glass, stairs */
const PAL = {
  gloam: { wall: ["mossy_stone_bricks", "stone_bricks", "mossy_cobblestone"], floor: "polished_andesite", mark: "moss_block", trim: "stripped_dark_oak_log", light: "verdant_froglight", glass: "green_stained_glass", steps: "mossy_stone_brick_stairs", pit: "moss_block", hang: "lantern" },
  frost: { wall: ["packed_ice", "stone_bricks", "snow"], floor: "smooth_quartz", mark: "dark_prismarine", trim: "quartz_pillar", light: "sea_lantern", glass: "light_blue_stained_glass", steps: "quartz_stairs", pit: "blue_ice", hang: "soul_lantern" },
  sun: { wall: ["cut_sandstone", "smooth_sandstone", "sandstone"], floor: "smooth_sandstone", mark: "cut_copper", trim: "chiseled_sandstone", light: "ochre_froglight", glass: "yellow_stained_glass", steps: "smooth_sandstone_stairs", pit: "red_sandstone", hang: "lantern" },
  deep: { wall: ["deepslate_bricks", "deepslate_tiles", "cracked_deepslate_bricks"], floor: "deepslate_tiles", mark: "amethyst_block", trim: "polished_deepslate", light: "pearlescent_froglight", glass: "purple_stained_glass", steps: "deepslate_brick_stairs", pit: "amethyst_block", hang: "soul_lantern" },
  ember: { wall: ["polished_blackstone_bricks", "basalt", "smooth_basalt"], floor: "polished_blackstone", mark: "gilded_blackstone", trim: "chiseled_polished_blackstone", light: "shroomlight", glass: "red_stained_glass", steps: "polished_blackstone_brick_stairs", pit: "magma", hang: "lantern" },
  star: { wall: ["purpur_block", "end_bricks", "purpur_block"], floor: "end_bricks", mark: "amethyst_block", trim: "quartz_bricks", light: "pearlescent_froglight", glass: "magenta_stained_glass", steps: "purpur_stairs", pit: "amethyst_block", hang: "soul_lantern" },
};
const LORDS = { gloam: ["eldroot", "silkhara", "vythra"], frost: ["skarn", "morvane", "hrimvald", "pelagyr", "tempesta"], sun: ["khepra", "brasshorn", "terravok"], deep: ["ossuron", "nocthar", "umbrath", "nyxoth"], ember: ["ignarok"], star: ["astraeon", "aurelwyn"] };
/** how the floors are strung together. 1 is for beginners */
const PLAN = { 1: ["hall", "A", "elite"], 2: ["hall", "A", "rest", "B", "elite"], 3: ["hall", "A", "elite", "rest", "B", "hall"] }, MIDDLE = ["leap", "maze", "runes"];

// ---- building. u counts from the side you arrive on (+) to the side with the stairs up (-)
const sideOf = (k) => (k % 2 ? 1 : -1); // where the stairs of floor k are, along x
const put3 = (c, x, y, z, id) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) c.put(x + a, y, z + b, id); };
function* shell(c, k, pal, type) {
  const Y = k * HIGH, s = sideOf(k), a = -s, open = k > 0, pit = type === "leap", wall = (x, y, z) => pal.wall[c.h(x * 3 + y, z * 5 - y, 7) < 0.62 ? 0 : c.h(x + y, z - y * 2, 9) < 0.6 ? 1 : 2];
  for (let x = -R; x <= R; x++) {
    for (let z = -R; z <= R; z++) {
      const e = Math.max(Math.abs(x), Math.abs(z)), u = x * a; if (open && u >= 11 && u <= 13 && z >= 0 && z <= 4) continue; // the stairs come up here
      if (pit && inPit(u, z)) { for (let y = -3; y <= 0; y++) if (c.at(x, Y + y, z) !== "air") c.put(x, Y + y, z, "air"); c.put(x, Y - 4, z, c.h(x, z, 3) < 0.3 ? pal.light : pal.pit); continue; }
      const d = Math.hypot(x, z), ring = Math.abs(d - 8) < 0.6 || Math.abs(d - 3) < 0.5, lamp = (Math.abs(x) === 7 && Math.abs(z) === 7) || (x === 0 && Math.abs(z) === 11);
      c.put(x, Y, z, e === R ? pal.trim : lamp ? pal.light : ring ? pal.mark : pal.floor);
    }
    yield;
  }
  if (pit) for (let y = -3; y <= -1; y++) for (let x = -R; x <= R; x++) { for (let z = -R; z <= R; z++) { const u = x * a; if (!inPit(u, z) && (inPit(u - 1, z) || inPit(u + 1, z) || inPit(u, z - 1) || inPit(u, z + 1))) c.put(x, Y + y, z, wall(x, y, z)); } }
  for (let y = 1; y < HIGH; y++) {
    for (let i = -R; i <= R; i++) for (const [x, z] of [[i, -R], [i, R], [-R, i], [R, i]]) {
      const col = Math.abs(i) === R || Math.abs(i) === 7, win = !col && Math.abs(Math.abs(i) - 3) <= 1 && y >= 4 && y <= 7;
      c.put(x, y + Y, z, col ? pal.trim : win ? (Math.abs(Math.abs(i) - 3) === 1 && y === 7 ? wall(x, y, z) : pal.glass) : y === HIGH - 1 ? pal.trim : wall(x, y, z));
    }
    yield;
  }
  // outside: a ledge round every floor, heavier corners with a light in them. inside: half columns along the walls
  for (let i = -R - 1; i <= R + 1; i++) for (const [x, z] of [[i, -R - 1], [i, R + 1], [-R - 1, i], [R + 1, i]]) c.put(x, Y, z, pal.trim);
  for (const x of [-1, 1]) for (const z of [-1, 1]) for (let y = 1; y < HIGH; y++) { c.put(x * (R + 1), Y + y, z * (R + 1), y === 5 ? pal.light : pal.wall[0]); c.put(x * (R + 1), Y + y, z * R, pal.wall[1]); c.put(x * R, Y + y, z * (R + 1), pal.wall[1]); } yield;
  if (type !== "maze" && type !== "leap") for (const [x, z, p, q] of [[-7, -13, 0, 1], [7, -13, 0, 1], [0, -13, 0, 1], [0, 13, 0, -1], [7 * a, 13, 0, -1], [13 * a, 9, -a, 0], [13 * a, -7, -a, 0]]) { for (let y = 1; y < HIGH; y++) c.put(x, Y + y, z, y === 1 || y === HIGH - 1 ? pal.trim : y === 4 ? pal.light : pal.wall[0]); stair(c, x + p, Y + HIGH - 1, z + q, pal.steps, p ? (p > 0 ? W : E) : q > 0 ? N : S, true); }
  // the way up, behind bars
  for (let z = -1; z <= 13; z++) for (let y = 1; y < HIGH; y++) { const gate = z >= 10 && z <= 12 && y <= 3; c.put(s * 10, Y + y, z, gate ? "iron_bars" : y === HIGH - 1 || z === 9 || z === 13 ? pal.trim : wall(s * 10, y, z)); }
  for (let x = 11; x <= 13; x++) { for (let y = 1; y < HIGH; y++) c.put(s * x, Y + y, -1, wall(x, y, -1)); for (let i = 0; i < 10; i++) { for (let y = 1; y <= i; y++) c.put(s * x, Y + y, 9 - i, y === i ? pal.floor : pal.wall[0]); stair(c, s * x, Y + 1 + i, 9 - i, pal.steps, N); } yield; }
  c.put(s * 12, Y + 5, 13, pal.light); c.put(s * 12, Y + 6, -1, pal.light);
  if (open) { for (let z = 1; z <= 5; z++) c.put(a * 10, Y + 1, z, "iron_bars"); for (let x = 10; x <= 13; x++) c.put(a * x, Y + 1, 5, "iron_bars"); }
  for (const [x, z] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) if (type !== "maze") hang(c, x, Y + HIGH - 1, z, 2, pal.hang);
}
const inPit = (u, z) => Math.abs(z) <= 13 && u >= -9 && u <= 9 && !(u <= -6 && z >= 9);
const STONES = [[6, -4], [6, -8], [2, -9], [-2, -7], [-6, -8], [-7, -4], [-3, -2], [1, -1], [5, 1], [5, 5], [1, 7], [-3, 6]], SHY = [2, 5, 8, 10];
const PADS = [[5, -8, "red"], [-5, -8, "blue"], [-5, 5, "green"], [5, 8, "yellow"]], TONE = [0.6, 0.8, 1, 1.25], HUE = ["ember", "water", "gloam", "gold"];
const ROOMS = {
  *hall(c, Y, a, f, run, pal) {
    for (const [u, z] of [[6, -6], [-5, -6], [5, 9], [-5, 5]]) { for (let y = 1; y <= 5; y++) c.put(u * a, Y + y, z, y === 1 || y === 5 ? pal.trim : pal.wall[0]); for (const [x, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { c.put(u * a + x, Y + 5, z + q, pal.wall[1]); } c.put(u * a, Y + 6, z, pal.light); yield; }
  },
  *elite(c, Y, a, f, run, pal) {
    for (let i = 0; i < 12; i++) { const g = (i / 12) * 6.283, x = Math.round(Math.cos(g) * 8), z = Math.round(Math.sin(g) * 8); if (x * a < -7 && z > 7) continue; c.put(x, Y + 1, z, pal.trim); c.put(x, Y + 2, z, i % 3 ? pal.wall[1] : pal.light); yield; }
  },
  *rest(c, Y, a, f, run, pal) {
    for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) { const e = Math.max(Math.abs(x), Math.abs(z)); c.put(x, Y + 1, z, e === 2 ? pal.trim : "water"); } for (let y = 1; y <= 3; y++) c.put(0, Y + y, 0, y === 3 ? pal.light : pal.trim); yield;
    for (const [u, z] of [[-4, -9], [4, -9]]) { c.put(u * a, Y + 1, z, "campfire"); for (const q of [-1, 1]) stair(c, u * a + q * 2, Y + 1, z, pal.steps, q > 0 ? E : W); } yield;
    c.chest(0, Y + 1, -11, run.realm, true); if (Math.random() < 0.35) c.mimic(-6 * a, Y + 1, -11); else c.chest(-6 * a, Y + 1, -11, run.realm, false);
  },
  *leap(c, Y, a, f, run, pal) { for (let i = 0; i < STONES.length; i++) { const [u, z] = STONES[i]; put3(c, u * a, Y, z, SHY.includes(i) ? pal.glass : i % 2 ? pal.trim : pal.floor); for (let y = -3; y < 0; y++) if (!SHY.includes(i)) c.put(u * a, Y + y, z, pal.wall[0]); yield; } put3(c, -7 * a, Y, -12, pal.mark); c.chest(-7 * a, Y + 1, -12, run.realm, true); },
  *maze(c, Y, a, f, run, pal) { // cells of three with a wall between, and something that has to be found
    const U = (i) => 11 - 4 * i, Z = (j) => -11 + 4 * j, seen = new Set(), cut = new Set(), blocked = (i, j) => i === 0 && (j === 3 || j === 4), id = (i, j) => i + "," + j;
    const go = [[4, 5]]; seen.add(id(4, 5)); let last, deep = 0;
    while (go.length) { const [i, j] = go[go.length - 1], n = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([p, q]) => [i + p, j + q]).filter(([p, q]) => p >= 0 && p < 5 && q >= 0 && q < 6 && !blocked(p, q) && !seen.has(id(p, q))); if (!n.length) { go.pop(); continue; } const t = pick(n); seen.add(id(...t)); cut.add(id(i + t[0], j + t[1]) + (i === t[0] ? "z" : "u")); go.push(t); if (go.length > deep && Math.hypot(t[0], t[1] - 2) > 2) { deep = go.length; last = t; } }
    const wallAt = (u, z) => { for (let y = 1; y <= 4; y++) c.put(u * a, Y + y, z, y === 4 ? pal.trim : pal.wall[c.h(u * 3 + y, z, 7) < 0.7 ? 0 : 1]); };
    for (let i = 0; i < 5; i++) for (let j = 0; j < 6; j++) { if (blocked(i, j)) continue; const u = U(i), z = Z(j);
      if (i < 4) { for (let k = -1; k <= 2; k++) { if (z + k > 13 || (i === 0 && blocked(0, j + (k === 2 ? 1 : 0)))) continue; if (k === 2 || !cut.has(id(2 * i + 1, 2 * j) + "u")) wallAt(u - 2, z + k); } } else for (let k = -1; k <= 2; k++) if (k === 2 || (j !== 1 && j !== 5)) wallAt(u - 2, z + k);
      if (j < 5) { if (!cut.has(id(2 * i, 2 * j + 1) + "z")) for (let k = -1; k <= 1; k++) if (!(i === 0 && j === 2)) wallAt(u + k, z + 2); } else for (let k = -1; k <= 1; k++) if (i !== 2) wallAt(u + k, z + 2);
      yield; }
    last ??= [2, 0]; f.key = { x: U(last[0]) * a, z: Z(last[1]) }; c.put(f.key.x, Y + 1, f.key.z, pal.trim); c.put(f.key.x, Y + 2, f.key.z, pal.light);
    const spots = [...seen].map((q) => q.split(",").map(Number)).filter(([i, j]) => id(i, j) !== id(...last) && !(i === 0 && j === 2)); const ch = spots.splice(irnd(0, spots.length - 1), 1)[0]; c.chest(U(ch[0]) * a, Y + 1, Z(ch[1]), run.realm, false); f.cells = spots.map(([i, j]) => [U(i) * a, Z(j)]);
  },
  *runes(c, Y, a, f, run, pal) {
    for (const [u, z, hue] of PADS) { put3(c, u * a, Y, z, hue + "_concrete"); c.put(u * a, Y, z, pal.light); for (const [x, q] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) c.put(u * a + x, Y + 1, z + q, pal.trim); yield; }
    for (let y = 1; y <= 3; y++) c.put(0, Y + y, 0, y === 3 ? pal.light : pal.trim); for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) c.put(x, Y + 1, z, pal.wall[0]);
  },
};
function* crownOf(c, k, pal) { // the top: a wide round floor under the open dark, broken columns, fires along the edge
  const Y = k * HIGH, a = -sideOf(k), Q = 21;
  for (let x = -Q; x <= Q; x++) {
    for (let z = -Q; z <= Q; z++) {
      const d = Math.hypot(x, z); if (d > Q + 0.4 || (x * a >= 11 && x * a <= 13 && z >= 0 && z <= 4)) continue;
      c.put(x, Y, z, d > Q - 1.2 ? pal.trim : Math.abs(d - 14) < 0.7 || Math.abs(d - 5) < 0.6 ? pal.mark : (Math.abs(x) === Math.abs(z) && d > 5 && d < 14) ? pal.trim : Math.abs(d - 9.5) < 0.5 && (x + z) % 5 === 0 ? pal.light : pal.floor);
      for (let y = 1; y <= 4; y++) if (d < Q - y * 2.6 && d > R - 1) c.put(x, Y - y, z, pal.wall[Math.floor(c.h(x + y, z, 7) * 3)]);
      if (d > Q - 0.6) { c.put(x, Y + 1, z, pal.trim); if ((x * 7 + z * 13) % 4 === 0) c.put(x, Y + 2, z, pal.wall[1]); }
    }
    yield;
  }
  for (let i = 0; i < 10; i++) { const g = (i / 10) * 6.283 + 0.3, x = Math.round(Math.cos(g) * 18), z = Math.round(Math.sin(g) * 18), H = 4 + Math.floor(c.h(i, 3, 5) * 8); for (let y = 1; y <= H; y++) for (const [p, q] of [[0, 0], [1, 0], [0, 1], [1, 1]]) if (y < H || c.h(i + p, q, 6) < 0.5) c.put(x + p, Y + y, z + q, y === 1 ? pal.trim : pal.wall[Math.floor(c.h(x + y, z + p, 7) * 3)]); if (i % 2) { c.put(x, Y + H, z, pal.light); } yield; }
  for (let z = 1; z <= 5; z++) c.put(a * 10, Y + 1, z, "iron_bars"); for (let x = 10; x <= 14; x++) c.put(a * x, Y + 1, 5, "iron_bars"); for (let z = 1; z <= 5; z++) c.put(a * 14, Y + 1, z, "iron_bars");
}

// ---- a visit
const runs = new Map(); // slot -> run
const closing = new Set(); // slots being swept
let clock = 0; // counts in fives, so that every beat below falls on it
const clearKey = (i) => "rw:tower" + i;
function* wipe(dim, x0) { for (let y = BASE - 6; y < BASE + 7 * HIGH + 20; y += 8) for (let x = -24; x < 24; x += 16) { for (let z = -24; z < 24; z += 16) { quiet(() => dim.fillBlocks(new BlockVolume({ x: x0 + x, y, z }, { x: x0 + x + 15, y: y + 7, z: z + 15 }), "minecraft:air")); } yield; } }
export const powerOf = (ps) => { const l = Math.max(1, ...ps.map((p) => quiet(() => growth(p).l) ?? 1)); return l < 8 ? 1 : l < 18 ? 2 : 3; };
export function raiseTower(realm, tier, done) {
  const dim = spire(); if (!dim) return; let slot = 0; while (runs.has(slot) || closing.has(slot)) slot++; if (slot > 3) return;
  const mid = [...MIDDLE].sort(() => Math.random() - 0.5), list = PLAN[tier].map((t) => (t === "A" ? mid[0] : t === "B" ? mid[1] : t)), easy = LORDS[realm].filter((id) => DATA[id].bars <= 3);
  const run = { slot, realm, tier, x: slot * SLOT, dim, boss: pick(tier === 1 && easy.length ? easy : LORDS[realm]), floors: [], ready: -1, state: "up", empty: clock, been: new Set() };
  list.forEach((t, k) => run.floors.push({ k, t, y: BASE + k * HIGH, a: -sideOf(k), s: "new", mobs: [], n: 0 })); run.floors.push({ k: list.length, t: "crown", y: BASE + list.length * HIGH, a: -sideOf(list.length), s: "new", mobs: [], n: 0 });
  runs.set(slot, run); const pal = PAL[realm];
  const ready = () => [[-24, -24], [24, 24], [-24, 24], [24, -24], [0, 0]].every(([a, b]) => !!dim.getBlock({ x: run.x + a, y: BASE, z: b })?.typeId);
  const go = hold(dim, run.x, 0, 48, (end) => system.runJob((function* () {
    try {
      const c = run.c = kit(dim, { nat: "stone" }, run.x, BASE, 0);
      if (world.getDynamicProperty(clearKey(slot))) for (const e of quiet(() => dim.getEntities({ location: { x: run.x, y: BASE + 30, z: 0 }, maxDistance: 120 })) ?? []) if (e.typeId !== "minecraft:player") quiet(() => e.remove());
      yield* wipe(dim, run.x); world.setDynamicProperty(clearKey(slot), 1);
      for (const f of run.floors) {
        if (f.t === "crown") yield* crownOf(c, f.k, pal); else { yield* shell(c, f.k, pal, f.t); yield* ROOMS[f.t](c, f.k * HIGH, f.a, f, run, pal); }
        run.ready = f.k; if (f.k === 0) done?.(run);
      }
    } catch (e) { if (globalThis.RW_DEBUG) console.error("[rw] tower " + e + e.stack); run.state = "broken"; }
    end();
  })()), ready, () => { run.state = "broken"; runs.delete(slot); });
  if (!go) { runs.delete(slot); return; }
  return run;
}
const spot = (run, f) => (f.k ? { x: run.x + 12 * f.a + 0.5, y: f.y + 1.1, z: -1.5 } : { x: run.x + 0.5, y: f.y + 1.1, z: -10.5 });
const keep = (on) => { // nobody loses their things in there: the rule is borrowed while someone is inside, and put back afterwards
  const k = world.getDynamicProperty("rw:rule"); if (on && k === undefined) { world.setDynamicProperty("rw:rule", quiet(() => world.gameRules.keepInventory) ?? false); quiet(() => { world.gameRules.keepInventory = true; }); } else if (!on && k !== undefined) { quiet(() => { world.gameRules.keepInventory = k; }); world.setDynamicProperty("rw:rule", undefined); }
};
export function enter(p, run) {
  const l = p.location, f = run.floors[Math.min(run.top ?? 0, run.ready)]; p.setDynamicProperty("rw:tback", JSON.stringify({ x: l.x, y: l.y, z: l.z, d: p.dimension.id })); keep(true); run.been.add(p.id); run.empty = clock;
  flash(p); p.addEffect("resistance", 60, { amplifier: 4, showParticles: false }); p.teleport(spot(run, f), { dimension: run.dim, facingLocation: { x: run.x, y: f.y + 1.6, z: 0 } });
  later(16, () => { title(p, mix("§d", tr(`rw.tower.${run.realm}`)), tr("rw.tower.sub", [String(run.floors.length)]), 60); quiet(() => p.playSound("beacon.activate", { pitch: 0.5 })); });
}
export function goHome(p) {
  let b; try { b = JSON.parse(p.getDynamicProperty("rw:tback")); } catch { /* none */ } const h = world.getDefaultSpawnLocation(), to = b ?? { x: h.x + 0.5, y: h.y > 300 ? 200 : h.y, z: h.z + 0.5, d: "overworld" }; if (!b) quiet(() => p.addEffect("slow_falling", 600, { showParticles: false }));
  flash(p); quiet(() => p.addEffect("resistance", 60, { amplifier: 4, showParticles: false })); quiet(() => p.teleport(to, { dimension: world.getDimension(to.d) })); later(4, () => ok(p) && flash(p));
}
const flash = (p) => { fx(p.dimension, "burst", V.up(p.location, 1), "deep", 4); fx(p.dimension, "ring", V.up(p.location, 0.2), "deep", 3); sfx(p.dimension, "mob.endermen.portal", p.location, 1, 0.6); };

const foes = (run, f, list) => { for (const [id, x, z, champ] of list) { const at = { x: run.x + x + 0.5, y: f.y + 1.2, z: z + 0.5 }; fx(run.dim, "vortex", at, run.realm, 2); later(14, () => { if (run.state === "gone") return; fx(run.dim, "burst", at, run.realm, 2); const e = run.c.mob(id, x, f.k * HIGH + 1, z, champ); if (e) { f.mobs.push(e); const m = mobs.get(e.id), t = near(run.dim, at, 30)[0]; if (m && t) m.tgt = t; } }); } f.wait = clock + 30; f.since = clock; };
const around = (f, n, r = 7) => Array.from({ length: n }, (_, i) => { const g = ((i + rnd(0, 0.4)) / n) * 6.283, q = rnd(r * 0.5, r); return [Math.round(Math.cos(g) * q), Math.round(Math.sin(g) * q)]; });
const gone = (e) => !ok(e) || mobs.get(e.id)?.dead !== undefined;
const some = (run) => pick(MOBS_OF[run.realm] ?? ["starjelly"]);
function unbar(run, f) { // the bars fall one by one
  if (f.s === "open") return; f.s = "open"; const s = -f.a, c = run.c, at = { x: run.x + s * 9 + 0.5, y: f.y + 2, z: 11.5 }; let n = 0;
  for (let y = 3; y >= 1; y--) for (let z = 10; z <= 12; z++) later(6 + n++ * 3, () => { c.put(s * 10, f.k * HIGH + y, z, "air"); fx(run.dim, "burst", { x: run.x + s * 10 + 0.5, y: f.y + y + 0.5, z: z + 0.5 }, run.realm, 1); sfx(run.dim, "random.anvil_land", at, 0.4, 1.4 + n * 0.04); });
  for (const p of here(run, f)) { title(p, tr("rw.tower.clear"), tr("rw.tower.up"), 30); gain(p, 10 + run.tier * 6); } sfx(run.dim, "random.levelup", at, 1, 0.8);
}
const here = (run, f) => run.dim.getPlayers().filter((p) => Math.abs(p.location.x - run.x) < 40 && p.location.y > f.y - 5 && p.location.y < f.y + (f.t === "crown" ? 60 : HIGH - 1));
const START = {
  hall(run, f) { f.n = run.tier > 1 ? 3 : 2; f.wave = 0; },
  elite(run, f) { const l = around(f, 2 + run.tier, 8).map(([x, z]) => [some(run), x, z]); l.push([some(run), 0, 0, true]); if (run.tier > 2) l.push([some(run), 2, 3, true]); foes(run, f, l); },
  rest(run, f) { later(20, () => unbar(run, f)); },
  maze(run, f) { foes(run, f, f.cells.sort(() => Math.random() - 0.5).slice(0, 2 + run.tier).map(([x, z]) => [some(run), x, z])); },
  leap() {}, runes(run, f) { f.say = Array.from({ length: 2 + run.tier }, () => irnd(0, 3)); f.at = -1; f.show = clock + 30; },
  crown(run, f) { later(20, () => { if (!callBoss(run.dim, { x: run.x, y: f.y + 1, z: -4 }, run.boss, here(run, f)[0], { here: true })) f.s = "new"; }); },
};
const RUN = {
  hall(run, f, t) { if (f.wait > t || f.mobs.some((e) => !gone(e))) return; if (f.wave >= f.n) return unbar(run, f); f.wave++; for (const p of here(run, f)) bar(p, tr("rw.tower.wave", [String(f.wave), String(f.n)])); foes(run, f, around(f, 2 + run.tier + Math.min(2, here(run, f).length - 1) + (f.wave > 1 ? 1 : 0)).map(([x, z], i) => [some(run), x, z, i === 0 && f.wave === f.n])); },
  elite(run, f, t) { if (f.wait <= t && f.mobs.every(gone)) unbar(run, f); },
  maze(run, f, t, ps) { const k = { x: run.x + f.key.x + 0.5, y: f.y + 2.6, z: f.key.z + 0.5 }; if (t % 10 === 0) { fx(run.dim, "wisp", k, "gold", 2); fx(run.dim, "glint", V.up(k, 0.6), "gold", 1.4); } if (ps.some((p) => V.dist(p.location, k) < 2.6)) { run.c.put(f.key.x, f.k * HIGH + 2, f.key.z, "air"); fx(run.dim, "burst", k, "gold", 4); sfx(run.dim, "random.totem", k, 0.5, 1.4); unbar(run, f); } else if (t % 60 === 0) for (const p of ps) bar(p, tr("rw.tower.maze")); },
  leap(run, f, t, ps) {
    const c = run.c, pal = PAL[run.realm], on = Math.floor(t / 50) % 3; if (f.beat !== on) { f.beat = on; SHY.forEach((i, n) => { const [u, z] = STONES[i], hide = (n + on) % 3 === 0; put3(c, u * f.a, f.k * HIGH, z, hide ? "air" : pal.glass); if (hide) fx(run.dim, "burst", { x: run.x + u * f.a + 0.5, y: f.y + 1, z: z + 0.5 }, run.realm, 1.6); }); }
    if (t % 50 >= 35) SHY.forEach((i, n) => { if ((n + on + 1) % 3 === 0) { const [u, z] = STONES[i]; fx(run.dim, "warn", { x: run.x + u * f.a + 0.5, y: f.y + 1.1, z: z + 0.5 }, "red", 1.6, { t: 0.3 }); } });
    for (const p of ps) { const u = (p.location.x - run.x - 0.5) * f.a; if (p.location.y < f.y - 1 && inPit(u, p.location.z - 0.5)) { quiet(() => p.applyDamage(4)); flash(p); p.teleport(spot(run, f), { dimension: run.dim }); bar(p, tr("rw.tower.slip")); } else if (u < -5.4 && p.location.z > 8.6 && p.isOnGround) return unbar(run, f); } if (t % 80 === 0) for (const p of ps) bar(p, tr("rw.tower.leap"));
  },
  runes(run, f, t, ps) {
    const lit = (i, big) => { const [u, z] = PADS[i], q = { x: run.x + u * f.a + 0.5, y: f.y + 1.2, z: z + 0.5 }; fx(run.dim, "ring", q, HUE[i], big ? 4 : 3); fx(run.dim, "burst", V.up(q, 0.6), HUE[i], big ? 3 : 2); fx(run.dim, "burst", { x: run.x + 0.5, y: f.y + 4.4, z: 0.5 }, HUE[i], 2.4); sfx(run.dim, "note.bell", q, 1.6, TONE[i]); };
    if (f.show !== undefined) { if (t < f.show) return; f.at++; if (f.at < f.say.length) { lit(f.say[f.at], true); f.show = t + 16; } else { f.show = undefined; f.at = 0; f.on = new Map(); for (const p of ps) bar(p, tr("rw.tower.turn")); } return; }
    for (const p of ps) { const i = PADS.findIndex(([u, z]) => Math.abs(p.location.x - run.x - 0.5 - u * f.a) < 1.5 && Math.abs(p.location.z - 0.5 - z) < 1.5), was = f.on.get(p.id) ?? -1; f.on.set(p.id, i); if (i < 0 || i === was) continue;
      if (i === f.say[f.at]) { lit(i); f.at++; if (f.at >= f.say.length) return unbar(run, f); bar(p, mix("§a", `${f.at} / ${f.say.length}`)); }
      else { sfx(run.dim, "note.bass", p.location, 1.6, 0.5); fx(run.dim, "burst", V.up(p.location, 1), "red", 3); bar(p, tr("rw.tower.wrong")); f.at = -1; f.show = t + 50; if (f.mobs.filter((e) => !gone(e)).length < 3) foes(run, f, around(f, 2, 6).map(([x, z]) => [some(run), x, z])); return; } }
    if (t % 300 === 0) { f.at = -1; f.show = t + 10; }
  },
  rest() {},
  crown(run, f) { for (const m of mobs.values()) if (m.d.boss && !m.pet && m.id === run.boss && ok(m.e) && m.dead === undefined && m.dim.id === SPIRE) { const l = m.e.location; if (Math.hypot(l.x - run.x, l.z) > 19 || l.y < f.y - 2) quiet(() => { m.e.teleport({ x: run.x + 0.5, y: f.y + 1.2 + (m.d.hover || 0), z: 0.5 }); fx(run.dim, "burst", m.e.location, run.realm, 4); }); } }, // its lord stays on the floor
};
hooks.death.push((m) => { // its lord has fallen
  if (m.pet || !m.d.boss || quiet(() => m.dim.id) !== SPIRE) return; const run = [...runs.values()].find((r) => Math.abs(m.e.location.x - r.x) < 60 && m.id === r.boss); if (!run || run.won) return; run.won = true; const f = run.floors[run.floors.length - 1], c = run.c, y = f.k * HIGH + 1;
  for (const p of here(run, f)) { title(p, tr("rw.tower.won"), tr("rw.tower.won_sub"), 80); gain(p, 60 * run.tier); p.playSound("random.totem", { pitch: 0.8, volume: 0.6 }); }
  later(60, () => { for (const x of [-3, 0, 3]) { if (x && run.tier < 2 && x > 0) continue; c.chest(x, y, 9, run.realm, true); fx(run.dim, "burst", { x: run.x + x + 0.5, y: f.y + 2, z: 9.5 }, "gold", 3); } });
});
/** rings that lead out: at the start, where you rest, and at the top once its lord is down */
const EXIT = (run) => run.floors.filter((f) => f.k === 0 || f.t === "rest" || (f.t === "crown" && run.won)).map((f) => (f.t === "crown" ? { x: run.x + 0.5, y: f.y + 1, z: 14.5 } : f.t === "rest" ? { x: run.x + 8 * f.a + 0.5, y: f.y + 1, z: -4.5 } : { x: run.x - 10.5, y: f.y + 1, z: -10.5 }));
const standing = new Map();
system.runInterval(() => {
  const t = (clock += 5), ps = inside(); if (t % 20 === 0) keep(ps.length > 0);
  for (const p of ps) if (![...runs.values()].some((r) => r.state !== "gone" && Math.abs(p.location.x - r.x) < 60)) { if (!p.rwOut || t - p.rwOut > 60) { p.rwOut = t; goHome(p); } } // the world was closed meanwhile: the tower is gone
  for (const run of [...runs.values()]) {
    if (run.ready < 0) { if (run.state === "broken") runs.delete(run.slot); continue; }
    const mine = ps.filter((p) => Math.abs(p.location.x - run.x) < 60); if (mine.length) run.empty = t;
    if (t - run.empty > (run.been.size ? 2400 : 3600) && run.ready >= run.floors.length - 1) { close(run); continue; }
    for (const p of mine) { const l = p.location, d = Math.hypot(l.x - run.x, l.z), k = Math.min(run.floors.length - 1, Math.max(0, Math.floor((l.y - BASE) / HIGH))); if (l.y < BASE - 7 || d > 30) { const f = run.floors[run.top ?? 0]; quiet(() => { p.addEffect("slow_falling", 40, { showParticles: false }); p.teleport(spot(run, f), { dimension: run.dim }); if (canHit(p)) p.applyDamage(4); }); bar(p, tr("rw.tower.slip")); } else if (p.isOnGround && k > (run.top ?? 0) && l.y > run.floors[k].y + 0.8) { run.top = k; } }
    for (const q of EXIT(run)) { if (t % 10 === 0) { fx(run.dim, "ring", V.up(q, 0.15), "sonic", 2.2); fx(run.dim, "trail", V.add(q, { x: Math.cos(t / 9), y: (t % 40) / 18, z: Math.sin(t / 9) }), "sonic", 3); } for (const p of mine) { if (V.dist(p.location, q) > 1.5) continue; const n = (standing.get(p.id) ?? 0) + 1; standing.set(p.id, n); bar(p, tr("rw.tower.leaving")); if (n > 12) { standing.delete(p.id); goHome(p); } } } for (const p of mine) if (!EXIT(run).some((q) => V.dist(p.location, q) <= 1.5)) standing.delete(p.id);
    for (const f of run.floors) {
      if (f.s === "open" && f.t !== "rest") continue; if (f.k > run.ready) break; const who = here(run, f).filter((p) => p.location.y > f.y + (f.s === "new" ? 0.8 : -5)); if (!who.length) continue;
      if (f.s === "new") { f.s = "on"; START[f.t](run, f); for (const p of who) if (f.t !== "crown") title(p, tr("rw.tower.floor", [String(f.k + 1)]), tr(`rw.tower.${f.t}`), 36); continue; }
      if (f.t === "rest") { if (t % 40 === 0) for (const p of who) if (Math.hypot(p.location.x - run.x, p.location.z) < 6) { quiet(() => p.addEffect("regeneration", 60, { amplifier: 1, showParticles: false })); fx(run.dim, "wisp", V.up(p.location, 1), "sonic", 2); } continue; }
      quiet(() => RUN[f.t](run, f, t, who)); if (f.since && t - f.since > 900 && t % 200 === 0) for (const e of f.mobs) if (!gone(e)) quiet(() => e.teleport({ x: run.x + 0.5, y: f.y + 1.2, z: 3.5 })); // one that got stuck comes to you
    }
  }
}, 5);
function close(run) {
  run.state = "gone"; runs.delete(run.slot); closing.add(run.slot); later(900, () => closing.delete(run.slot)); for (const g of quiet(() => world.getDimension("overworld").getEntities({ type: "rw:gate" })) ?? []) if (gates.get(g.id)?.run === run) sink(g);
  hold(run.dim, run.x, 0, 48, (end) => system.runJob((function* () { for (const e of quiet(() => run.dim.getEntities({ location: { x: run.x, y: BASE + 30, z: 0 }, maxDistance: 120 })) ?? []) if (e.typeId !== "minecraft:player") { mobs.delete(e.id); quiet(() => e.remove()); } yield* wipe(run.dim, run.x); world.setDynamicProperty(clearKey(run.slot), undefined); closing.delete(run.slot); end(); })()), () => !!run.dim.getBlock({ x: run.x + 24, y: BASE, z: 24 })?.typeId && !!run.dim.getBlock({ x: run.x - 24, y: BASE, z: -24 })?.typeId);
}
quiet(() => world.beforeEvents.playerBreakBlock.subscribe((ev) => { if (ev.dimension.id === SPIRE && canHit(ev.player)) ev.cancel = true; }));

// ---- the gates
const gates = new Map(), LIFE = 14400, asked = new Map();
const sink = (e) => { gates.delete(e.id); quiet(() => { e.setProperty("rw:going", true); sfx(e.dimension, "random.explode", e.location, 0.6, 0.5); shake(e.dimension, e.location, 20, 0.2, 1); }); later(60, () => quiet(() => e.remove())); };
export function openGate(dim, at, realm = pick([...REALMS, "star"])) {
  const e = quiet(() => dim.spawnEntity("rw:gate", at)); if (!e) return; e.setDynamicProperty("rw:until", world.getAbsoluteTime() + LIFE); e.setDynamicProperty("rw:realm", realm); quiet(() => e.setRotation({ x: 0, y: irnd(0, 3) * 90 }));
  for (let i = 0; i < 24; i++) later(i * 2, () => { fx(dim, "burst", V.add(at, { x: rnd(-2, 2), y: 0.3, z: rnd(-2, 2) }), realm, 1.6); if (i % 6 === 0) { shake(dim, at, 40, 0.25, 0.5); sfx(dim, "random.explode", at, 0.7, 0.4); } }); later(40, () => { fx(dim, "ring", V.up(at, 0.3), "deep", 8); sfx(dim, "beacon.activate", at, 2, 0.5); });
  for (const p of near(dim, at, 90)) title(p, mix("§d", tr("rw.gate.open")), tr("rw.gate.near"), 60); return e;
}
/** a flat, dry spot some way off */
function gateSpot(p) { const dim = p.dimension, a = p.location; for (let i = 0; i < 14; i++) { const d = V.yaw(rnd(0, 360)), r = rnd(22, 42), x = Math.floor(a.x + d.x * r), z = Math.floor(a.z + d.z * r), ys = [[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]].map(([q, w]) => quiet(() => { const b = surface(dim, x + q, z + w); return b.isLiquid || /planks|brick|glass|door|path|farmland|concrete|wool|rw:|chest|slab|stairs/.test(b.typeId) ? undefined : b.location.y; })); if (ys.some((y) => y === undefined) || Math.max(...ys) - Math.min(...ys) > 1 || Math.abs(ys[0] - a.y) > 16) continue; return { x: x + 0.5, y: Math.max(...ys) + 1, z: z + 0.5 }; } }
async function ask(p, e) {
  const realm = e.getDynamicProperty("rw:realm") ?? "deep", g = gates.get(e.id); if (!spire()) return bar(p, tr("rw.sky.old")); const tier = g.run?.tier ?? powerOf(near(p.dimension, e.location, 16));
  const f = new ActionFormData().title(tr("rw.gate.title")).body(mix("§d", tr(`rw.tower.${realm}`), "§r\n", tr("rw.gate.tier", [String(tier), String(PLAN[tier].length + 1)]), "\n\n", tr("rw.gate.body"))).button(tr("rw.gate.go"), "textures/items/rw/rift_key").button(tr("rw.gate.no"));
  const r = await f.show(p); if (r.canceled || r.selection !== 0 || !ok(p) || !ok(e) || V.dist(p.location, e.location) > 9) return;
  if (g.run && g.run.state !== "gone" && g.run.state !== "broken") { if (g.run.ready >= 0) enter(p, g.run); else bar(p, tr("rw.gate.wait")); return; }
  bar(p, tr("rw.gate.wait")); sfx(p.dimension, "portal.trigger", p.location, 0.5, 0.7); for (let i = 0; i < 12 && !g.run; i++) { g.run = raiseTower(realm, tier, (run) => { if (ok(p) && V.dist(p.location, e.location) < 12) enter(p, run); }); if (!g.run) await system.waitTicks(20); } if (!g.run) bar(p, tr("rw.sky.fail"));
}
let gong = 0;
system.runInterval(() => {
  const dim = world.getDimension("overworld"), now = world.getAbsoluteTime(), t = (gong += 10), all = quiet(() => dim.getEntities({ type: "rw:gate" })) ?? [];
  for (const e of all) {
    if (!gates.has(e.id)) { if (e.getProperty("rw:going")) { quiet(() => e.remove()); continue; } gates.set(e.id, {}); if (e.getDynamicProperty("rw:until") === undefined) { e.setDynamicProperty("rw:until", now + LIFE); e.setDynamicProperty("rw:realm", pick([...REALMS, "star"])); } } // one that somebody summoned
    const g = gates.get(e.id), at = e.location, realm = e.getDynamicProperty("rw:realm"); if (now > e.getDynamicProperty("rw:until") && !(g.run && inside().some((p) => Math.abs(p.location.x - g.run.x) < 60))) { sink(e); continue; }
    for (let k = 0; k < 4; k++) fx(dim, "wisp", V.up(at, rnd(0, 34)), realm, 2.6); if (t % 30 === 0) fx(dim, "vortex", V.up(at, 2.3), realm, 2.2); if (t % 100 === 0) sfx(dim, "portal.portal", at, 0.4, 0.6);
    for (const p of near(dim, V.up(at, 1), 2.4)) { if (asked.get(p.id) === e.id) continue; asked.set(p.id, e.id); ask(p, e).catch(() => {}); } for (const [id, w] of asked) if (w === e.id && !near(dim, at, 5).some((p) => p.id === id)) asked.delete(id);
  }
}, 10);
/** once a minute the dice are thrown. About one gate in half an hour of play, never two at a time */
system.runInterval(() => { const ps = world.getAllPlayers().filter((p) => p.dimension.id === "minecraft:overworld"); if (!ps.length || gates.size || runs.size || globalThis.RW_STILL || !spire() || Math.random() > 0.045 || (world.getDynamicProperty("rw:gated") ?? -1e9) > world.getAbsoluteTime() - 9000) return; const p = pick(ps), at = gateSpot(p); if (!at) return; world.setDynamicProperty("rw:gated", world.getAbsoluteTime()); openGate(p.dimension, at); }, 1200);
world.afterEvents.worldLoad.subscribe(() => later(40, () => keep(inside().length > 0)));
export const tower = { runs, gates, unbar, spot, close, STONES, PADS };
