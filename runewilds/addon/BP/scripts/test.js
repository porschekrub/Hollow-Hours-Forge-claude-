// Automatic checks, run on a real server by an operator command:  scriptevent rw:test <name>
import { world, system, ItemStack } from "@minecraft/server";
import { DATA } from "./data.js";
import { mobs, bolts, adopt, start, hp } from "./engine.js";
import { M } from "./moves.js";
import { V, ok, near } from "./util.js";
import { WEAPONS, useWeapon, dodge, foes } from "./weapons.js";
import { sanctum, shrine, nearest, build, forget, callBoss, rift } from "./world.js";
import { REALMS, BOSS_OF, book } from "./loot.js";
import { call, steer, ridden } from "./mounts.js";
import { wayfind, eatHeart, openJournal } from "./journal.js";

const say = (good, name, more = "") => (good ? console.warn : console.error)(`[test] ${good ? "PASS" : "FAIL"} ${name} ${more}`);
let hits = 0, how = new Map();
world.afterEvents.entityHurt.subscribe((ev) => { if (globalThis.RW_DEBUG && ev.hurtEntity.typeId === "minecraft:player") { hits += ev.damage; } });
const wait = (n) => system.waitTicks(n);
const T = {
  /** every creature: chases, uses every move, hurts, dies with its own ending, leaves nothing broken */
  async moves(p, dim, only) {
    const base = { ...p.location }, bad = [], none = []; console.warn("[test] INFO player at " + JSON.stringify(base));
    for (const id of only ? only.split(",") : Object.keys(DATA)) {
      const e = dim.spawnEntity("rw:" + id, V.add(base, { x: 5, y: 0.2, z: 0 })), m = adopt(e);
      m.tgt = p; m.gcd = 9999;
      for (const v of M[id] ?? []) {
        if (!ok(e)) { bad.push(id + ":gone"); break; }
        const r = v.r ? Math.max(v.r[0] + 0.5, Math.min(v.r[1] * 0.6, 7)) : 2;
        e.teleport(V.add(base, { x: r + m.d.w / 2 + 0.3, y: (m.d.hover || 0) + 0.1, z: 0 }), { facingLocation: base });
        await wait(3); m.tgt = p; m.air = 0; m.hits = 0;
        const h = p.getComponent("minecraft:health"); h.setCurrentValue(h.effectiveMax);
        p.addEffect("health_boost", 9999, { amplifier: 20, showParticles: false }); p.addEffect("resistance", 200, { amplifier: 1, showParticles: false });
        let t = 0; hits = 0; globalThis.RW_LAND = [];
        start(m, v.c); m.gcd = 9999;
        const len = m.clip[1] + 34;
        let info = "";
        while (t++ < len && ok(e)) { if (m.act && (m.clip[2].includes(m.t + 1) || (m.leap && m.lt === 5))) { const d = V.sub(p.location, e.location), a = Math.round(((V.toYaw(d) - e.getRotation().y + 540) % 360) - 180); info += ` t${m.t} far ${(Math.hypot(d.x, d.z) - m.d.w / 2 - 0.3).toFixed(1)} turn ${a} dy ${d.y.toFixed(1)}`; } await wait(1); m.gcd = 9999; h.setCurrentValue(h.effectiveMax); }
        if (m.act) bad.push(id + ":" + v.c + " never ended");
        how.set(id + ":" + v.c, Math.round(hits)); if (!hits && !v.shield && !["howl", "sleep", "blink", "rift", "roar", "lure"].includes(v.c)) none.push(id + ":" + v.c + info + " " + globalThis.RW_LAND.join(" "));
        p.teleport(base); p.extinguishFire();
      }
      if (ok(e)) {
        e.applyDamage(5000);
        await wait(2);
        if (!ok(e) || e.getProperty("rw:act") !== 1) bad.push(id + ":no death clip");
        const len = DATA[id].clips.death[1] + 24; await wait(len);
        if (ok(e)) { bad.push(id + ":body stayed"); e.remove(); }
      }
      for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); }
      for (const x of dim.getEntities({ type: "minecraft:item" })) x.remove();
    }
    say(!bad.length, "moves", bad.join(", ")); console.warn("[test] INFO no damage seen: " + none.join(", ")); console.warn("[test] INFO damage at half resistance: " + [...how].map((x) => x.join(" ")).join(", "));
  },
  /** left alone, a creature walks up and fights by itself */
  async hunt(p, dim) {
    const base = { ...p.location }, out = [];
    for (const id of ["mossback", "frostfang", "dunescorpion", "cinderknight", "gloamwing", "iciclewraith", "gazer", "snowlurker", "skarn", "umbrath"]) {
      const h = p.getComponent("minecraft:health"); h.setCurrentValue(h.effectiveMax); p.addEffect("resistance", 400, { amplifier: 3, showParticles: false });
      const e = dim.spawnEntity("rw:" + id, V.add(base, { x: 13, y: 0.2, z: 3 })), m = adopt(e); let acts = new Set(), near0 = 99, low = 99;
      for (let t = 0; t < 240; t++) { await wait(1); if (!ok(e)) break; if (m.act) acts.add(m.act); near0 = Math.min(near0, V.flat(e.location, p.location)); low = Math.min(low, h.currentValue); }
      out.push(`${id}(${[...acts].join("/")} near ${near0.toFixed(1)} hp ${low.toFixed(0)})`); if (!acts.size) out.push("!" + id);
      quiet(e); p.teleport(base); p.extinguishFire();
      for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); }
    }
    say(!out.some((x) => x.startsWith("!")), "hunt", out.join(" "));
  },
  async weapons(p, dim) {
    const base = { ...p.location }, out = [], bad = [];
    for (const id of Object.keys(WEAPONS)) {
      p.teleport(base, { rotation: { x: 4, y: 0 } }); await wait(4);
      const z = []; for (let i = 0; i < 4; i++) { const e = dim.spawnEntity("minecraft:zombie", V.add(base, { x: i - 1.5, y: 0, z: 4 + i * 0.7 })); e.addEffect("resistance", 200, { amplifier: 1 }); e.addEffect("slowness", 200, { amplifier: 6 }); z.push([e, e.getComponent("minecraft:health").currentValue]); }
      await wait(6);
      p.getComponent("minecraft:inventory").container.setItem(0, new ItemStack("rw:" + id, 1)); p.selectedSlotIndex = 0;
      if (!useWeapon(p, id)) bad.push(id + " did not fire");
      if (useWeapon(p, id)) bad.push(id + " no cooldown");
      await wait(60);
      const hurt = z.filter(([e, h]) => !ok(e) || e.getComponent("minecraft:health").currentValue < h).length;
      out.push(id + ":" + hurt); if (!hurt) bad.push(id + " hit nothing");
      for (const [e] of z) if (ok(e)) e.remove();
    }
    p.teleport(base); say(!bad.length, "weapons", out.join(" ") + " " + bad.join(", "));
  },
  async places(p, dim) {
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    const bad = [], out = []; let n = 0;
    for (const r of REALMS) {
      const s = { key: "rw:t" + r, realm: r, x: -40 + n * 0, z: -40, cx: 0, cz: 0 }; n++;
      const got = await new Promise((done) => { const a = build(dim, { ...s }, done); if (!a) done(a); });
      if (!got) { bad.push(r + " not built " + world.getDynamicProperty(s.key)); forget(s); continue; }
      await wait(5);
      const al = dim.getBlock({ x: got.x, y: got.y + 3, z: got.z })?.typeId, all = dim.getEntities({ families: ["rw"] }), mimic = all.find((e) => e.typeId === "rw:mimic");
      let chests = 0, stuff = 0; for (let x = -9; x <= 9; x++) for (let z = -9; z <= 9; z++) { const b = dim.getBlock({ x: got.x + x, y: got.y + 1, z: got.z + z }); if (b?.typeId === "minecraft:chest") { chests++; const c = b.getComponent("minecraft:inventory").container; stuff += c.size - c.emptySlotsCount; } }
      out.push(`${r}: altar ${al} chests ${chests} items ${stuff} guards ${all.length} mimic ${!!mimic} asleep ${mimic?.getProperty("rw:asleep")}`);
      if (al !== "rw:altar" || chests < 2 || stuff < 6 || all.length < 5) bad.push(r);
      if (r === "gloam") { let leaf = 0; for (let x = -6; x <= 6; x++) for (let y = 14; y < 26; y++) for (let z = -17; z <= -6; z++) if (dim.getBlock({ x: got.x + x, y: got.y + y, z: got.z + z })?.typeId.includes("leaves")) leaf++; out.push("leaves " + leaf); if (leaf < 200) bad.push("bare tree"); }
      for (const e of all) { mobs.delete(e.id); e.remove(); }
      forget(s);
      for (let y = 0; y < 26; y += 8) dim.runCommand(`fill ${got.x - 17} ${got.y + 1 + y} ${got.z - 17} ${got.x + 17} ${got.y + 8 + y} ${got.z + 17} air`);
      dim.runCommand(`fill ${got.x - 17} ${got.y} ${got.z - 17} ${got.x + 17} ${got.y} ${got.z + 17} grass_block`);
      await wait(5);
    }
    say(!bad.length, "places", out.join(" | ") + " " + bad.join(", "));
  },
  async boss(p, dim) {
    const c = { x: Math.floor(p.location.x) + 4, y: Math.floor(p.location.y), z: Math.floor(p.location.z) }, out = [], bad = [];
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const r of ["gloam", "star"]) {
      if (!callBoss(dim, c, r, p)) { bad.push(r + " not called"); continue; }
      await wait(60);
      const e = dim.getEntities({ families: ["rw_boss"] })[0]; if (!e) { bad.push(r + " no boss"); continue; }
      const m = mobs.get(e.id), h0 = hp(m); e.applyDamage(50, { cause: "entityAttack", damagingEntity: p }); await wait(2); if (hp(m) < h0) bad.push(r + " hurt while rising");
      await wait(DATA[BOSS_OF[r]].clips.rise[1]); e.applyDamage(50, { cause: "entityAttack", damagingEntity: p }); await wait(3); if (hp(m) >= h0) bad.push(r + " cannot be hurt");
      const acts = new Set(); for (let i = 0; i < 300; i++) { await wait(1); if (m.act) acts.add(m.act); }
      const hc = e.getComponent("minecraft:health"); hc.setCurrentValue(hc.effectiveMax * 0.4); for (let i = 0; i < 300; i++) { await wait(1); if (m.act) acts.add(m.act + "*"); }
      out.push(r + ": " + [...acts].join(" ")); if (acts.size < 4) bad.push(r + " few moves");
      e.applyDamage(9999, { cause: "entityAttack", damagingEntity: p }); await wait(DATA[BOSS_OF[r]].clips.death[1] + 30);
      if (ok(e)) bad.push(r + " body stayed");
      const items = dim.getEntities({ type: "minecraft:item" }).map((x) => x.getComponent("minecraft:item").itemStack.typeId); out.push("loot " + items.join(" "));
      if (!items.some((x) => x === "rw:starfall" || x === "rw:heart_gloam")) bad.push(r + " no reward");
      for (const x of [...dim.getEntities({ families: ["rw"] }), ...dim.getEntities({ type: "minecraft:item" })]) { mobs.delete(x.id); x.remove(); }
      if (!book(p)[BOSS_OF[r]]) bad.push(r + " not in journal");
    }
    say(!bad.length, "boss", out.join(" | ") + " " + bad.join(", "));
  },
  async items(p, dim) {
    const bad = [], c = p.getComponent("minecraft:inventory").container;
    for (const id of ["journal", "wayfinder", "rift_horn", "wild_heart", "altar", "stag_charm", "wyvern_whistle", "runeguard_helmet", "runeguard_chestplate", "runeguard_leggings", "runeguard_boots", ...Object.keys(WEAPONS), ...[...REALMS, "star"].flatMap((r) => ["essence_" + r, "sigil_" + r]), ...REALMS.map((r) => "heart_" + r)]) { try { new ItemStack("rw:" + id, 1); } catch (e) { bad.push(id + " " + e); } }
    const has = Array.from({ length: c.size }, (_, i) => c.getItem(i)?.typeId); if (!has.includes("rw:journal") || !has.includes("rw:wayfinder")) bad.push("no starter gifts " + has.filter(Boolean));
    for (const r of [...REALMS, "star"]) wayfind(p, r);
    const h0 = p.getComponent("minecraft:health").effectiveMax; eatHeart(p); await wait(5); const h1 = p.getComponent("minecraft:health").effectiveMax; if (h1 <= h0) bad.push(`heart ${h0} ${h1}`);
    if (!dodge(p)) bad.push("no dodge"); await wait(20);
    openJournal(p).catch((e) => console.error("[test] FAIL journal " + e));
    say(!bad.length, "items", bad.join(", "));
  },
  async mounts(p, dim) {
    const bad = [], out = [], base = { ...p.location };
    const s = call(p, "rw:stag_charm"); await wait(12); if (ridden(p)?.typeId !== "rw:pet_hollowstag") bad.push("not on the stag"); out.push("seat " + (p.location.y - s.location.y).toFixed(2));
    quiet({ remove: () => s.getComponent("minecraft:rideable").ejectRider(p) }); await wait(3); if (call(p, "rw:stag_charm") !== "home") bad.push("stag stays");
    const w = call(p, "rw:wyvern_whistle"); await wait(12); if (ridden(p)?.typeId !== "rw:pet_ashwing") bad.push("not on the wyvern"); out.push("seat " + (p.location.y - w.location.y).toFixed(2));
    const a = { ...w.location }; p.setRotation({ x: -20, y: 0 }); for (let i = 0; i < 40; i++) { steer(w, p, { x: 0, y: 1 }, false); await wait(1); } const d = V.dist(a, w.location); out.push(`flew ${d.toFixed(1)} up ${(w.location.y - a.y).toFixed(1)}`); if (d < 8) bad.push("does not fly");
    call(p, "rw:wyvern_whistle"); await wait(30); w.remove(); p.teleport(base); p.addEffect("slow_falling", 100); say(!bad.length, "mounts", out.join(" ") + " " + bad.join(", "));
  },
  async rift(p, dim) {
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); rift(p); let most = 0, t = 0, waves = 0, last = 0;
    while (t++ < 160) { await wait(10); const a = dim.getEntities({ families: ["rw"] }).filter((e) => mobs.get(e.id)?.dead === undefined); if (a.length && last === 0) waves++; last = a.length; most = Math.max(most, a.length); if (t % 6 === 0) for (const e of a) e.applyDamage(900, { cause: "entityAttack", damagingEntity: p }); if (dim.getEntities({ type: "minecraft:item" }).some((x) => x.getComponent("minecraft:item").itemStack.typeId === "minecraft:diamond")) break; }
    say(t < 160 && waves >= 5, "rift", `waves ${waves} most ${most} t ${t}`);
    for (const x of [...dim.getEntities({ families: ["rw"] }), ...dim.getEntities({ type: "minecraft:item" })]) { mobs.delete(x.id); x.remove(); }
  },
  /** monsters turn up on their own at night */
  async wild(p, dim) {
    const seen = new Map(), sub = world.afterEvents.entitySpawn.subscribe((ev) => { if (ok(ev.entity) && ev.entity.typeId.startsWith("rw:") && ev.cause === "Spawned") seen.set(ev.entity.typeId, (seen.get(ev.entity.typeId) ?? 0) + 1); });
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (let i = 0; i < 90 && seen.size < 3; i++) await wait(20);
    world.afterEvents.entitySpawn.unsubscribe(sub); say(seen.size > 0, "wild", [...seen].map((x) => x.join(" ")).join(", "));
  },
  /** walking toward a sanctum makes it rise, and the same for a shrine */
  async explore(p, dim) {
    const out = [], bad = [], base = { ...p.location };
    const s = nearest({ x: 700, z: 700 }); const pre = (x, z, n) => dim.runCommand(`tickingarea add circle ${x} -60 ${z} 4 ${n}`); pre(s.x, s.z, "ex1"); await wait(60); p.teleport({ x: s.x - 40, y: -59, z: s.z });
    for (let i = 0; i < 60 && !sanctum(s.cx, s.cz).done; i++) await wait(10);
    await wait(60); const n = sanctum(s.cx, s.cz); out.push(`sanctum ${n.realm} ${n.done} ${n.x},${n.y},${n.z} ${n.done ? dim.getBlock({ x: n.x, y: n.y + 3, z: n.z })?.typeId : ""}`); if (!n.done || dim.getBlock({ x: n.x, y: n.y + 3, z: n.z })?.typeId !== "rw:altar") bad.push("no sanctum");
    let m; for (let i = 9; i < 30 && !m; i++) { const q = shrine(i, 9); if (q && !q.done && nearest(q).dist > 90) m = q; }
    pre(m.x, m.z, "ex2"); await wait(60); p.teleport({ x: m.x - 30, y: -59, z: m.z }); for (let i = 0; i < 40 && !shrine(m.cx, m.cz).done; i++) await wait(10);
    await wait(30); out.push(`shrine ${shrine(m.cx, m.cz).done} ${dim.getEntities({ location: { x: m.x, y: -59, z: m.z }, maxDistance: 12, families: ["rw"] }).length} creatures`); if (!shrine(m.cx, m.cz).done) bad.push("no shrine");
    p.teleport(base); say(!bad.length, "explore", out.join(" | ") + " " + bad.join(", "));
  },
  /** real hills, forests and water: do sanctums and shrines find a place, and does the game stay smooth while they rise? */
  async terrain(p, dim) {
    const out = [], bad = []; let good = 0, n = 0;
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const [i, j] of [[0, 0], [1, 0], [0, 1], [-1, -1], [2, 1], [-2, 1], [1, -2], [3, 0]]) {
      const s = sanctum(i, j); if (s.done) continue; n++;
      dim.runCommand(`tickingarea add circle ${s.x} 64 ${s.z} 4 tt`); for (let k = 0; k < 60; k++) { await wait(5); try { if (dim.getTopmostBlock({ x: s.x + 54, z: s.z + 42 }) && dim.getTopmostBlock({ x: s.x - 46, z: s.z - 54 }) && dim.getTopmostBlock({ x: s.x - 46, z: s.z + 42 }) && dim.getTopmostBlock({ x: s.x + 50, z: s.z - 54 })) break; } catch { /* loading */ } }
      const t0 = Date.now(); let slow = 0, on = true, last = Date.now(); const id = system.runInterval(() => { const d = Date.now() - last; last = Date.now(); if (on) slow = Math.max(slow, d); }, 1);
      let got; for (let k = 0; k < 40 && !got; k++) { got = await new Promise((done) => { const a = build(dim, s, done); if (!a) done(a); }); if (!got) { if (world.getDynamicProperty(s.key)) break; await wait(10); } } on = false; await wait(4); system.clearRun(id);
      if (got) { good++; const al = dim.getBlock({ x: got.x, y: got.y + 3, z: got.z })?.typeId; if (al !== "rw:altar") bad.push("no altar"); let air = 0; for (let a = 0; a < 8; a++) { const b = dim.getBlock({ x: got.x + Math.round(Math.cos(a) * 9), y: got.y - 1, z: got.z + Math.round(Math.sin(a) * 9) }); if (b?.isAir || b?.isLiquid) air++; } out.push(`${s.realm} y${got.y} ${dim.getBlock({ x: got.x, y: got.y + 1, z: got.z + 14 })?.typeId.slice(10)} moved ${Math.round(Math.hypot(got.x - s.x, got.z - s.z))} hollow ${air}/8 guards ${dim.getEntities({ location: got, maxDistance: 24, families: ["rw"] }).length} ${Date.now() - t0}ms worst tick ${slow}ms`); } else out.push(`${s.realm} none ${world.getDynamicProperty(s.key)}`);
      for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); }
      dim.runCommand("tickingarea remove tt");
    }
    say(!bad.length && good >= n * 0.6, "terrain", `${good} of ${n} | ` + out.join(" | ") + " " + bad.join(", "));
  },
  async probe(p, dim) {
    const out = []; let d; try { d = world.getDimension("rw:isles"); out.push("dim " + d.id + " " + JSON.stringify(d.heightRange)); p.teleport({ x: 0, y: 100, z: 0 }, { dimension: d }); d.runCommand("tickingarea add circle 0 64 0 3 qq"); await wait(80); out.push("at " + p.dimension.id); d.setBlockType({ x: 0, y: 90, z: 0 }, "minecraft:stone"); out.push("block " + d.getBlock({ x: 0, y: 90, z: 0 })?.typeId + " biome " + d.getBiome({ x: 0, y: 90, z: 0 }).id); } catch (e) { out.push("ERR " + e); }
    try { p.teleport({ x: 0, y: 200, z: 0 }, { dimension: dim }); await wait(20); const c = {}; for (let i = 0; i < 6; i++) { const X = i * 400; dim.runCommand(`tickingarea add circle ${X} 64 0 3 pp`); await wait(140); for (let a = -40; a <= 40; a += 20) for (let b = -40; b <= 40; b += 20) { try { const t = dim.getTopmostBlock({ x: X + a, z: b }); const n = dim.getBiome(t.location).id + "/" + t.typeId.slice(10); c[n] = (c[n] ?? 0) + 1; } catch (e) { c.x = (c.x ?? 0) + 1; } } dim.runCommand("tickingarea remove pp"); } out.push(JSON.stringify(c)); } catch (e) { out.push("ERR " + e); }
    say(true, "probe", out.join(" | "));
  },
  /** how long one tick of the add-on takes with a crowd */
  async load(p, dim) {
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    const ids = Object.keys(DATA).filter((k) => !DATA[k].boss); let n = 0;
    for (const id of ids) { dim.spawnEntity("rw:" + id, V.add(p.location, { x: (n % 7) * 3 - 9, y: 0.2, z: 5 + Math.floor(n / 7) * 3 })); n++; }
    await wait(40); const t0 = Date.now(); await wait(200); const ms = (Date.now() - t0) / 200;
    say(ms < 58, "load", `${n} creatures, ${ms.toFixed(1)} ms per tick (50 is full speed)`);
    for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); }
  },
};
const quiet = (e) => { try { e.remove(); } catch { /* gone */ } };
let q = Promise.resolve();
system.afterEvents.scriptEventReceive.subscribe((ev) => {
  if (ev.id !== "rw:test") return;
  globalThis.RW_DEBUG = true;
  const [name, arg] = ev.message.trim().split(/\s+/);
  q = q.then(async () => { const p = world.getAllPlayers()[0]; if (!p || !T[name]) return say(false, name, "no player or test"); try { await T[name](p, p.dimension, arg); } catch (e) { say(false, name, e + " " + e.stack); } });
});
