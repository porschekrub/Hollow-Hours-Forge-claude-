// Two creatures that carry you: a stag that runs, and a wyvern that flies where you look.
import { world, system, ButtonState, InputButton } from "@minecraft/server";
import { V, rnd, clamp, wrap, ok, quiet, later, fx, sfx } from "./util.js";
import { shoot } from "./engine.js";
import { DATA } from "./data.js";

const OF = { "rw:stag_charm": ["rw:pet_hollowstag", "gloam", "mob.horse.idle"], "rw:wyvern_whistle": ["rw:pet_ashwing", "ember", "mob.enderdragon.growl"] };
const tag = (p) => "rwo" + p.id;
export const ridden = (p) => quiet(() => p.getComponent("minecraft:riding")?.entityRidingOn);
const flights = new Map(), breath = new Map();
export function call(p, item) {
  const [type, col, voice] = OF[item], dim = p.dimension, on = ridden(p);
  if (on?.typeId === "rw:pet_ashwing" && item === "rw:wyvern_whistle") return fire(p, on);
  const mine = dim.getEntities({ type, tags: [tag(p)] });
  for (const e of mine) { fx(dim, "burst", V.up(e.location, 1), col, 2.4); e.remove(); }
  if (mine.length) { sfx(dim, "random.fizz", p.location, 0.6, 1.4); return "home"; }
  const f = p.getViewDirection(), at = V.add(p.location, { x: f.x * 1.5, y: 0.2, z: f.z * 1.5 }), e = dim.spawnEntity(type, at);
  e.addTag(tag(p)); quiet(() => e.setRotation({ x: 0, y: p.getRotation().y }));
  fx(dim, "vortex", at, col, 2.4); fx(dim, "burst", V.up(at, 1), col, 2.6); sfx(dim, voice, at, 1, type === "rw:pet_ashwing" ? 1.6 : 0.8);
  later(6, () => { quiet(() => e.getComponent("minecraft:rideable").addRider(p)); if (type === "rw:pet_ashwing") { flights.set(e.id, { e, p }); quiet(() => p.onScreenDisplay.setActionBar({ translate: "rw.fly" })); e.applyImpulse({ x: 0, y: 0.6, z: 0 }); } });
  return e;
}
function fire(p, e) {
  if ((breath.get(p.id) ?? 0) > system.currentTick) return;
  breath.set(p.id, system.currentTick + 22);
  const c = DATA.ashwing.clips.fireball; quiet(() => e.setProperty("rw:act", c[0])); later(c[1], () => ok(e) && e.setProperty("rw:act", 0));
  later(c[2][0] - 5, () => { if (!ok(p) || !ok(e)) return; const f = p.getViewDirection(); shoot({ e: p, d: undefined, dim: p.dimension, player: p }, "fire", { from: V.add(p.getHeadLocation(), V.mul(f, 2.6)), dir: f, speed: 1.9, dmg: 16, blast: 3, fire: 5, col: "ember", life: 60 }); });
}
export function steer(e, p, mv, climb) {
  const f = p.getViewDirection(), l = Math.hypot(f.x, f.z) || 1, v = e.getVelocity(), sp = 1.5;
  const want = { x: f.x * mv.y * sp + (f.z / l) * mv.x * 0.7, y: f.y * mv.y * sp + (climb ? 0.75 : 0) - (Math.abs(mv.y) < 0.1 && !climb ? 0.02 : 0), z: f.z * mv.y * sp - (f.x / l) * mv.x * 0.7 };
  if (!mv.x && !mv.y && !climb) { const h = Math.hypot(v.x, v.z); if (h < 0.01 && Math.abs(v.y) < 0.03) return; } // nothing asked: it hangs in the air
  e.applyImpulse({ x: (want.x - v.x) * 0.16, y: (want.y - v.y) * 0.16, z: (want.z - v.z) * 0.16 });
  const c = e.getRotation().y, d = wrap(p.getRotation().y - c); if (Math.abs(d) > 1) e.setRotation({ x: 0, y: c + clamp(d * 0.3, -14, 14) });
}
system.runInterval(() => {
  for (const [id, k] of flights) {
    if (!ok(k.e)) { flights.delete(id); continue; }
    try {
      const on = ok(k.p) && ridden(k.p)?.id === id;
      if (on) { k.was = true; steer(k.e, k.p, k.p.inputInfo.getMovementVector(), k.p.inputInfo.getButtonState(InputButton.Jump) === ButtonState.Pressed); }
      else {
        if (k.was) { k.was = false; if (ok(k.p) && !k.p.isOnGround) k.p.addEffect("slow_falling", 100, { amplifier: 0, showParticles: false }); }
        const v = k.e.getVelocity(); k.e.applyImpulse({ x: -v.x * 0.15, y: (-0.12 - v.y) * 0.12, z: -v.z * 0.15 }); // settles gently and waits
      }
    } catch { /* between chunks */ }
  }
}, 1);
// a wyvern found again after loading the world
world.afterEvents.entityLoad.subscribe((ev) => { const e = ev.entity; if (quiet(() => e.typeId) === "rw:pet_ashwing") flights.set(e.id, { e, p: undefined }); });
system.runInterval(() => { for (const p of world.getAllPlayers()) { const e = ridden(p); if (e?.typeId === "rw:pet_ashwing" && flights.get(e.id)?.p !== p) flights.set(e.id, { e, p }); } }, 10);
world.afterEvents.itemUse.subscribe((ev) => { if (OF[ev.itemStack?.typeId]) quiet(() => call(ev.source, ev.itemStack.typeId)); });
