// Every companion carries its owner. Dragons and the winged or floating bosses fly where they look, like the wyvern; the two giants run and leap.
// It goes back to being a companion when they get off.
import { world, system, ButtonState, InputButton } from "@minecraft/server";
import { DATA } from "./data.js";
import { V, ok, quiet, later, fx, sfx } from "./util.js";
import { pets, hooks, shoot, stop, voice, pos } from "./engine.js";
import { mine } from "./pets.js";
import { steer, ridden } from "./mounts.js";

const bar = (p, k) => quiet(() => p.onScreenDisplay.setActionBar({ translate: k }));
const seat = (m) => quiet(() => m.e.getComponent("minecraft:rideable"));
/** up, from the flute's menu (touching the dragon does the same) */
export function ride(p) { const m = mine(p), s = m && seat(m); if (!s || m.young) return false; if (V.dist(pos(m), p.location) > 5) quiet(() => m.e.teleport(p.location, { dimension: p.dimension })); return !!quiet(() => s.addRider(p)); }
hooks.ride = ride;
world.afterEvents.dataDrivenEntityTrigger.subscribe((ev) => { if (ev.eventId !== "rw:up") return; const m = pets.get(ev.entity.id), p = m?.owner; if (m && !m.rider && ok(p) && !p.isSneaking && !ridden(p)) later(1, () => ok(p) && ok(m.e) && !ridden(p) && ride(p)); });

const view = (p) => globalThis.RW_STEER?.f ?? p.getViewDirection(); // the tests look for a player that can't
// ---- nobody falls to their death from a dragon
const falling = new Map();
export const soft = (p) => { if (ok(p)) falling.set(p.id, { p, t: 0 }); };
system.runInterval(() => { for (const [id, k] of falling) { if (!ok(k.p) || ridden(k.p) || ++k.t > 240 || (k.t > 3 && (k.p.isOnGround || k.p.isInWater))) { falling.delete(id); if (ok(k.p)) later(4, () => ok(k.p) && k.p.removeEffect("slow_falling")); } else quiet(() => k.p.addEffect("slow_falling", 30, { showParticles: false })); } }, 5);

function mount(m, p) {
  stop(m); m.rider = p; m.tgt = m.want = m.leap = undefined; m.glide = undefined; m.sat = system.currentTick;
  quiet(() => m.e.triggerEvent("rw:mounted")); const a = pos(m); fx(m.dim, "ring", V.up(a, 0.2), m.d.realm, 4); fx(m.dim, "burst", V.up(a, 1), "gold", 3); voice(m, "big");
  const flies = m.d.ride === "fly"; later(3, () => m.rider && ok(m.e) && (flies ? m.e.applyImpulse({ x: 0, y: 0.45, z: 0 }) : m.e.triggerEvent("rw:trot"))); for (const t of [6, 46, 86]) later(t, () => m.rider === p && bar(p, flies ? "rw.ride.how" : "rw.ride.run"));
}
function land(m) { const p = m.rider; m.rider = undefined; if (ok(m.e)) { quiet(() => { m.e.setProperty("rw:act", 0); m.e.triggerEvent("rw:alone"); }); later(2, () => ok(m.e) && !m.rider && m.e.triggerEvent("rw:feet")); m.home = { ...pos(m) }; m.gcd = 30; } soft(p); }

system.runInterval(() => {
  for (const m of pets.values()) {
    if (!m.d.ride) continue; const flies = m.d.ride === "fly";
    if (!ok(m.e)) { if (m.rider) land(m); continue; }
    if (!m.rider && system.currentTick % 4) continue; // looked for five times a second, steered every tick
    const p = quiet(() => seat(m)?.getRiders()[0]);
    if (p && p.id !== m.pid) { quiet(() => seat(m).ejectRider(p)); bar(p, "rw.ride.mine"); soft(p); continue; }
    if (!p) { if (m.rider) land(m); continue; }
    if (!m.rider) mount(m, p);
    if (flies) quiet(() => { const o = globalThis.RW_STEER, mv = o ?? p.inputInfo.getMovementVector(); steer(m.e, p, mv, o ? !!o.climb : p.inputInfo.getButtonState(InputButton.Jump) === ButtonState.Pressed, view(p)); });
    if (system.currentTick % 6 === 0) fx(m.dim, "wisp", V.up(pos(m), 0.4), m.d.realm, 1.6);
  }
}, 1);
// sent home, worn out or left behind in mid-air
hooks.off = land;
world.afterEvents.entityRemove.subscribe((ev) => { for (const m of pets.values()) if (m.rider && !ok(m.e)) land(m); });

// ---- breath
const BREATH = { hrimvald: ["icebreath", "ice", [["slowness", 4, 2]]], terravok: ["boulders", "rock", undefined], pelagyr: ["bubbles", "water", [["slowness", 3, 1]]], nyxoth: ["voidbreath", "void", [["wither", 4, 1]]],
  vythra: ["venom", "venom", [["poison", 5, 1]]], ossuron: ["breath", "void", [["wither", 4, 0]]], tempesta: ["bolts", "sonic", [["slowness", 3, 1]]], aurelwyn: ["feathers", "star", undefined], ignarok: ["breath", "fire", undefined],
  eldroot: ["roots", "thorn", [["poison", 5, 1]]], skarn: ["boulder", "rock", [["slowness", 3, 1]]], khepra: ["sunfall", "star", undefined], umbrath: ["volley", "void", [["wither", 4, 0]]], astraeon: ["lances", "lance", undefined],
  silkhara: ["webs", "thorn", [["poison", 5, 1]]], morvane: ["lantern", "water", [["slowness", 3, 1]]], brasshorn: ["cogs", "disc", undefined], nocthar: ["lanterns", "shadow", [["wither", 4, 0]]] };
export function breath(m) {
  const p = m.rider, b = BREATH[m.id]; if (!p || !b || (m.blew ?? 0) > system.currentTick) return false;
  const c = DATA[m.id].clips[b[0]]; m.blew = system.currentTick + 60; quiet(() => m.e.setProperty("rw:act", c[0])); later(c[1], () => ok(m.e) && !m.act && m.e.setProperty("rw:act", 0)); voice(m, "big");
  for (let i = 0; i < 3; i++) later(c[2][0] + i * 6, () => { if (m.rider !== p || !ok(p) || !ok(m.e)) return; const f = view(p); fx(m.dim, "glint", V.add(p.getHeadLocation(), V.mul(f, 3)), m.d.realm, 2); shoot({ e: p, d: undefined, dim: p.dimension, player: p }, b[1], { from: V.add(p.getHeadLocation(), V.mul(f, 3.4)), dir: f, speed: 1.9, dmg: 13, blast: 3, eff: b[2], fire: m.id === "ignarok" || m.id === "khepra" || m.id === "brasshorn" ? 5 : undefined, col: m.d.realm, life: 60 }); });
  sfx(m.dim, "mob.enderdragon.growl", pos(m), 0.8, 1.3); return true;
}
hooks.breath = breath;
