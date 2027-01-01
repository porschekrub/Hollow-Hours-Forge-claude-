// Quieter days. By night nothing here runs. By day most of what the game brings up on open ground is let go again before anyone sees it,
// and what a night left behind thins out, out of a fight and out of reach. Caves, the other dimensions, guards, servants, bosses, eggs from
// the creative menu and everything a script calls keep their numbers: only creatures the game's own spawning made carry rw:born.
import { world, system } from "@minecraft/server";
import { mobs, pos, hooks } from "./engine.js";
import { surface } from "./world.js";
import { V, ok, quiet, fx, near } from "./util.js";

export const DAY = { until: 12000, keep: 0.25, most: 2, reach: 64 };
export const isDay = () => world.getTimeOfDay() < DAY.until;
const born = (m) => m.dim.id === "minecraft:overworld" && !m.pet && !m.d.boss && m.dead === undefined && ok(m.e) && quiet(() => m.e.getProperty("rw:born")) === true;
/** on open ground or under trees, not in a cave */
const above = (m) => { const a = pos(m), g = quiet(() => surface(m.dim, Math.floor(a.x), Math.floor(a.z)).location.y); return g !== undefined && a.y > g - 6; };
const crowd = (at, dim, r) => { const out = []; for (const m of mobs.values()) if (m.dim.id === dim.id && born(m) && V.flat(pos(m), at) < r && above(m)) out.push(m); return out; };
const drop = (m) => { mobs.delete(m.e.id); quiet(() => m.e.remove()); };

hooks.born.push((m) => {
  if (!isDay() || !born(m) || !above(m)) return;
  if (Math.random() >= DAY.keep || crowd(pos(m), m.dim, DAY.reach).length > DAY.most) drop(m);
});
system.runInterval(() => {
  if (!isDay()) return;
  for (const p of world.getAllPlayers()) quiet(() => {
    if (p.dimension.id !== "minecraft:overworld") return;
    const all = crowd(p.location, p.dimension, DAY.reach); if (all.length <= DAY.most) return;
    // the one furthest from everybody goes first, and never one that is fighting, named or close by
    const free = all.filter((m) => !m.act && !ok(m.tgt) && !ok(m.killer) && !m.e.nameTag && !near(m.dim, pos(m), 12).length).sort((a, b) => V.flat(pos(b), p.location) - V.flat(pos(a), p.location));
    const m = free[0]; if (!m) return; fx(m.dim, "burst", V.up(pos(m), 0.8), m.d.realm, 1.6); drop(m);
  });
}, 40);
