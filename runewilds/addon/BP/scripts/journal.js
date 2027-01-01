// The journal (what to do next, bestiary), the wayfinder (points at the next sanctum), hearts, and the starter gifts.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { DATA } from "./data.js";
import { V, ok, quiet, later, fx, sfx } from "./util.js";
import { REALMS, BOSS_OF, book } from "./loot.js";
import { nearest, nearestSite, rift } from "./world.js";
import { WEAPONS } from "./weapons.js";

const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const DIR = ["s", "sw", "w", "nw", "n", "ne", "e", "se"];
const dirOf = (d) => tr("rw.dir." + DIR[((Math.round(V.toYaw(d) / 45) % 8) + 8) % 8]);
const show = async (p, f) => { for (let i = 0; i < 20; i++) { const r = await f.show(p); if (r.cancelationReason !== "UserBusy") return r; await system.waitTicks(5); } return { canceled: true }; };

const next = (p) => { const b = book(p); return REALMS.find((r) => !b[BOSS_OF[r]]) ?? "star"; };
export async function openJournal(p) {
  const b = book(p), n = Object.keys(DATA).filter((k) => b[k]).length, realm = next(p);
  const f = new ActionFormData().title(tr("item.rw:journal")).body(mix(tr("rw.j.goal"), " ", tr(`rw.goal.${b.astraeon ? "done" : realm}`), "\n\n", tr("rw.j.found", [String(n), String(Object.keys(DATA).length)])))
    .button(tr("rw.j.how"), "textures/items/rw/wayfinder").button(tr("rw.j.weapons"), "textures/items/rw/starfall").button(tr("rw.j.bosses"), "textures/items/rw/sigil_star").button(tr("rw.j.mounts"), "textures/items/rw/wyvern_whistle").button(tr("rw.j.places"), "textures/items/rw/rift_key").button(tr("rw.j.dragons"), "textures/items/rw/dragon_egg_vythra").button(tr("rw.j.pets"), "textures/items/rw/soul_orb");
  for (const r of [...REALMS, "star", "none"]) f.button(tr(`rw.realm.${r}`), r === "none" ? "textures/items/rw/egg_mimic" : `textures/items/rw/essence_${r}`);
  const r = await show(p, f);
  if (r.canceled) return;
  if (r.selection === 0) return page(p, tr("rw.j.how"), tr("rw.guide"));
  if (r.selection === 1) return weapons(p);
  if (r.selection === 2) return list(p, Object.keys(DATA).filter((k) => DATA[k].boss), tr("rw.j.bosses"));
  if (r.selection === 3) return page(p, tr("rw.j.mounts"), tr("rw.mounts"));
  if (r.selection === 4) return page(p, tr("rw.j.places"), tr("rw.places"));
  if (r.selection === 5) return page(p, tr("rw.j.dragons"), tr("rw.dragons"));
  if (r.selection === 6) return page(p, tr("rw.j.pets"), tr("rw.pets"));
  const realmId = [...REALMS, "star", "none"][r.selection - 7];
  return list(p, Object.keys(DATA).filter((k) => DATA[k].realm === realmId && !DATA[k].boss), tr(`rw.realm.${realmId}`));
}
async function page(p, title, body, back = openJournal) { const r = await show(p, new ActionFormData().title(title).body(body).button(tr("rw.back"))); if (!r.canceled) return back(p); }
async function list(p, ids, title) {
  const b = book(p), f = new ActionFormData().title(title);
  for (const id of ids) f.button(b[id] ? mix(tr(`entity.rw:${id}.name`), "\n", tr("rw.j.kills", [String(b[id])])) : mix("???\n", tr("rw.j.unmet")), b[id] || DATA[id].boss ? `textures/items/rw/egg_${id}` : "textures/items/rw/unknown");
  f.button(tr("rw.back"));
  const r = await show(p, f);
  if (r.canceled) return;
  const id = ids[r.selection];
  if (!id) return openJournal(p);
  const d = DATA[id];
  return page(p, b[id] || d.boss ? tr(`entity.rw:${id}.name`) : "???", b[id] || d.boss ? mix(tr(`rw.lore.${id}`), "\n\n", tr("rw.j.stats", [d.bars ? `${d.hp} x ${d.bars}` : String(d.hp), String(d.dmg)])) : tr("rw.j.unmet_long", undefined), () => list(p, ids, title));
}
async function weapons(p) {
  const ids = Object.keys(WEAPONS), f = new ActionFormData().title(tr("rw.j.weapons"));
  for (const id of ids) f.button(tr(`item.rw:${id}`), `textures/items/rw/${id}`);
  f.button(tr("rw.back"));
  const r = await show(p, f);
  if (r.canceled) return;
  const id = ids[r.selection];
  if (!id) return openJournal(p);
  return page(p, tr(`item.rw:${id}`), mix(tr(`rw.w.${id}`), "\n\n", tr(`rw.get.${id}`)), weapons);
}
export function wayfind(p, realm = next(p), to) {
  if (p.dimension.id !== "minecraft:overworld") { p.onScreenDisplay.setActionBar(tr("rw.way.no")); return; }
  const s = to ?? nearest(p.location, realm === "star" ? undefined : realm);
  if (!s) return;
  const d = V.norm({ x: s.x - p.location.x, y: 0, z: s.z - p.location.z }), a = V.up(p.location, 1.4);
  for (let i = 1; i < 16; i++) later(i * 1.2, () => { fx(p.dimension, "trail", V.add(a, V.add(V.mul(d, i * 0.9), { x: 0, y: Math.sin(i * 0.5) * 0.25, z: 0 })), s.realm, 1.6); });
  sfx(p.dimension, "block.enchanting_table.use", a, 1, 1.4);
  p.onScreenDisplay.setActionBar(mix(tr(s.kind ? `rw.place.${s.kind}` : `rw.realm.${s.realm}`), "  ", dirOf(d), `  ${Math.round(s.dist)} m`));
}
async function chooseWay(p) { const all = [...REALMS], f = new ActionFormData().title(tr("item.rw:wayfinder")).body(tr("rw.way.pick")), spots = [nearestSite(p.location, undefined, true), nearestSite(p.location, "castle"), nearestSite(p.location, ["den", "roost", "boneyard", "stormgate"])]; spots.forEach((s, i) => f.button(mix(tr(["rw.way.place", "rw.way.castle", "rw.way.lair"][i]), s ? mix("\n", i === 1 ? "" : tr(`rw.place.${s.kind}`), ` ${Math.round(s.dist)} m`) : ""), ["textures/items/rw/rift_key", "textures/items/rw/runeguard_helmet", "textures/items/rw/storm_pearl"][i])); for (const r of all) { const s = nearest(p.location, r); f.button(mix(tr(`rw.realm.${r}`), s ? `\n${Math.round(s.dist)} m` : ""), `textures/items/rw/essence_${r}`); } const r = await show(p, f); if (r.canceled) return; if (r.selection < 3) { if (spots[r.selection]) wayfind(p, undefined, spots[r.selection]); } else wayfind(p, all[r.selection - 3]); }
const hearts = (p) => { const n = p.getDynamicProperty("rw:hearts") ?? 0; if (n) quiet(() => p.addEffect("health_boost", 20000000, { amplifier: Math.ceil(n / 2) - 1, showParticles: false })); };
export function eatHeart(p) {
  const n = p.getDynamicProperty("rw:hearts") ?? 0;
  if (n >= 10) { p.onScreenDisplay.setActionBar(tr("rw.heart_full")); return false; }
  p.setDynamicProperty("rw:hearts", n + 2); hearts(p); fx(p.dimension, "ring", V.up(p.location, 0.3), "red", 2.5); sfx(p.dimension, "random.levelup", p.location, 1, 0.8); p.onScreenDisplay.setActionBar(tr("rw.heart_up"));
  return true;
}
world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId;
  if (id === "rw:journal") openJournal(p).catch(() => {});
  else if (id === "rw:wayfinder") { if (p.isSneaking) chooseWay(p).catch(() => {}); else wayfind(p); }
  else if (id === "rw:rift_horn" || id === "rw:wild_heart") { if ((id === "rw:rift_horn" ? rift(p) : eatHeart(p)) && p.getGameMode() !== "Creative") { const c = p.getComponent("minecraft:inventory").container, s = c.getItem(p.selectedSlotIndex); if (s?.typeId === id) { if (s.amount > 1) { s.amount--; c.setItem(p.selectedSlotIndex, s); } else c.setItem(p.selectedSlotIndex, undefined); } } }
});
export function welcome(p) {
  if (p.getDynamicProperty("rw:met")) return;
  p.setDynamicProperty("rw:met", true);
  const c = p.getComponent("minecraft:inventory").container;
  for (const id of ["rw:journal", "rw:wayfinder"]) c.addItem(new ItemStack(id, 1));
  p.sendMessage(tr("rw.welcome"));
}
world.afterEvents.playerSpawn.subscribe((ev) => { const p = ev.player; later(40, () => { if (!ok(p)) return; hearts(p); welcome(p); }); });
