// The journal (what to do next, bestiary), hearts, and the starter gifts.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { DATA } from "./data.js";
import { V, ok, quiet, later, fx, sfx } from "./util.js";
import { REALMS, BOSS_OF, book } from "./loot.js";
import { rift } from "./world.js";
import { WEAPONS } from "./weapons.js";
import { body } from "./growth.js";
import { hooks } from "./engine.js";

const tr = (k, w) => (w ? { translate: k, with: w } : { translate: k });
const mix = (...a) => ({ rawtext: a.map((x) => (typeof x === "string" ? { text: x } : x)) });
const show = async (p, f) => { for (let i = 0; i < 20; i++) { const r = await f.show(p); if (r.cancelationReason !== "UserBusy") return r; await system.waitTicks(5); } return { canceled: true }; };

const next = (p) => { const b = book(p); return REALMS.find((r) => !b[BOSS_OF[r]]) ?? "star"; };
export async function openJournal(p) {
  const b = book(p), n = Object.keys(DATA).filter((k) => b[k]).length, realm = next(p);
  const f = new ActionFormData().title(tr("item.rw:journal")).body(mix(tr("rw.j.goal"), " ", tr(`rw.goal.${b.astraeon ? "done" : realm}`), "\n\n", tr("rw.j.found", [String(n), String(Object.keys(DATA).length)])))
    .button(tr("rw.j.how"), "textures/items/rw/journal").button(tr("rw.j.weapons"), "textures/items/rw/starfall").button(tr("rw.j.bosses"), "textures/items/rw/sigil_star").button(tr("rw.j.mounts"), "textures/items/rw/wyvern_whistle").button(tr("rw.j.places"), "textures/items/rw/rift_key").button(tr("rw.j.dragons"), "textures/items/rw/dragon_egg_vythra").button(tr("rw.j.pets"), "textures/items/rw/soul_orb").button(tr("rw.g.open"), "textures/items/rw/guild_badge").button(tr("rw.j.sets"), "textures/items/rw/emberlord_chestplate").button(tr("rw.j.towers"), "textures/items/rw/eclipse_disc");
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
  if (r.selection === 7) return hooks.guild?.(p);
  if (r.selection === 8) return page(p, tr("rw.j.sets"), tr("rw.sets"));
  if (r.selection === 9) return page(p, tr("rw.j.towers"), tr("rw.towers"));
  const realmId = [...REALMS, "star", "none"][r.selection - 10];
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
const hearts = body;
export function eatHeart(p) {
  const n = p.getDynamicProperty("rw:hearts") ?? 0;
  if (n >= 10) { p.onScreenDisplay.setActionBar(tr("rw.heart_full")); return false; }
  p.setDynamicProperty("rw:hearts", n + 2); hearts(p); fx(p.dimension, "ring", V.up(p.location, 0.3), "red", 2.5); sfx(p.dimension, "random.levelup", p.location, 1, 0.8); p.onScreenDisplay.setActionBar(tr("rw.heart_up"));
  return true;
}
world.afterEvents.itemUse.subscribe((ev) => {
  const p = ev.source, id = ev.itemStack?.typeId;
  if (id === "rw:journal") openJournal(p).catch(() => {});
  else if (id === "rw:wayfinder") retire(p);
  else if (id === "rw:rift_horn" || id === "rw:wild_heart") { if ((id === "rw:rift_horn" ? rift(p) : eatHeart(p)) && p.getGameMode() !== "Creative") { const c = p.getComponent("minecraft:inventory").container, s = c.getItem(p.selectedSlotIndex); if (s?.typeId === id) { if (s.amount > 1) { s.amount--; c.setItem(p.selectedSlotIndex, s); } else c.setItem(p.selectedSlotIndex, undefined); } } }
});
/** the Wayfinder is gone from the game: one somebody still carries becomes an ordinary compass */
function retire(p) { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === "rw:wayfinder") c.setItem(i, new ItemStack("minecraft:compass", 1)); }
export function welcome(p) {
  quiet(() => retire(p));
  if (p.getDynamicProperty("rw:met")) return;
  p.setDynamicProperty("rw:met", true);
  const c = p.getComponent("minecraft:inventory").container;
  for (const id of ["rw:journal"]) c.addItem(new ItemStack(id, 1));
  p.sendMessage(tr("rw.welcome"));
}
world.afterEvents.playerSpawn.subscribe((ev) => { const p = ev.player; later(40, () => { if (!ok(p)) return; hearts(p); welcome(p); }); });
