// Places in the world, all built block by block: a castle, a wizard's tower, an arena, a graveyard, a dragon's nest,
// a fallen titan, an airship, a windmill and a mushroom village. Each is a generator, so a slow device builds it over several ticks.
// c: put(x, y, z, id, states) with y = 0 at the floor, h(x, z, n) a steady random 0..1, chest(x, y, z, realm, big), mob(id, x, y, z, champion)
const mix = (c, list) => (x, y, z) => list[Math.floor(c.h(x * 3 + y, z * 5 - y, 7) * list.length)];
const box = (c, x1, y1, z1, x2, y2, z2, f) => { for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) { const b = typeof f === "string" ? f : f(x, y, z); if (b) c.put(x, y, z, b); } };
/** round tower: solid wall, hollow inside, floors every few blocks, a ladder up, narrow windows */
function* tower(c, cx, cz, r, H, wall, o = {}) {
  for (let y = 1; y <= H; y++) {
    const level = (y - 1) % 5 === 0 && y > 1;
    for (let x = -r - 1; x <= r + 1; x++) for (let z = -r - 1; z <= r + 1; z++) {
      const d = Math.hypot(x, z); if (d > r + 0.45) continue;
      const edge = d > r - 0.75, win = edge && y % 5 === 3 && (x === 0 || z === 0);
      c.put(cx + x, y, cz + z, edge ? (win ? "iron_bars" : wall(cx + x, y, cz + z)) : level ? "spruce_planks" : "air");
    }
    if (y % 4 === 0) yield;
  }
  if (o.door) for (let y = 1; y <= 3; y++) for (let k = r - 1; k <= r + 1; k++) c.put(cx + o.door[0] * k, y, cz + o.door[1] * k, "air");
  for (let y = 1; y <= H; y++) c.put(cx + r - 1, y, cz + (r > 3 ? 1 : 0), "ladder", { facing_direction: 4 }); // against the +x wall
  for (let y = 5; y <= H; y += 5) c.put(cx - r + 1, y - 1, cz, "lantern", { hanging: true });
  yield;
  if (o.roof) { for (let k = 0; k <= r * 1.7 + 1; k++) { const q = r + 1.3 - k * 0.62; for (let x = -r - 2; x <= r + 2; x++) for (let z = -r - 2; z <= r + 2; z++) { const d = Math.hypot(x, z); if (d <= q && d > q - 1.5) c.put(cx + x, H + 1 + k, cz + z, o.roof); } } c.put(cx, Math.floor(H + 2 + r * 1.9), cz, o.top ?? "lightning_rod"); }
  else for (let a = 0; a < 24; a++) { const x = Math.round(Math.cos((a / 24) * 6.283) * r), z = Math.round(Math.sin((a / 24) * 6.283) * r); c.put(cx + x, H + 1, cz + z, wall(x, H, z)); if (a % 2) c.put(cx + x, H + 2, cz + z, wall(x, H, z)); }
  yield;
}

function* castle(c) {
  const wall = mix(c, ["stone_bricks", "stone_bricks", "stone_bricks", "stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks", "cobblestone", "stone"]), roof = "deepslate_tiles", W = 19;
  yield* c.floor(24, false, ["cobblestone", "gravel", "grass_block", "coarse_dirt", "stone_bricks", "grass_block"], "cobblestone", 30);
  // curtain wall with a walkway and teeth
  for (let i = -W; i <= W; i++) {
    for (const [x, z] of [[i, -W], [i, W], [-W, i], [W, i]]) {
      const ix = Math.abs(x) === W ? Math.sign(x) : 0, iz = Math.abs(z) === W ? Math.sign(z) : 0;
      for (let y = 1; y <= 8; y++) { c.put(x, y, z, y === 4 && i % 6 === 0 ? "iron_bars" : wall(x, y, z)); if (y <= 6) c.put(x - (iz ? 0 : ix), y, z - iz, wall(x, y, z)); }
      c.put(x - (iz ? 0 : ix) * 2, 6, z - iz * 2, "spruce_slab", { "minecraft:vertical_half": "top" });
      if (i % 2) c.put(x, 9, z, wall(x, 9, z));
      if (i % 6 === 3) c.put(x - (iz ? 0 : ix), 7, z - iz, "torch");
    }
    if (i % 5 === 0) yield;
  }
  for (const [x, z] of [[-W, -W], [W, -W], [-W, W], [W, W]]) yield* tower(c, x, z, 4, 14, wall, { roof, door: [0, z > 0 ? -1 : 1] });
  // gatehouse
  for (const x of [-6, 6]) yield* tower(c, x, W, 3, 12, wall, { door: [0, -1] });
  for (let x = -3; x <= 3; x++) for (let y = 1; y <= 11; y++) for (let z = W - 1; z <= W + 1; z++) { const open = Math.abs(x) <= 2 && y <= 6 - (Math.abs(x) === 2 ? 1 : 0); c.put(x, y, z, open ? (y >= 5 && z === W ? "iron_bars" : "air") : wall(x, y, z)); }
  for (let z = W - 2; z <= W + 5; z++) for (let x = -2; x <= 2; x++) c.put(x, 0, z, "spruce_planks");
  for (let z = 6; z < W - 1; z++) for (let x = -1; x <= 1; x++) c.put(x, 0, z, "polished_andesite");
  yield;
  // the keep: great hall below, treasury above
  const K = [-10, -15, 10, -3];
  for (let y = 1; y <= 15; y++) { for (let x = K[0]; x <= K[2]; x++) for (let z = K[1]; z <= K[3]; z++) { const e = x === K[0] || x === K[2] || z === K[1] || z === K[3]; const win = e && (y === 4 || y === 5 || y === 12) && (z === K[1] || z === K[3] ? Math.abs(x) % 4 === 2 : (z + 40) % 4 === 0); c.put(x, y, z, e ? (win ? "glass_pane" : wall(x, y, z)) : y === 8 ? "spruce_planks" : y === 15 ? "stone_bricks" : "air"); } if (y % 2) yield; }
  for (let x = K[0]; x <= K[2]; x++) for (let z = K[1]; z <= K[3]; z++) { c.put(x, 0, z, (x + z) % 2 ? "polished_andesite" : "polished_deepslate"); const e = x === K[0] || x === K[2] || z === K[1] || z === K[3]; if (e && (x + z) % 2 === 0) c.put(x, 16, z, "stone_bricks"); }
  for (const [x, z] of [[-10, -15], [10, -15], [-10, -3], [10, -3]]) { box(c, x - 1, 1, z - 1, x + 1, 18, z + 1, wall); for (const [a, b] of [[-1, -1], [1, 1], [-1, 1], [1, -1]]) c.put(x + a, 19, z + b, "stone_bricks"); for (let k = 0; k < 4; k++) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (Math.abs(a) + Math.abs(b) <= 2 - k) c.put(x + a, 19 + k, z + b, roof); c.put(x, 21, z, roof); }
  yield;
  box(c, -1, 1, -3, 1, 4, -3, "air"); c.put(-2, 3, -2, "wall_torch".length ? "torch" : "torch"); // the hall door
  box(c, -1, 1, -13, 1, 1, -4, "red_carpet"); box(c, -3, 1, -14, 3, 1, -13, "polished_blackstone"); c.put(0, 2, -14, "gold_block"); c.put(0, 3, -14, "red_wool"); c.put(0, 4, -14, "gold_block"); for (const x of [-1, 1]) { c.put(x, 2, -14, "gold_block"); }
  for (const x of [-6, 6]) { for (let z = -12; z <= -6; z++) { c.put(x, 1, z, "spruce_fence"); c.put(x, 2, z, "brown_carpet"); } for (const z of [-11, -7]) c.put(x, 3, z, "candle", { candles: 2, lit: true }); }
  for (const [x, z] of [[-3, -6], [3, -6], [-3, -11], [3, -11]]) { box(c, x, 1, z, x, 7, z, "stone_bricks"); c.put(x, 6, z, "chiseled_stone_bricks"); }
  for (const z of [-6, -10]) { c.put(0, 7, z, "chain"); c.put(0, 6, z, "lantern", { hanging: true }); }
  box(c, 8, 1, -10, 9, 3, -8, "brick_block"); c.put(8, 1, -9, "campfire"); c.put(8, 2, -9, "air");
  for (let y = 1; y <= 9; y++) c.put(-9, y, -4, "ladder", { facing_direction: 5 });
  yield;
  for (let z = -13; z <= -6; z += 1) for (const x of [9]) { c.put(x, 9, z, "bookshelf"); c.put(x, 10, z, "bookshelf"); c.put(x, 11, z, z % 2 ? "bookshelf" : "candle"); }
  c.put(0, 9, -9, "enchanting_table"); c.put(4, 9, -13, "gold_block"); c.put(5, 9, -13, "raw_gold_block"); c.put(4, 9, -12, "raw_gold_block"); c.put(-6, 9, -13, "anvil"); for (const [x, z] of [[-5, -8], [5, -8], [0, -12]]) { c.put(x, 14, z, "chain"); c.put(x, 13, z, "lantern", { hanging: true }); }
  c.chest(0, 9, -14, "ember", true); c.chest(-3, 9, -14, "deep", true); c.chest(-8, 9, -13, "frost", false); c.mimic(3, 9, -14); c.chest(9, 1, -13, "gloam", false);
  // the yard: well, stalls, practice dummies, hay
  box(c, 9, 1, 5, 13, 1, 9, "cobblestone"); box(c, 10, 1, 6, 12, 1, 8, "water"); for (const [x, z] of [[9, 5], [13, 5], [9, 9], [13, 9]]) box(c, x, 2, z, x, 4, z, "spruce_fence"); box(c, 8, 5, 4, 14, 5, 10, "spruce_planks"); box(c, 9, 6, 5, 13, 6, 9, "spruce_planks"); box(c, 10, 7, 6, 12, 7, 8, "spruce_planks");
  for (const [z, w] of [[3, "red_wool"], [9, "yellow_wool"]]) { box(c, -15, 1, z, -11, 1, z, "barrel"); for (const [x, q] of [[-15, z - 1], [-11, z - 1], [-15, z + 2], [-11, z + 2]]) box(c, x, 1, q, x, 3, q, "spruce_fence"); box(c, -15, 4, z - 1, -11, 4, z + 2, (x) => (x % 2 ? w : "white_wool")); }
  for (const [x, z] of [[-6, 3], [-6, 7], [5, 12]]) { c.put(x, 1, z, "spruce_fence"); c.put(x, 2, z, "hay_block"); c.put(x, 3, z, "carved_pumpkin"); }
  box(c, 13, 1, 13, 15, 2, 15, "hay_block"); c.put(14, 3, 14, "hay_block");
  for (const [x, z] of [[-3, 5], [3, 5], [-3, 13], [3, 13]]) { box(c, x, 1, z, x, 3, z, "cobblestone_wall"); c.put(x, 4, z, "lantern"); }
  yield;
  for (const [id, x, y, z, k] of [["cinderknight", 0, 1, -9, 1], ["cinderknight", -4, 1, -5], ["cinderknight", 4, 1, -5], ["vaultsentinel", 0, 1, 2, 1], ["cinderknight", -4, 1, 14], ["cinderknight", 4, 1, 14], ["gazer", 0, 9, -8], ["cinderimp", -12, 1, 6], ["cinderimp", -8, 1, 9]]) { c.mob(id, x, y, z, k); yield; }
}
function* wizard(c) {
  const wall = mix(c, ["stone_bricks", "polished_blackstone_bricks", "polished_blackstone_bricks", "deepslate_bricks", "deepslate_bricks"]);
  yield* c.floor(10, true, ["grass_block", "moss_block", "podzol", "grass_block"], "cobblestone", 40);
  yield* tower(c, 0, 0, 4, 21, wall, { door: [0, 1] });
  // the wide study on top, held by brackets
  for (let y = 21; y <= 28; y++) { const r = 6.4; for (let x = -7; x <= 7; x++) for (let z = -7; z <= 7; z++) { const d = Math.hypot(x, z); if (d > r + 0.3) continue; const e = d > r - 0.8; if (y === 21) { if (d > 3.6 || !(x === 3 && z === 1)) c.put(x, y, z, "dark_oak_planks"); } else c.put(x, y, z, e ? (y >= 24 && y <= 26 && (Math.abs(x) < 2 || Math.abs(z) < 2) ? "purple_stained_glass" : y === 22 || y === 28 ? "dark_oak_log" : "purple_terracotta") : "air"); } yield; }
  c.put(3, 21, 1, "ladder", { facing_direction: 4 });
  for (let a = 0; a < 8; a++) for (let k = 0; k < 3; k++) c.put(Math.round(Math.cos(a * 0.785) * (4.6 + k * 0.7)), 18 + k, Math.round(Math.sin(a * 0.785) * (4.6 + k * 0.7)), "dark_oak_log");
  for (let k = 0; k <= 13; k++) { const q = 7.6 - k * 0.56; for (let x = -8; x <= 8; x++) for (let z = -8; z <= 8; z++) { const d = Math.hypot(x, z); if (d <= q && d > q - 1.5) c.put(x + Math.round(Math.max(0, k - 8) * 0.5), 29 + k, z, k % 4 === 3 ? "magenta_wool" : "purple_wool"); } if (k % 3 === 0) yield; }
  c.put(3, 43, 0, "sea_lantern");
  for (let a = 0; a < 12; a++) { const x = Math.round(Math.cos(a * 0.5236) * 5), z = Math.round(Math.sin(a * 0.5236) * 5); if (a % 3) { c.put(x, 22, z, "bookshelf"); c.put(x, 23, z, "bookshelf"); } }
  c.put(0, 22, 0, "enchanting_table"); c.put(-2, 22, 2, "brewing_stand"); c.put(0, 28, 0, "chain"); c.put(0, 27, 0, "amethyst_block"); c.put(2, 22, -3, "crafting_table");
  c.chest(-3, 22, -2, "deep", true); c.chest(-2, 7, 0, "frost", false); c.chest(-2, 12, 1, "deep", false);
  for (const [x, z] of [[7, 3], [-6, 6], [5, -7], [-8, -2]]) { const n = 2 + Math.floor(c.h(x, z, 3) * 3); for (let k = 1; k <= n; k++) c.put(x, k, z, "amethyst_block"); }
  for (const [id, x, y, z, k] of [["riftweaver", 0, 1, 8], ["gazer", 1, 23, -1, 1], ["starjelly", 6, 3, 6], ["screech", -1, 12, -1]]) c.mob(id, x, y, z, k);
}
function* arena(c) {
  const wall = mix(c, ["sandstone", "cut_sandstone", "smooth_sandstone", "sandstone", "chiseled_sandstone"]);
  yield* c.floor(23, true, ["sand", "sand", "sandstone", "coarse_dirt"], "sandstone", 18);
  for (let x = -23; x <= 23; x++) { for (let z = -23; z <= 23; z++) {
    const d = Math.hypot(x, z), a = Math.atan2(z, x), gate = Math.abs(x) < 3 && z > 0; if (d < 13.5 || d > 22.6) continue;
    const row = Math.floor((d - 13.5) / 1.6), top = d > 20.8 ? (c.h(Math.round(a * 6), 1, 4) < 0.3 ? 6 : 11) : 2 + row; // seats, then the outer ring, broken in places
    for (let y = 1; y <= top; y++) { if (gate && y <= 5) continue; const arch = d > 20.8 && (y === 3 || y === 4 || y === 8 || y === 9) && Math.abs(Math.sin(a * 10)) > 0.55; if (!arch) c.put(x, y, z, wall(x, y, z)); }
  } if (x % 3 === 0) yield; }
  for (let i = 0; i < 6; i++) { const a = i * 1.047 + 0.5, x = Math.round(Math.cos(a) * 12), z = Math.round(Math.sin(a) * 12); box(c, x, 1, z, x, 3, z, "cut_sandstone"); c.put(x, 4, z, "campfire"); }
  box(c, -2, 1, -2, 2, 1, 2, "smooth_sandstone"); c.put(0, 1, 0, "gold_block"); c.chest(0, 2, 0, "sun", true, ["rw:rift_horn", 2]); c.chest(-17, 4, 0, "sun", false);
  for (const [id, x, y, z, k] of [["tombjackal", 5, 1, 5, 1], ["hoarram", -6, 1, 4], ["dunescorpion", 0, 1, -8], ["needleback", 7, 1, -5], ["sandserpent", -7, 1, -5]]) { c.mob(id, x, y, z, k); yield; }
}
function* graveyard(c) {
  yield* c.floor(16, true, ["podzol", "coarse_dirt", "grass_block", "soul_soil", "gravel"], "dirt", 16);
  for (let i = 0; i < 60; i++) { const a = (i / 60) * 6.283, x = Math.round(Math.cos(a) * 15), z = Math.round(Math.sin(a) * 15); if (Math.abs(x) < 2 && z > 0) continue; c.put(x, 1, z, "cobblestone_wall"); if (i % 6 === 0) { c.put(x, 2, z, "cobblestone_wall"); c.put(x, 3, z, "soul_lantern"); } else if (c.h(i, 1, 2) < 0.75) c.put(x, 2, z, "iron_bars"); }
  yield;
  for (let i = -2; i <= 2; i++) for (let j = -1; j <= 1; j++) { const x = i * 5, z = j * 6 + 4; if (Math.abs(x) < 3 || c.h(i, j, 9) < 0.15) continue; c.put(x, 1, z, "chiseled_stone_bricks"); c.put(x, 2, z, c.h(i, j, 3) < 0.5 ? "stone_brick_wall" : "mossy_cobblestone_wall"); for (let k = 1; k <= 2; k++) c.put(x, 0, z + k, "soul_soil"); if (c.h(i, j, 4) < 0.4) c.put(x, 1, z + 1, "wither_rose"); }
  // the crypt: a small chapel, and stairs down to a buried room
  const wall = mix(c, ["deepslate_bricks", "cracked_deepslate_bricks", "stone_bricks", "polished_deepslate"]);
  for (let y = 1; y <= 6; y++) box(c, -4, y, -12, 4, y, -5, (x, yy, z) => (Math.abs(x) === 4 || z === -12 || z === -5 ? ((Math.abs(x) <= 1 && z === -5 && y <= 3) || (y === 4 && Math.abs(x) === 4 && z % 3 === 0) ? "air" : wall(x, yy, z)) : "air"));
  for (let k = 0; k <= 4; k++) box(c, -5 + k, 7 + k, -13, 5 - k, 7 + k, -4, (x, y, z) => (Math.abs(x) === 5 - k || z === -13 || z === -4 || k === 4 ? "deepslate_tiles" : "air"));
  yield;
  for (let k = 0; k < 6; k++) { box(c, -1, -k, -11 + k, 1, 3 - k, -11 + k, "air"); box(c, -1, -k - 1, -11 + k, 1, -k - 1, -11 + k, "deepslate_bricks"); }
  for (let y = -10; y <= -5; y++) { box(c, -7, y, -6, 7, y, 8, (x, yy, z) => (y === -10 || y === -5 || Math.abs(x) === 7 || z === -6 || z === 8 ? wall(x, yy, z) : "air")); yield; }
  box(c, -1, -8, -7, 1, -6, -5, "air"); for (let k = 0; k < 3; k++) box(c, -1, -7 - k, -5 + k, 1, -7 - k, -5 + k, "deepslate_bricks");
  for (const [x, z] of [[-4, -2], [4, -2], [-4, 5], [4, 5]]) { box(c, x, -9, z, x, -6, z, "polished_deepslate"); c.put(x + (x < 0 ? 1 : -1), -9, z, "soul_lantern"); }
  c.put(0, -9, 5, "gilded_blackstone"); c.chest(0, -8, 5, "deep", true); c.chest(-6, -9, 0, "deep", false); c.mimic(6, -9, 0);
  for (const [x, z] of [[9, -4], [-10, -2], [8, 9]]) { for (let k = 1; k <= 5; k++) c.put(x + (k > 3 ? 1 : 0), k, z, "dark_oak_log"); c.put(x - 1, 4, z, "dark_oak_log"); c.put(x + 2, 5, z + 1, "dark_oak_log"); }
  for (const [id, x, y, z, k] of [["ribcrawler", 4, 1, 4], ["ribcrawler", -6, 1, 6], ["screech", 0, 1, -8], ["ribcrawler", 2, -9, 2], ["screech", -3, -9, 3, 1]]) c.mob(id, x, y, z, k);
}
function* nest(c) {
  const rock = mix(c, ["blackstone", "basalt", "tuff", "deepslate", "blackstone"]);
  yield* c.floor(14, true, ["tuff", "blackstone", "gravel", "netherrack"], "blackstone", 34);
  for (let y = 1; y <= 16; y++) { const r = 9.5 - y * 0.42 + Math.sin(y * 0.9) * 0.7; for (let x = -11; x <= 11; x++) for (let z = -11; z <= 11; z++) { const d = Math.hypot(x, z) + c.h(x, z, y) * 1.1; if (d < r) c.put(x, y, z, c.h(x, y + z, 6) < 0.04 ? "magma" : rock(x, y, z)); } if (y % 3 === 0) yield; }
  for (let k = 0; k < 92; k++) { const a = k * 0.42, r = 9 - k * 0.055; if (k * 0.19 > 16) break; for (let q = 0; q < 2; q++) { const x = Math.round(Math.cos(a) * (r + q * 0.9)), z = Math.round(Math.sin(a) * (r + q * 0.9)), y = Math.floor(k * 0.19); c.put(x, y, z, "polished_blackstone"); for (let u = 1; u <= 3; u++) c.put(x, y + u, z, "air"); } } // a path that winds up
  yield;
  for (let a = 0; a < 40; a++) { const t = (a / 40) * 6.283; for (let k = 0; k < 3; k++) { const r = 5 + k * 0.8; c.put(Math.round(Math.cos(t) * r), 16 + k, Math.round(Math.sin(t) * r), a % 5 === 0 ? "bone_block" : a % 2 ? "stripped_dark_oak_log" : "dark_oak_log"); } }
  box(c, -4, 16, -4, 4, 16, 4, (x, y, z) => (Math.hypot(x, z) < 4.6 ? "hay_block" : null));
  for (const [x, z] of [[2, 1], [-2, 2], [0, -3]]) for (const [p, q, r] of [[0, 0, 0], [0, 1, 0]]) c.put(x + p, 17 + q, z + r, q ? "orange_terracotta" : "red_terracotta");
  for (const [x, z] of [[-1, 0], [0, 1], [1, -1], [-2, -1]]) c.put(x, 17, z, "raw_gold_block"); c.chest(0, 17, 0, "ember", true); c.chest(3, 17, -2, "ember", false);
  for (const [id, x, y, z, k] of [["ashwing", 6, 24, 0, 1], ["ashwing", -6, 22, 4], ["ashwing", 0, 21, 8], ["magmatoad", 8, 1, 8], ["slagsnail", -9, 1, 7]]) c.mob(id, x, y, z, k);
}
function* titan(c) {
  const st = mix(c, ["stone", "andesite", "stone", "mossy_cobblestone", "tuff", "stone_bricks"]);
  yield* c.floor(17, true, ["grass_block", "moss_block", "gravel", "grass_block", "coarse_dirt"], "stone", 26);
  // the head, tilted and half sunk
  for (let y = 1; y <= 15; y++) { for (let x = -7; x <= 7; x++) for (let z = -7; z <= 6; z++) { const Y = y - 5, r = Math.hypot(x / 6.6, Y / 9.4, z / 6.4); if (r > 1) continue; let b = st(x, y, z); if (z > 2 && y >= 8 && y <= 9 && Math.abs(Math.abs(x) - 3) <= 1) b = z > 3.4 ? "air" : "sea_lantern"; if (z > 3 && y === 3 && Math.abs(x) <= 3) b = "air"; if (r > 0.8 && y > 11 && c.h(x, z, y) < 0.35) b = "moss_block"; c.put(x + Math.round((y - 7) * 0.22), y, z, b); } yield; }
  box(c, -1, 4, 6, 2, 8, 7, st); box(c, -5, 10, 5, 6, 10, 6, st);
  for (let i = -6; i <= 6; i += 2) { const n = 3 + Math.round(3 - Math.abs(i) * 0.35); for (let k = 0; k < n; k++) c.put(i + 1, 14 + k - Math.round(Math.abs(i) * 0.4), -1, k === n - 1 ? "gold_block" : "chiseled_stone_bricks"); } // a crown
  // the hand, reaching up
  for (const [x, z, n, w] of [[12, 6, 7, 0], [12, 8, 8, 0], [12, 10, 7, 0], [12, 12, 5, 0], [9, 5, 4, 0]]) for (let k = 1; k <= n; k++) c.put(x - (k > n - 3 ? n - 1 - k < 1 ? 2 : 1 : 0), k + 2, z, st(x, k, z)); box(c, 10, 1, 5, 13, 3, 12, st);
  yield; c.chest(11, 4, 9, "gloam", true); c.chest(0, 1, 9, "deep", false); for (const [x, z] of [[-11, 5], [-9, -8], [6, -12]]) { box(c, x, 1, z, x + 2, 2, z + 2, st); c.put(x + 1, 3, z + 1, "moss_block"); }
  for (const [id, x, y, z, k] of [["mossback", 0, 1, 11, 1], ["geodetortoise", -9, 1, 2], ["thornling", 6, 1, 8], ["thornling", 7, 1, 9], ["briarstalker", -6, 1, 10]]) c.mob(id, x, y, z, k);
}
function* airship(c) {
  const Y = 26; // it hangs in the sky; a rope ladder reaches the ground
  for (let x = -15; x <= 15; x++) { const t = x / 15, w = 4.4 * Math.sqrt(Math.max(0, 1 - t * t * (t > 0 ? 1 : 0.75))), keel = Math.round(4 * (1 - t * t)); for (let z = -5; z <= 5; z++) for (let y = -keel; y <= 2; y++) { const lim = w * (y < 0 ? 1 - (y / (keel + 0.5)) ** 2 * 0.75 : 1); if (Math.abs(z) > lim) continue; const e = Math.abs(z) > lim - 1 || y === -keel || Math.abs(x) >= 14; if (y === 1 || y === 2) { if (e) c.put(x, Y + y, z, y === 1 ? "spruce_planks" : "spruce_fence"); } else c.put(x, Y + y, z, y === 0 ? "oak_planks" : e ? (y === -1 ? "stripped_spruce_log" : "dark_oak_planks") : "air"); } if (x % 3 === 0) yield; }
  for (let x = -13; x <= 13; x++) { for (let y = 0; y <= 10; y++) for (let z = -5; z <= 5; z++) { const r = Math.hypot(x / 13.4, (y - 5) / 5.4, z / 5.6); if (r <= 1 && r > 0.8) c.put(x, Y + 12 + y, z, Math.floor((x + 20) / 3) % 2 ? "red_wool" : "white_wool"); } if (x % 3 === 0) yield; }
  for (const x of [-9, 0, 9]) for (const z of [-3, 3]) for (let y = 3; y <= 13; y++) c.put(x, Y + y, z, "chain");
  box(c, -14, Y + 1, -3, -10, Y + 4, 3, (x, y, z) => (x === -14 || x === -10 || Math.abs(z) === 3 || y === Y + 4 ? (x === -10 && Math.abs(z) < 1 && y < Y + 3 ? "air" : y === Y + 2 && Math.abs(z) === 3 ? "glass_pane" : "spruce_planks") : "air"));
  c.put(-12, Y + 3, 0, "lantern", { hanging: true }); c.put(13, Y + 3, 0, "lantern"); c.put(6, Y + 1, 0, "campfire"); for (const z of [-7, 7]) { box(c, -8, Y - 1, z, -3, Y - 1, z, "white_wool"); box(c, -7, Y, z, -4, Y, z, "white_wool"); }
  yield; c.chest(-13, Y + 1, 0, "star", true); c.chest(8, Y + 1, 2, "frost", false); c.mimic(4, Y + 1, -2);
  const g = c.low(2, 0); for (let y = g; y <= Y; y++) { c.put(3, y, 0, "stripped_spruce_log"); c.put(2, y, 0, "ladder", { facing_direction: 4 }); } c.put(2, Y + 1, 0, "air");
  for (const [id, x, y, z, k] of [["gloamwing", 8, Y + 6, 7], ["rimeharpy", -4, Y + 6, 8, 1], ["cinderimp", 5, Y + 1, 1], ["cinderimp", -5, Y + 1, -1], ["gloamwing", 0, Y + 8, -8]]) c.mob(id, x, y, z, k);
}
function* windmill(c) {
  const wall = mix(c, ["stone_bricks", "cobblestone", "mossy_cobblestone"]);
  yield* c.floor(15, true, ["grass_block", "grass_block", "coarse_dirt", "grass_block"], "dirt", 30);
  for (let y = 1; y <= 16; y++) { const r = 5 - y * 0.12; for (let x = -6; x <= 6; x++) for (let z = -6; z <= 6; z++) { const d = Math.hypot(x, z); if (d > r + 0.4) continue; const e = d > r - 0.8; c.put(x, y, z, e ? (y % 5 === 4 && (x === 0 || z === 0) ? "glass_pane" : y < 5 ? wall(x, y, z) : y % 5 === 0 ? "spruce_log" : "white_terracotta") : y % 5 === 0 ? "spruce_planks" : "air"); } if (y % 3 === 0) yield; }
  for (let y = 1; y <= 3; y++) for (let z = 3; z <= 6; z++) c.put(0, y, z, "air"); for (let y = 1; y <= 15; y++) c.put(2, y, 0, y % 5 === 0 || y < 15 ? "ladder" : "air", { facing_direction: 4 }); for (let y = 1; y <= 15; y++) c.put(3, y, 0, "spruce_log");
  for (let k = 0; k <= 7; k++) { const q = 4.8 - k * 0.62; for (let x = -5; x <= 5; x++) for (let z = -5; z <= 5; z++) { const d = Math.hypot(x, z); if (d <= q && d > q - 1.5) c.put(x, 17 + k, z, "dark_oak_planks"); } }
  yield; box(c, 0, 14, 4, 0, 14, 6, "spruce_log"); for (const [dx, dy] of [[0.8, 0.6], [-0.6, 0.8], [-0.8, -0.6], [0.6, -0.8]]) for (let k = 1; k <= 11; k++) { const x = Math.round(dx * k), y = 14 + Math.round(dy * k); c.put(x, y, 7, "spruce_fence"); if (k > 2) for (let q = 1; q <= 2; q++) c.put(x + Math.round(-dy * q), y + Math.round(dx * q), 7, "white_wool"); }
  // a small field and a house
  for (let x = 8; x <= 13; x++) for (let z = -6; z <= 5; z++) if (Math.hypot(x, z) < 14.5) { c.put(x, 0, z, x === 10 ? "water" : "farmland"); if (x !== 10) c.put(x, 1, z, "wheat", { growth: 7 }); }
  box(c, -13, 1, -3, -8, 4, 3, (x, y, z) => (x === -13 || x === -8 || Math.abs(z) === 3 ? (x === -8 && z === 0 && y < 3 ? "air" : (x === -13 || x === -8) && Math.abs(z) === 3 ? "oak_log" : y === 2 && z !== 0 && Math.abs(z) !== 3 ? "glass_pane" : "white_terracotta") : "air")); for (let k = 0; k <= 3; k++) box(c, -14, 5 + k, -4 + k, -7, 5 + k, 4 - k, "dark_oak_planks"); c.put(-11, 1, 1, "crafting_table"); c.put(-12, 3, 0, "torch"); 
  yield; c.chest(-12, 1, -2, "gloam", false); c.chest(-2, 11, 0, "sun", true); for (const [id, x, y, z, k] of [["sporecap", 6, 1, 8], ["thornling", -5, 1, 9], ["thornling", -4, 1, 10], ["gloamwing", 3, 8, 11], ["bombscarab", 9, 1, 8, 1]]) c.mob(id, x, y, z, k);
}
function* mushrooms(c) {
  yield* c.floor(18, true, ["mycelium", "moss_block", "mycelium", "podzol"], "dirt", 24);
  let n = 0;
  for (const [x, z, r, H, cap] of [[0, -4, 5, 11, "red_mushroom_block"], [-11, 4, 3.4, 7, "brown_mushroom_block"], [10, 5, 4, 8, "red_mushroom_block"], [3, 11, 2.6, 5, "brown_mushroom_block"], [-6, -12, 3, 9, "red_mushroom_block"]]) {
    const s = r * 0.62; for (let y = 1; y <= H; y++) for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) { const d = Math.hypot(a, b); if (d > s + 0.4) continue; const e = d > s - 0.8 || s < 2.2; const door = e && s > 2.2 && a === 0 && b > 0 && y < 3, win = e && y === 5 && (a === 0 || b === 0); c.put(x + a, y, z + b, door ? "air" : win ? "shroomlight" : e ? "mushroom_stem" : "air", e && !door && !win ? { huge_mushroom_bits: 15 } : undefined); }
    for (let y = 0; y <= r * 0.8; y++) { const q = r * 1.55 * Math.sqrt(Math.max(0, 1 - (y / (r * 0.95)) ** 2)); for (let a = -9; a <= 9; a++) for (let b = -9; b <= 9; b++) { const d = Math.hypot(a, b); if (d <= q && (d > q - 1.7 || y > r * 0.8 - 1.2)) c.put(x + a, H + y - (d > q - 0.8 && y === 0 ? 1 : 0), z + b, c.h(x + a * 3, z + b, y) < 0.08 ? "shroomlight" : cap, c.h(x + a * 3, z + b, y) < 0.08 ? undefined : { huge_mushroom_bits: 14 }); } }
    if (s > 2.2) { c.chest(x - 1, 1, z - 1, n % 2 ? "frost" : "gloam", n === 0); } n++; yield;
  }
  for (let i = 0; i < 26; i++) { const a = c.h(i, 1, 5) * 6.28, r = 4 + c.h(i, 2, 5) * 12; c.put(Math.round(Math.cos(a) * r), 1, Math.round(Math.sin(a) * r), i % 3 ? "red_mushroom" : "brown_mushroom"); }
  for (const [id, x, y, z, k] of [["sporecap", 5, 1, 2, 1], ["sporecap", -5, 1, 2], ["sporecap", 0, 1, 7], ["sporecap", 7, 1, -6], ["thornling", -8, 1, -4], ["thornling", -7, 1, -5]]) c.mob(id, x, y, z, k);
}
/** r: how far around it needs decent ground (0: it floats), realm: whose essence fills it */
export const KINDS = { castle: { r: 24, make: castle, realm: "ember" }, wizard: { r: 10, make: wizard, realm: "deep" }, arena: { r: 22, make: arena, realm: "sun" }, graveyard: { r: 15, make: graveyard, realm: "deep" }, nest: { r: 13, make: nest, realm: "ember" }, titan: { r: 16, make: titan, realm: "gloam" }, airship: { r: 4, make: airship, realm: "star" }, windmill: { r: 14, make: windmill, realm: "sun" }, mushrooms: { r: 16, make: mushrooms, realm: "gloam" } };
