import { world, system, ItemStack } from "@minecraft/server";
import { DATA } from "./data.js";
import { V, rnd, irnd, pick, ok, quiet, later, fx, sfx, near } from "./util.js";
import { hooks, pos } from "./engine.js";

export const REALMS = ["gloam", "frost", "sun", "deep", "ember"];
export const BOSS_OF = { gloam: "eldroot", frost: "skarn", sun: "khepra", deep: "umbrath", ember: "ignarok", star: "astraeon" };
export const TIER1 = { gloam: ["briarfang", "wildroot_staff"], frost: ["frostfang_blades", "tidebreaker", "hailglass_orb"], sun: ["scorpion_glaive"], deep: ["geode_staff"], ember: ["cinder_cleaver", "cinder_tome"], star: ["rift_dagger", "moonveil", "galesabre", "stormcaller"] };
export const TIER2 = { gloam: "grovebreaker", frost: "avalanche_maul", sun: "sun_disc", deep: "crown_reaper", ember: "dragonmaw_cannon", star: "starfall" };
export const book = (p) => { try { return JSON.parse(p.getDynamicProperty("rw:k") ?? "{}"); } catch { return {}; } };
export const drop = (dim, id, n, at) => { if (n > 0) quiet(() => { const e = dim.spawnItem(new ItemStack(id, n), at); e.applyImpulse({ x: rnd(-0.08, 0.08), y: rnd(0.16, 0.26), z: rnd(-0.08, 0.08) }); }); };

hooks.death.push((m, killer) => {
  const who = new Set(near(m.dim, pos(m), m.d.boss ? 64 : 12));
  if (ok(killer)) who.add(killer);
  for (const p of who) {
    if (!m.d.boss && p !== killer) continue;
    const b = book(p), first = !b[m.id];
    b[m.id] = (b[m.id] ?? 0) + 1;
    quiet(() => p.setDynamicProperty("rw:k", JSON.stringify(b)));
    if (first) { quiet(() => p.onScreenDisplay.setActionBar({ rawtext: [{ translate: "rw.new_entry" }, { text: " " }, { translate: `entity.rw:${m.id}.name` }] })); quiet(() => p.playSound("random.levelup", { pitch: 1.6, volume: 0.5 })); }
    quiet(() => p.addExperience(m.d.xp));
  }
  if (m.d.boss) {
    for (const p of who) quiet(() => p.onScreenDisplay.setTitle({ translate: "rw.boss_down" }, { subtitle: { translate: `entity.rw:${m.id}.name` }, fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 20 }));
  }
});
hooks.boss.push((m, at) => {
  const a = V.up(at, 0.6), r = m.d.realm;
  if (m.d.boss) {
    sfx(m.dim, "random.levelup", a, 1.4, 1);
    if (BOSS_OF[r] === m.id && r !== "star") drop(m.dim, `rw:heart_${r}`, 1, a);
    if (!m.d.egg) drop(m.dim, "rw:soul_orb", 1, a); // a dragon leaves its egg instead: pets.js
    drop(m.dim, `rw:essence_${r}`, irnd(6, 8) + (m.most ?? 1) * 3, a); drop(m.dim, "minecraft:diamond", irnd(3, 6), a); drop(m.dim, "minecraft:golden_apple", 2, a); drop(m.dim, "rw:wild_heart", 1, a);
    if (["silkhara", "morvane", "brasshorn", "nocthar"].includes(m.id)) { drop(m.dim, "rw:" + pick(TIER1[r]), 1, a); drop(m.dim, `rw:${ARMOR_OF[r]}_${pick(["helmet", "chestplate", "leggings", "boots"])}`, 1, a); }
    if (m.d.dragon) { drop(m.dim, "rw:essence_star", irnd(3, 5), a); drop(m.dim, "minecraft:netherite_scrap", 2, a); }
    if (m.id === "astraeon") { drop(m.dim, "rw:starfall", 1, a); drop(m.dim, "minecraft:netherite_ingot", 2, a); }
    for (let i = 0; i < 24; i++) later(i * 3, () => fx(m.dim, "burst", V.add(a, { x: rnd(-4, 4), y: rnd(0, 5), z: rnd(-4, 4) }), pick([r, "gold", "white"]), rnd(1, 2.4)));
    return;
  }
  if (m.boss_of) return;
  if (r === "none") { drop(m.dim, `rw:essence_${pick(REALMS)}`, 2, a); drop(m.dim, "minecraft:emerald", irnd(2, 5), a); if (Math.random() < 0.35) drop(m.dim, `rw:sigil_${pick(REALMS)}`, 1, a); return; }
  drop(m.dim, `rw:essence_${r}`, m.d.hp >= 40 ? irnd(1, 2) : Math.random() < 0.8 ? 1 : 0, a);
  if (m.elite) { drop(m.dim, `rw:essence_${r}`, irnd(2, 4), a); drop(m.dim, pick(["minecraft:diamond", "minecraft:gold_ingot", "minecraft:emerald"]), irnd(1, 3), a); }
  if (Math.random() < (m.elite ? 0.25 : 0.015) && TIER1[r]) drop(m.dim, "rw:" + pick(TIER1[r]), 1, a);
});

/** Chests read like the ones in the game's own temples and smithies: mostly everyday things. Of ours a chest holds, each on its own,
 *  something that calls a boss (20%) or a weapon or a piece of armour (10% together), and nothing else. */
export const ODDS = { call: 0.2, weapon: 0.1, apple: 0.2, enchanted: 0.03, totem: 0.03 };
const PLAIN = [["iron_ingot", 15, 1, 5], ["gold_ingot", 12, 1, 4], ["bread", 15, 1, 3], ["apple", 12, 1, 3], ["cooked_beef", 9, 1, 4], ["bone", 14, 2, 6], ["string", 10, 1, 6], ["gunpowder", 10, 1, 6], ["arrow", 9, 3, 10], ["coal", 10, 2, 6], ["leather", 7, 1, 4], ["torch", 8, 3, 8], ["emerald", 6, 1, 3], ["diamond", 4, 1, 2], ["obsidian", 6, 2, 5], ["lapis_lazuli", 6, 2, 7], ["experience_bottle", 5, 1, 4], ["ender_pearl", 3, 1, 1], ["saddle", 5, 1, 1],
  ["iron_horse_armor", 4, 1, 1], ["golden_horse_armor", 3, 1, 1], ["iron_sword", 5, 1, 1], ["iron_pickaxe", 5, 1, 1], ["iron_helmet", 4, 1, 1], ["iron_chestplate", 3, 1, 1], ["iron_leggings", 3, 1, 1], ["iron_boots", 4, 1, 1], ["name_tag", 3, 1, 1]];
const WEIGHT = PLAIN.reduce((a, x) => a + x[1], 0);
const plain = () => { let r = Math.random() * WEIGHT; return PLAIN.find((x) => (r -= x[1]) < 0) ?? PLAIN[0]; };
/** things that call the lords without a sanctum */
const LORDS = { gloam: ["rw:silk_idol"], frost: ["rw:drowned_bell", "rw:storm_pearl", "rw:frozen_horn", "rw:tide_shell"], sun: ["rw:brass_key", "rw:mountain_seed"], deep: ["rw:black_candle", "rw:grave_bell", "rw:eclipse_disc"] };
const ARMOR_OF = { gloam: "thornweave", frost: "rimeplate", sun: "sunscale", deep: "voidwalker", ember: "emberlord" };
/** call: what this place would call, when it is not the sigil of its realm */
export function treasure(realm, big, call) {
  const out = [], add = (id, n = 1) => out.push([id, n]), r = REALMS.includes(realm) ? realm : pick(REALMS), seen = new Set();
  for (let i = big ? irnd(5, 8) : irnd(3, 5); i > 0; i--) { const [id, , a, b] = plain(); if (seen.has(id)) continue; seen.add(id); add("minecraft:" + id, irnd(a, b)); }
  if (Math.random() < ODDS.apple) add("minecraft:golden_apple");
  if (Math.random() < ODDS.enchanted) add("minecraft:enchanted_golden_apple");
  if (Math.random() < ODDS.totem) add("minecraft:totem_of_undying");
  if (Math.random() < ODDS.call) add(call ?? (realm === "star" && Math.random() < 0.3 ? "rw:sigil_star" : LORDS[r] && Math.random() < 0.5 ? pick(LORDS[r]) : `rw:sigil_${r}`));
  if (Math.random() < ODDS.weapon) add("rw:" + (Math.random() < 0.5 ? pick(realm === "star" ? TIER1.star : TIER1[r]) : `${pick(["runeguard", ARMOR_OF[r]])}_${pick(["helmet", "chestplate", "leggings", "boots"])}`));
  return out;
}
export function fill(dim, at, items) { quiet(() => { const c = dim.getBlock(at)?.getComponent("minecraft:inventory")?.container; if (!c) return; for (const [id, n] of items) { let s = irnd(0, c.size - 1), k = 0; while (c.getItem(s) && k++ < 27) s = (s + 1) % c.size; quiet(() => c.setItem(s, new ItemStack(id, n))); } }); }
