// Automatic checks, run on a real server by an operator command:  scriptevent rw:test <name>
import { SPIRE, openGate, raiseTower, enter, tower } from "./dungeon.js";
import { world, system, ItemStack } from "@minecraft/server";
import { DATA } from "./data.js";
import { mobs, pets, bolts, adopt, start, hp, hooks } from "./engine.js";
import { roster, mine, bind, throwOrb, call as callPet, home, comeBack, layEgg, feed, NESTS } from "./pets.js";
import { M } from "./moves.js";
import { V, ok, near, DODGE } from "./util.js";
import { WEAPONS, useWeapon, dodge, foes, strike } from "./weapons.js";
import { KINDS, LIFT } from "./sites.js";
import { SKY, island, raiseIsland, travel } from "./sky.js";
import { site, nearestSite, sanctum, shrine, nearest, build, forget, callBoss, rift, lair, ringOut, offer, COURT, muster, guard, surface } from "./world.js";
import { REALMS, BOSS_OF, book } from "./loot.js";
import { call, steer, ridden } from "./mounts.js";
import { ride, breath } from "./ride.js";
import { eatHeart, openJournal } from "./journal.js";
import { growth, gain, raise, unlearn, body, TOP } from "./growth.js";
import { guild, quest, board, claim, buy, tally, rank, STORE, RANKS } from "./guild.js";
import { SETS, worn } from "./armory.js";
import { treasure } from "./loot.js";
import { ELEMENTS, SPELLS, spellsOf, known, cast, mana, element, attune } from "./magic.js";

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
        if (DATA[id].egg) { if (ok(e) || dim.getEntities({ type: "rw:egg_" + id }).length !== 1) bad.push(id + ":no egg"); for (const x of dim.getEntities({ families: ["rw_egg"] })) x.remove(); } else if (DATA[id].boss) { if (!ok(e) || !m.fallen) bad.push(id + ":does not lie still"); else { const y = e.location.y - base.y; await wait(20); if (Math.abs(e.location.y - base.y - (DATA[id].lie ?? 0)) > 0.7) bad.push(`${id}:lies at ${y.toFixed(2)} then ${(e.location.y - base.y).toFixed(2)}`); m.fallen = 3; await wait(8); if (ok(e)) bad.push(id + ":never goes"); } }
        else if (ok(e)) { bad.push(id + ":body stayed"); e.remove(); }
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
  async guild(p, dim) {
    const bad = [], out = [], base = { ...p.location }, c = p.getComponent("minecraft:inventory").container; alone(dim); c.clearAll();
    for (const id of Object.keys(STORE)) { try { new ItemStack("rw:" + id, 1); } catch (e) { bad.push("no item " + id); } }
    for (const s of SETS) for (const k of ["helmet", "chestplate", "leggings", "boots"]) { try { new ItemStack(`rw:${s}_${k}`, 1); } catch (e) { bad.push(`no item ${s} ${k}`); } }
    for (let i = 0; i < 300; i++) for (const [id, n] of treasure([...REALMS, "star"][i % 6], i % 2)) { if (/guildmaster|duskfang|oathkeeper|nullstar|wayfinder/.test(id)) bad.push("chest gives " + id); try { new ItemStack(id, n); } catch (e) { bad.push(`chest ${id} ${n}`); } }
    p.setDynamicProperty("rw:guild", undefined); const g = guild(p); Object.assign(g, { s: 0, m: 0, d: -1, b: [], a: [], n: 0, x: {} });
    for (let r = 0; r < RANKS.length; r++) for (const k of ["hunt", "cull", "gather", "dodge", "elite", "rift", "boss"]) for (let i = 0; i < 9; i++) { const q = quest(r, k); if (!(q.n > 0) || !(q.m > 0) || (q.t === undefined)) bad.push(`quest ${r} ${k} ${JSON.stringify(q)}`); }
    const b = board(p); out.push("board " + b.map((q) => q.k + ":" + q.t + "x" + q.n).join(" ")); if (b.length < 5) bad.push("board " + b.length);
    const q = { k: "hunt", t: "thornling", n: 2, h: 0, m: 32 }; g.a.push(q); if (claim(p, q)) bad.push("paid early");
    for (let i = 0; i < 2; i++) { const e = dim.spawnEntity("rw:thornling", V.add(base, { x: 2, y: 0.2, z: 1 })); adopt(e); await wait(6); strike(p, e, 500); await wait(14); }
    if (q.h !== 2) bad.push("hunt counted " + q.h); if (!claim(p, q)) bad.push("not paid"); if (g.m !== 32 || rank(g) !== 1) bad.push(`marks ${g.m} rank ${rank(g)}`);
    const e = { k: "gather", t: "frost", n: 5, h: 0, m: 6 }; g.a.push(e); if (claim(p, e)) bad.push("gather free"); c.addItem(new ItemStack("rw:essence_frost", 7)); if (!claim(p, e)) bad.push("gather not taken"); let left = 0; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === "rw:essence_frost") left += c.getItem(i).amount; if (left !== 2) bad.push("left " + left);
    if (buy(p, "nullstar") !== "rw.s.rank") bad.push("rank ignored"); if (buy(p, "guild_tonic")) bad.push("no tonic"); g.m = 500; g.s = 700; if (buy(p, "nullstar")) bad.push("no nullstar"); if (g.m !== 320) bad.push("cost " + g.m); if ((JSON.parse(p.getDynamicProperty("rw:guild") ?? "{}").m) !== 320) bad.push("not saved");
    const eq = p.getComponent("minecraft:equippable"); for (const s of SETS) { for (const [k, sl] of [["helmet", "Head"], ["chestplate", "Chest"], ["leggings", "Legs"], ["boots", "Feet"]]) eq.setEquipment(sl, new ItemStack(`rw:${s}_${k}`, 1)); if (worn(p) !== s) bad.push("set " + s + " " + worn(p)); await wait(22); const z = dim.spawnEntity("minecraft:zombie", V.add(base, { x: 1, y: 0, z: 1 })); await wait(2); p.applyDamage(2, { cause: "entityAttack", damagingEntity: z }); await wait(6); if (ok(z)) z.remove(); } for (const sl of ["Head", "Chest", "Legs", "Feet"]) eq.setEquipment(sl, undefined);
    say(!bad.length, "guild", out.join(" ") + " " + bad.slice(0, 20).join(", "));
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
  async magic(p, dim, only) {
    const base = { ...p.location }, out = [], bad = [], SOFT = ["healing_spring", "feather_veil", "stoneskin", "night_veil"], h = p.getComponent("minecraft:health"); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const el of only ? [only] : ELEMENTS) {
      p.setDynamicProperty("rw:el", el); growth(p).l = 40; for (const k of ["speed", "damage", "health"]) growth(p)[k] = 0; body(p);
      if (spellsOf(el).length !== 6) bad.push(el + " has " + spellsOf(el).length);
      const other = spellsOf(ELEMENTS.find((x) => x !== el))[0]; if (cast(p, other)) bad.push(el + " casts " + other);
      for (const id of spellsOf(el)) {
        try { new ItemStack("rw:spell_" + id, 1); } catch (e) { bad.push("no item " + id); }
        alone(dim); p.teleport(base, { rotation: { x: 8, y: 0 } }); await wait(6); const z = []; for (let i = 0; i < 5; i++) { const e = dim.spawnEntity("minecraft:zombie", V.add(base, { x: i - 2, y: 0, z: 3.5 + i * 0.8 })); e.addEffect("resistance", 600, { amplifier: 1 }); e.addEffect("slowness", 600, { amplifier: 6 }); e.addEffect("fire_resistance", 1); z.push([e, e.getComponent("minecraft:health").currentValue]); }
        await wait(6); p.setDynamicProperty("rw:sel", id); h.setCurrentValue(Math.max(4, h.effectiveMax - 10)); const was = h.currentValue, m0 = mana(p);
        if (!cast(p, id)) { bad.push(id + " did not cast"); continue; } if (mana(p) >= m0) bad.push(id + " is free"); if (cast(p, id)) bad.push(id + " no cooldown");
        let seen = false; for (let i = 0; i < 150; i++) { await wait(1); if (i === 12) seen = id === "feather_veil" ? (DODGE.get(p.id) ?? 0) > system.currentTick : id === "stoneskin" ? !!p.getEffect("absorption") : id === "night_veil" ? !!p.getEffect("invisibility") : false; if (!SOFT.includes(id) && i > 20 && z.some(([e, v]) => !ok(e) || e.getComponent("minecraft:health").currentValue < v)) { if (i > 60) break; } }
        const hurt = z.filter(([e, v]) => !ok(e) || (e.getComponent("minecraft:health")?.currentValue ?? 0) < v).length; if (id === "healing_spring") seen = h.currentValue > was; out.push(id + ":" + (SOFT.includes(id) ? (seen ? "ok" : "no") : hurt)); if (SOFT.includes(id) ? !seen : !hurt) bad.push(id + (SOFT.includes(id) ? " does nothing" : " hits nothing"));
        for (const [e] of z) if (ok(e)) e.remove(); for (let i = 0; i < 60 && mana(p) < 90; i++) await wait(10);
      }
    }
    for (const e of dim.getEntities({ families: ["rw_hazard"] })) e.remove(); p.teleport(base); p.removeEffect("resistance"); say(!bad.length, "magic", out.join(" ") + " " + bad.join(", "));
  },
  async levels(p, dim) {
    const bad = [], out = [], base = { ...p.location }; alone(dim); p.setDynamicProperty("rw:lv", undefined); const g0 = growth(p); Object.assign(g0, { l: 1, x: 0, pt: 0, speed: 0, damage: 0, health: 0 }); body(p); await wait(5);
    const h = p.getComponent("minecraft:health"), top0 = h.effectiveMax;
    const hit = async () => { const e = dim.spawnEntity("minecraft:iron_golem", V.add(base, { x: 0, y: 0, z: 3 })); await wait(4); const a = e.getComponent("minecraft:health"), v = a.currentValue; e.applyDamage(20, { cause: "entityAttack", damagingEntity: p }); await wait(4); const lost = v - a.currentValue; e.remove(); return lost; };
    const plain = await hit(); const z = dim.spawnEntity("minecraft:zombie", V.add(base, { x: 0, y: 0, z: 3 })); await wait(3); const x0 = g0.x; z.applyDamage(999, { cause: "entityAttack", damagingEntity: p }); await wait(5); if (g0.x <= x0) bad.push("no xp for a zombie");
    const x1 = g0.x + g0.l * 1000, m = dim.spawnEntity("rw:mossback", V.add(base, { x: 0, y: 0, z: 4 })); await wait(30); strike(p, m, 999); await wait(90); if (g0.x + g0.l * 1000 <= x1) bad.push("no xp for a mossback"); out.push(`xp ${g0.x}`);
    gain(p, 4000); out.push(`level ${g0.l} points ${g0.pt}`); if (g0.l < 12 || g0.pt !== g0.l - 1) bad.push("levels " + g0.l + "/" + g0.pt);
    for (let i = 0; i < 4; i++) if (!raise(p, "damage") || !raise(p, "health")) bad.push("cannot raise"); if (!raise(p, "speed")) bad.push("no speed"); await wait(6);
    const more = await hit(); out.push(`damage ${plain.toFixed(1)} to ${more.toFixed(1)}`); if (Math.abs(more / plain - 1.2) > 0.03) bad.push("damage points"); out.push(`health ${top0} to ${h.effectiveMax}`); if (h.effectiveMax !== top0 + 16) bad.push("health points"); if (p.getEffect("speed")?.amplifier !== 0) bad.push("speed points");
    p.runCommand("effect @s clear"); await wait(110); if (h.effectiveMax !== top0 + 16 || p.getEffect("speed")?.amplifier !== 0) bad.push("blessings do not come back");
    const kept = JSON.parse(p.getDynamicProperty("rw:lv") ?? "{}"); if (kept.l !== g0.l || kept.damage !== 4) bad.push("not saved"); p.addLevels(6); if (!unlearn(p) || g0.pt !== g0.l - 1 || g0.damage) bad.push("points do not come back"); await wait(6); if (h.effectiveMax !== top0) bad.push("health stays " + h.effectiveMax);
    while (raise(p, "damage")); if (g0.damage > 20 || g0.pt < 0) bad.push("too many"); gain(p, 1e6); if (g0.l !== TOP || g0.pt + g0.damage !== TOP - 1) bad.push("top " + g0.l + " " + g0.pt);
    attune(p, "wind"); const c = p.getComponent("minecraft:inventory").container, ids = Array.from({ length: c.size }, (_, i) => c.getItem(i)?.typeId); for (const id of ["rw:focus", "rw:grimoire"]) if (!ids.includes(id)) bad.push("no " + id); if (element(p) !== "wind" || known(p).length !== 6) bad.push("element");
    say(!bad.length, "levels", out.join(", ") + " " + bad.join(", "));
  },
  async places(p, dim) {
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    const bad = [], out = []; let n = 0; wipe(dim, { x: -40, y: Math.floor(p.location.y) - 1, z: -40 }, 60); for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } await wait(5); // a shrine may have grown here on its own
    for (const r of REALMS) {
      const s = { key: "rw:t" + r, realm: r, x: -40 + n * 0, z: -40, cx: 0, cz: 0 }; n++;
      const got = await new Promise((done) => { const a = build(dim, { ...s }, done); if (!a) done(a); });
      if (!got) { bad.push(r + " not built " + world.getDynamicProperty(s.key)); forget(s); continue; }
      await wait(5);
      const al = dim.getBlock({ x: got.x, y: got.y + 3, z: got.z })?.typeId, all = dim.getEntities({ families: ["rw"] }), mimic = all.find((e) => e.typeId === "rw:mimic");
      let chests = 0, stuff = 0; for (let x = -12; x <= 12; x++) for (let z = -12; z <= 12; z++) { const b = dim.getBlock({ x: got.x + x, y: got.y + 1, z: got.z + z }); if (b?.typeId === "minecraft:chest") { chests++; const c = b.getComponent("minecraft:inventory").container; stuff += c.size - c.emptySlotsCount; } }
      out.push(`${r}: altar ${al} chests ${chests} items ${stuff} guards ${all.length} mimic ${!!mimic} asleep ${mimic?.getProperty("rw:asleep")}`);
      if (al !== "rw:altar" || chests < 2 || stuff < 3 || all.length < 5) bad.push(r);
      if (r === "gloam") { let leaf = 0; for (let x = -6; x <= 6; x++) for (let y = 14; y < 26; y++) for (let z = -17; z <= -6; z++) if (dim.getBlock({ x: got.x + x, y: got.y + y, z: got.z + z })?.typeId.includes("leaves")) leaf++; out.push("leaves " + leaf); if (leaf < 200) bad.push("bare tree"); }
      for (const e of all) { mobs.delete(e.id); e.remove(); }
      forget(s);
      wipe(dim, got, 60);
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
      if (m.d.egg ? ok(e) : !ok(e) || !m.fallen) bad.push(r + (m.d.egg ? " body stays" : " does not lie still")); if (!callBoss(dim, { x: c.x + 12, y: c.y, z: c.z }, "frost", p)) bad.push(r + " a fallen boss blocks the next"); await wait(70); for (const x of dim.getEntities({ type: "rw:skarn" })) { mobs.delete(x.id); x.remove(); }
      const items = dim.getEntities({ type: "minecraft:item" }).map((x) => x.getComponent("minecraft:item").itemStack.typeId); out.push("loot " + items.join(" "));
      if (!items.some((x) => x === "rw:starfall" || x === "rw:heart_gloam")) bad.push(r + " no reward");
      for (const x of [...dim.getEntities({ families: ["rw"] }), ...dim.getEntities({ type: "minecraft:item" })]) { mobs.delete(x.id); x.remove(); }
      if (!book(p)[BOSS_OF[r]]) bad.push(r + " not in journal");
    }
    say(!bad.length, "boss", out.join(" | ") + " " + bad.join(", "));
  },
  async items(p, dim) {
    const bad = [], c = p.getComponent("minecraft:inventory").container;
    for (const id of ["journal", "guild_badge", "rift_horn", "wild_heart", "altar", "soul_orb", "bond_flute", "grave_bell", "storm_pearl", "stag_charm", "wyvern_whistle", "rift_key", "runeguard_helmet", "runeguard_chestplate", "runeguard_leggings", "runeguard_boots", ...Object.keys(WEAPONS), ...[...REALMS, "star"].flatMap((r) => ["essence_" + r, "sigil_" + r]), ...REALMS.map((r) => "heart_" + r)]) { try { new ItemStack("rw:" + id, 1); } catch (e) { bad.push(id + " " + e); } }
    const has = Array.from({ length: c.size }, (_, i) => c.getItem(i)?.typeId); if (!has.includes("rw:journal")) bad.push("no starter gifts " + has.filter(Boolean));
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
  /** by day most newcomers are let go and a crowd thins out; the night, guards, called ones, fighters and named ones are left alone */
  async day(p, dim) {
    const base = { ...p.location }, bad = [], out = []; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    const make = (dx, dz, id = "mossback") => { const e = dim.spawnEntity("rw:" + id, V.add(base, { x: dx, y: 0.2, z: dz })), m = adopt(e); e.addEffect("slowness", 2000, { amplifier: 9, showParticles: false }); return m; }, wild = (m) => { m.e.triggerEvent("rw:born"); return m; };
    const clear = () => { for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); quiet(e); } }, calm = (l) => { for (const m of l) if (ok(m.e)) { m.tgt = undefined; m.act = ""; } };
    const tide = async (n) => { let left = 0; for (let i = 0; i < n; i++) { const m = wild(make(30, (i % 9) - 4)); await wait(2); for (const f of hooks.born) f(m); if (ok(m.e)) { left++; clear(); } } clear(); return left; };
    p.setGameMode("Creative"); world.setTimeOfDay(18000); const n = await tide(30); world.setTimeOfDay(1000); const d = await tide(60); out.push(`stay by night ${n} of 30, by day ${d} of 60`); if (n !== 30) bad.push("the night changed"); if (d < 5 || d > 27) bad.push("the day did not");
    world.setTimeOfDay(18000); const all = []; for (let i = 0; i < 6; i++) all.push(wild(make(15 + i * 2, 6))); const guard1 = make(16, -8), called = make(20, -8), named = wild(make(24, -8)), fights = wild(make(18, 14)); guard1.e.triggerEvent("rw:stay"); named.e.nameTag = "Moss"; fights.killer = p; /* all within 32 blocks: further off the game itself takes creatures away */ const kept = [guard1, called, named, fights];
    for (let i = 0; i < 16; i++) { await wait(20); calm(all); } const night = all.filter((m) => ok(m.e)).length; world.setTimeOfDay(1000); for (let i = 0; i < 40; i++) { await wait(20); calm(all); calm([named]); } const day = all.filter((m) => ok(m.e)).length;
    out.push(`a crowd of 6: ${night} after a night, ${day} by day`); if (night !== 6) bad.push("thinned by night"); if (day > 2) bad.push("the crowd stays by day"); if (kept.some((m) => !ok(m.e))) bad.push("took one it must leave: " + kept.map((m) => ok(m.e)).join(" ")); clear(); p.setGameMode("Survival");
    say(!bad.length, "day", out.join(", ") + " " + bad.join(", "));
  },
  /** counts what turns up on its own on real land: a night, the morning after it, and noon from nothing. arg: the biomes to stand in */
  async census(p, dim, only) {
    const want = only.split(","), out = [], spots = [], own = new Map(), land = {}, best = {}; let log = [], other = 0, nights = 0; const odd = new Set(), bad = [];
    const sub = world.afterEvents.entitySpawn.subscribe((ev) => { const e = ev.entity; if (!ok(e) || ev.cause !== "Spawned") return; if (e.typeId.startsWith("minecraft:") && e.matches({ families: ["monster"] })) other++; if ( !e.typeId.startsWith("rw:") || !DATA[e.typeId.slice(3)] || V.dist(e.location, p.location) < 14) return; const a = e.location; let g = 0; try { g = surface(dim, Math.floor(a.x), Math.floor(a.z)).location.y; } catch { return; } const top = a.y > g - 6; own.set(e.id, top); log.push(top); if (e.getProperty("rw:born") !== true) odd.add(e.typeId); });
    p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const w of want) { const m = /^(.+)@(-?\d+)_(\d+)_(-?\d+)$/.exec(w); if (m) spots.push({ w, id: m[1], c: 0, x: +m[2] + 0.5, y: +m[3], z: +m[4] + 0.5 }); }
    for (let i = 0; i < 100 && spots.length < want.length; i++) {
      const X = 600 + (i % 10) * 300, Z = 600 + Math.floor(i / 10) * 300, n = {}, pts = []; let ready = false; dim.runCommand(`tickingarea add circle ${X} 64 ${Z} 4 cs${i}`);
      for (let k = 0; k < 40 && !ready; k++) { await wait(5); ready = [[44, 44], [-44, -44], [44, -44], [-44, 44], [0, 0]].every(([a, b]) => { return quiet2(() => { const t = dim.getTopmostBlock({ x: X + a, z: Z + b }); return t?.typeId && t.location.y < 310; }); }); }
      for (let a = -40; a <= 40; a += 10) for (let b = -40; b <= 40; b += 10) quiet2(() => { const t = dim.getTopmostBlock({ x: X + a, z: Z + b }), id = t.isLiquid ? "wet" : dim.getBiome(t.location).id.replace(/^\w+:/, ""); n[id] = (n[id] ?? 0) + 1; pts.push([X + a, Z + b, id]); });
      for (const k in n) land[k] = (land[k] ?? 0) + n[k]; for (const w of want) { const c = w.split("|").reduce((a, k) => a + (n[k] ?? 0), 0); if (c < 12 || c <= (best[w]?.c ?? 0) || best[w]?.c > 48) continue; const mine = pts.filter((t) => w.split("|").includes(t[2])), f = ([a, b]) => mine.filter((t) => Math.hypot(t[0] - a, t[1] - b) < 42).length, [qx, qz] = mine.sort((a, b) => f(b) - f(a))[0], g = quiet2(() => surface(dim, qx, qz)); if (!g) continue; best[w] = { w, id: w.split("|").sort((a, b) => (n[b] ?? 0) - (n[a] ?? 0))[0], c, x: qx + 0.5, y: g.location.y + 1, z: qz + 0.5 }; if (c > 48) spots.push(best[w]); } dim.runCommand(`tickingarea remove cs${i}`);
    }
    for (const w of want) if (best[w] && !spots.includes(best[w])) spots.push(best[w]);
    const clear = () => { for (const e of dim.getEntities({ families: ["monster"] })) { mobs.delete(e.id); quiet(e); } own.clear(); };
    const alive = () => { let a = 0, b = 0; for (const e of dim.getEntities({ families: ["rw"], location: p.location, maxDistance: 60 })) { const t = own.get(e.id); if (t === true) a++; else if (t === false) b++; } return `${a}/${b}`; };
    const stay = async (q, secs) => { log = []; other = 0; for (let i = 0; i < secs; i++) { if (i % 4 === 0) quiet2(() => p.teleport(q)); await wait(20); } if (secs > 60 && world.getTimeOfDay() > 13000) nights += log.length; else if (secs > 60 && +alive().split("/")[0] > 4) bad.push(`${alive()} stand there at noon`); return `${log.filter((x) => x).length}/${log.filter((x) => !x).length} came, ${alive()} there, ${other} of the game's own`; };
    for (const q of spots) {
      dim.runCommand(`tickingarea add circle ${Math.floor(q.x)} 64 ${Math.floor(q.z)} 4 ${q.id}`); p.teleport(q); world.setTimeOfDay(18000); await wait(140); clear(); const r = [];
      r.push("night " + await stay(q, 100)); world.setTimeOfDay(1000); r.push("morning after " + await stay(q, 50)); clear(); world.setTimeOfDay(6000); r.push("noon " + await stay(q, 100)); clear();
      console.warn(`[test] INFO census ${q.id} ${q.c}/81 at ${q.x} ${q.y} ${q.z}: ${r.join(" | ")} (surface/below)`); out.push(q.id); dim.runCommand(`tickingarea remove ${q.id}`);
    }
    world.afterEvents.entitySpawn.unsubscribe(sub); if (nights < 2) bad.push("the nights are empty"); if (odd.size) bad.push("not marked as born: " + [...odd].join(" ")); say(out.length === want.length && !bad.length, "census", out.join(", ") + ` nights ${nights} ` + bad.join(", ") + (out.length < want.length ? " seen: " + JSON.stringify(land) : ""));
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
      dim.runCommand(`tickingarea add circle ${s.x} 64 ${s.z} 4 tt${n}`); for (let k = 0; k < 60; k++) { await wait(5); try { if (dim.getTopmostBlock({ x: s.x + 54, z: s.z + 42 }) && dim.getTopmostBlock({ x: s.x - 46, z: s.z - 54 }) && dim.getTopmostBlock({ x: s.x - 46, z: s.z + 42 }) && dim.getTopmostBlock({ x: s.x + 50, z: s.z - 54 })) break; } catch { /* loading */ } }
      const t0 = Date.now(); let slow = 0, on = true, last = Date.now(); const id = system.runInterval(() => { const d = Date.now() - last; last = Date.now(); if (on) slow = Math.max(slow, d); }, 1);
      let got; for (let k = 0; k < 40 && !got; k++) { got = await new Promise((done) => { const a = build(dim, s, done); if (!a) done(a); }); if (!got) { if (world.getDynamicProperty(s.key)) break; await wait(10); } } on = false; await wait(4); system.clearRun(id);
      if (got) { good++; const al = dim.getBlock({ x: got.x, y: got.y + 3, z: got.z })?.typeId; if (al !== "rw:altar") bad.push("no altar"); let air = 0; for (let a = 0; a < 8; a++) { const b = dim.getBlock({ x: got.x + Math.round(Math.cos(a) * 9), y: got.y - 1, z: got.z + Math.round(Math.sin(a) * 9) }); if (b?.isAir || b?.isLiquid) air++; } out.push(`${s.realm} y${got.y} ${dim.getBlock({ x: got.x, y: got.y + 1, z: got.z + 14 })?.typeId.slice(10)} moved ${Math.round(Math.hypot(got.x - s.x, got.z - s.z))} hollow ${air}/8 guards ${dim.getEntities({ location: got, maxDistance: 24, families: ["rw"] }).length} ${Date.now() - t0}ms worst tick ${slow}ms`); } else out.push(`${s.realm} none ${world.getDynamicProperty(s.key)}`);
      for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); }
      dim.runCommand(`tickingarea remove tt${n}`);
    }
    say(!bad.length && good >= n * 0.6, "terrain", `${good} of ${n} | ` + out.join(" | ") + " " + bad.join(", "));
  },
  /** every place can be built, with no block name the game does not know */
  async sites(p, dim) {
    const out = [], bad = []; globalThis.RW_BAD = new Set(); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    wipe(dim, { x: -40, y: Math.floor(p.location.y) - 1, z: -40 }, 60); for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } await wait(5);
    for (let y = -60; y < -45; y += 5) for (const [a, b] of [[-79, -42], [-41, -4]]) for (const [f, g] of [[-79, -42], [-41, -4]]) dim.runCommand(`fill ${a} ${y} ${f} ${b} ${y + 4} ${g} dirt`); // room for the crypt
    for (const kind of Object.keys(KINDS)) {
      const s = { key: "rw:t" + kind, kind, r: KINDS[kind].r, realm: KINDS[kind].realm, x: -40, z: -40, cx: 0, cz: 0 }, got = await new Promise((done) => { const a = build(dim, s, done); if (!a) done(a); });
      if (!got) { bad.push(kind + " not built"); continue; } await wait(4);
      let blocks = 0, chests = 0; const up = KINDS[kind].floats ? 26 : 0; for (let x = -28; x <= 28; x += 1) for (let z = -28; z <= 28; z += 1) for (let y = kind === "graveyard" ? -8 : 1 + up; y < 32 + up * 1.7; y += 1) { const b = dim.getBlock({ x: got.x + x, y: got.y + y, z: got.z + z }); if (b && !b.isAir) { blocks++; if (b.typeId === "minecraft:chest") chests++; } }
      const who = dim.getEntities({ families: ["rw"] }).length; out.push(`${kind} ${blocks} blocks ${chests} chests ${who} creatures`); if (blocks < 500 || !chests || (who < 3 && kind !== "roost")) bad.push(kind);
      for (const e of [...dim.getEntities({ families: ["rw"] }), ...dim.getEntities({ type: "minecraft:item" })]) { mobs.delete(e.id); e.remove(); } forget(s);
      wipe(dim, got, 100); await wait(4);
    }
    if (globalThis.RW_BAD.size) bad.push("blocks: " + [...globalThis.RW_BAD].join("; ")); say(!bad.length, "sites", out.join(" | ") + " " + bad.join(", "));
  },
  /** a gate, the tower behind it, every floor and its lord, and home again */
  async spire(p, dim, only) {
    const bad = [], out = [], base = { ...p.location }; globalThis.RW_BAD = new Set(); globalThis.RW_ONEBAR = true; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); const [realm, rank] = (only || "deep,3").split(",");
    const g = openGate(dim, V.add(base, { x: 8, y: 0, z: 0 }), realm); if (!ok(g)) bad.push("no gate"); await wait(40); let run = raiseTower(realm, Number(rank), () => {}); for (let i = 0; i < 20 && !run; i++) { await wait(20); run = raiseTower(realm, Number(rank), () => {}); }
    if (!run) return say(false, "spire", "no tower"); let n = 0; for (; n < 200 && run.ready < run.floors.length - 1; n++) await wait(5); out.push(`${run.floors.map((f) => f.t)} ready after ${n * 5} ticks`); if (run.ready < run.floors.length - 1) bad.push("only " + run.ready + " floors " + run.state);
    enter(p, run); await wait(30); if (p.dimension.id !== SPIRE) return say(false, "spire", "not inside " + out); if (!world.gameRules.keepInventory) bad.push("things not kept");
    for (const f of run.floors) {
      if (f.k) { p.teleport({ x: run.x + 12 * f.a + 0.5, y: f.y - 2.9, z: 6.5 }, { dimension: run.dim }); await wait(6); const y0 = p.location.y; if (y0 < f.y - 7) bad.push(`floor ${f.k}: no stairs (${(y0 - f.y).toFixed(1)})`); } // on the stairs below it
      p.teleport(tower.spot(run, f), { dimension: run.dim }); await wait(14); if (!p.isOnGround || Math.abs(p.location.y - f.y - 1) > 0.6) bad.push(`floor ${f.k} ${f.t}: stands at ${(p.location.y - f.y).toFixed(1)}`); if (f.s === "new") bad.push(`floor ${f.k} ${f.t} asleep`);
      if (f.t === "crown") break; let t = 0; const was = f.mobs.length;
      for (; t < 90 && f.s !== "open"; t++) {
        if (f.t === "maze") p.teleport({ x: run.x + f.key.x + 1.5, y: f.y + 1, z: f.key.z + 0.5 }); if (f.t === "leap") p.teleport({ x: run.x - 7 * f.a + 0.5, y: f.y + 1, z: 11.5 }); if (f.t === "runes" && f.show === undefined) { const [u, z] = tower.PADS[f.say[f.at]]; p.teleport({ x: run.x + 0.5, y: f.y + 1, z: 4.5 }); await wait(6); p.teleport({ x: run.x + u * f.a + 0.5, y: f.y + 1, z: z + 0.5 }); await wait(6); }
        if (f.t === "hall" || f.t === "elite") for (const e of f.mobs) if (ok(e)) quiet2(() => e.applyDamage(9999)); await wait(10);
      }
      out.push(`${f.t} ${f.s} after ${t * 10}, ${f.mobs.length} monsters`); if (f.s !== "open") bad.push(`floor ${f.k} ${f.t} never opened`); await wait(40); if (quiet2(() => run.dim.getBlock({ x: run.x - 10 * f.a, y: f.y + 1, z: 11 }).typeId) !== "minecraft:air") bad.push(`floor ${f.k} bars stay`);
      for (const e of f.mobs) if (ok(e)) quiet2(() => e.remove());
    }
    const top = run.floors[run.floors.length - 1]; await wait(140); const b = [...mobs.values()].find((m) => m.id === run.boss && m.dim.id === SPIRE); if (!b) bad.push("no lord " + run.boss); else { b.e.applyDamage(99999, { cause: "entityAttack", damagingEntity: p }); await wait(200); if (!run.won) bad.push("not won"); const c = quiet2(() => run.dim.getBlock({ x: run.x, y: top.y + 1, z: 9 }).typeId); if (c !== "minecraft:chest") bad.push("no reward " + c); }
    p.teleport({ x: run.x + 0.5, y: top.y + 1, z: 14.5 }); await wait(90); if (p.dimension.id !== dim.id) bad.push("did not leave"); await wait(30); if (world.gameRules.keepInventory && world.getDynamicProperty("rw:rule") !== undefined) bad.push("rule not put back"); tower.close(run); await wait(80); globalThis.RW_ONEBAR = false; p.teleport(base);
    if (globalThis.RW_BAD.size) bad.push("blocks: " + [...globalThis.RW_BAD].join("; ")); say(!bad.length, "spire", out.join(" | ") + " " + bad.join(", "));
  },
  async sky(p, dim) {
    const bad = [], out = [], base = { ...p.location }; globalThis.RW_BAD = new Set(); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    await travel(p); await wait(60); if (p.dimension.id !== SKY) bad.push("not there"); const d = world.getDimension(SKY);
    out.push("arrived " + JSON.stringify(p.location) + " ground " + p.isOnGround + " biome " + (d.getBiome ? ((b) => b?.id ?? typeof b + JSON.stringify(b) + Object.keys(Object.getPrototypeOf(b ?? {})))(quiet2(() => d.getBiome(p.location))) : "?")); if (!p.isOnGround) bad.push("nothing underfoot");
    for (let i = 0; i < 90; i++) { await wait(10); if ([[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => world.getDynamicProperty(`rw:k${a},${b}`))) break; }
    const n = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (world.getDynamicProperty(`rw:k${i},${j}`)) n.push(`${i},${j}:${island(i, j).kind ?? island(i, j).realm}`); out.push(n.length + " islands " + n.join(" ")); if (n.length < 5) bad.push("few islands");
    const mid = island(0, 1); let bridge = 0; for (let t = 34; t < Math.hypot(mid.x, mid.z) - mid.r; t += 2) { const x = Math.round(mid.x * t / Math.hypot(mid.x, mid.z)), z = Math.round(mid.z * t / Math.hypot(mid.x, mid.z)); let b; try { b = d.getBlockBelow({ x, y: 125, z }, { maxDistance: 60 }) ?? d.getTopmostBlock({ x, z }); } catch (e) { bad.push(String(e).slice(0, 80)); } if (b) bridge++; else bad.push("gap at " + x + "," + z); } out.push("bridge " + bridge);
    p.teleport({ x: 45, y: 36, z: 45 }, { dimension: d }); await wait(30); out.push("after falling y " + p.location.y.toFixed(0)); if (p.location.y < 80) bad.push("not caught");
    await travel(p); await wait(10); if (p.dimension.id !== dim.id) bad.push("not home"); p.teleport(base); if (globalThis.RW_BAD.size) bad.push("blocks: " + [...globalThis.RW_BAD].join("; "));
    say(!bad.length, "sky", out.join(" | ") + " " + bad.join(", "));
  },
  /** walking up to places nobody loaded beforehand: they must be there by the time the player is */
  async roam(p, dim, only) {
    const out = [], bad = []; let good = 0, n = 0; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); p.addEffect("slow_falling", 99999, { showParticles: false });
    const list = []; if (only) { for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) { const s = site(i, j); if (s && !s.done && s.kind === only && Math.hypot(s.x, s.z) > 100 && nearest(s).dist > s.r + 24) list.push([i, j, Math.hypot(s.x, s.z)]); } list.sort((a, b) => a[2] - b[2]); out.push(list.length + " cells, nearest " + Math.round(list[0][2])); list.length = Math.min(20, list.length); } /* where they stand differs from world to world, and wet or steep land is refused: on to the next until three have risen */ else for (let i = -4; i <= 4; i++) for (let j = 3; j <= 5; j++) list.push([i, j]);
    for (const [i, j] of list) { if (only ? good >= 3 && n >= 8 : n >= 9) break;
      const s = site(i, j); if (!s || s.done) continue; n++;
      p.teleport({ x: s.x - 90, y: 150, z: s.z }); let slow = 0, last = Date.now(); const id = system.runInterval(() => { slow = Math.max(slow, Date.now() - last); last = Date.now(); }, 1);
      let k = 0; for (; k < 40 && !site(i, j).done; k++) await wait(10); await wait(60); system.clearRun(id);
      const q = site(i, j); if (!q.done) { out.push(`${s.kind} never`); bad.push(s.kind + " never rose"); continue; } if (q.y === -999) { out.push(`${s.kind} no room: ${globalThis.RW_WHY ?? "a sanctum is close"}`); globalThis.RW_WHY = undefined; continue; }
      p.teleport({ x: q.x, y: q.y + 40, z: q.z }); dim.runCommand(`tickingarea add circle ${q.x} 64 ${q.z} 3 ro${n}`); for (let w = 0; w < 30; w++) { await wait(5); if (quiet2(() => dim.getBlock({ x: q.x + 20, y: q.y, z: q.z + 20 })?.typeId && dim.getBlock({ x: q.x - 20, y: q.y, z: q.z - 20 })?.typeId)) break; } await wait(20); let c = 0; for (let y = 1; y < 22; y++) for (let a = -20; a <= 20; a += 4) for (let b = -20; b <= 20; b += 4) { const t = quiet2(() => dim.getBlock({ x: q.x + a, y: q.y + y, z: q.z + b })); if (t && !t.isAir) c++; }
      const who = dim.getEntities({ location: q, maxDistance: 50, families: ["rw"] }).length; if (who > 2) good++; out.push(`${q.kind} y${q.y} after ${k * 10} ticks, ${c} of 2541 filled, ${who} creatures, worst tick ${slow}ms, floor ${quiet2(() => dim.getBlock({ x: q.x + 9, y: q.y, z: q.z })?.typeId)}`);
      for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } dim.runCommand(`tickingarea remove ro${n}`);
    }
    say(!bad.length && good >= 3, "roam", `${good} of ${n} | ` + out.join(" | ") + " " + bad.join(", "));
  },
  castles: (p, dim) => T.roam(p, dim, "castle"),
  /** beaten, bound, called: nobody gets one for free, and it never turns on its owner */
  async catch(p, dim) {
    const base = { ...p.location }, bad = [], out = [], inv = p.getComponent("minecraft:inventory").container, orbs = () => dim.getEntities({ type: "minecraft:item" }).filter((x) => x.getComponent("minecraft:item").itemStack.typeId === "rw:soul_orb").length; p.addEffect("resistance", 99999, { amplifier: 3, showParticles: false });
    const aim = (e, up) => { const h = p.getHeadLocation(), d = V.sub(V.up(e.location, up), h); p.teleport(p.location, { rotation: { x: -Math.atan2(d.y, Math.hypot(d.x, d.z)) * 57.3, y: V.toYaw(d) } }); };
    for (const id of ["eldroot", "astraeon"]) {
      const e = dim.spawnEntity("rw:" + id, V.add(base, { x: 0, y: 0.2 + (DATA[id].hover ?? 0), z: 9 })), m = adopt(e); m.gcd = 9999; e.addEffect("slowness", 200, { amplifier: 9 }); await wait(4);
      const n0 = orbs(); p.teleport(base); aim(e, 1.5); await wait(3); throwOrb(p); await wait(40); if (roster(p).ids[id] !== undefined) bad.push(id + " caught alive"); if (orbs() <= n0) bad.push(id + " orb not returned"); m.gcd = 9999;
      e.applyDamage(9999, { cause: "entityAttack", damagingEntity: p }); await wait(DATA[id].clips.death[1] + 40); if (!m.fallen) bad.push(id + " not lying");
      if (!book(p)[id]) bad.push(id + " no journal"); const loot = dim.getEntities({ type: "minecraft:item" }).length; if (loot < 5) bad.push(id + " no loot " + loot);
      const w = m.who; m.who = new Set(["x"]); if (bind(p, m, e.location)) bad.push(id + " bound by a stranger"); m.who = w; p.teleport(V.add(e.location, { x: 0, y: -(DATA[id].lie ?? 0), z: -5 })); await wait(3); aim(e, 0.2 - (DATA[id].lie ?? 0)); await wait(3); throwOrb(p); await wait(100);
      if (roster(p).ids[id] === undefined) bad.push(id + " not caught"); if (ok(e)) bad.push(id + " body stays after binding"); if (!Array.from({ length: inv.size }, (_, i) => inv.getItem(i)?.typeId).includes("rw:bond_flute")) bad.push("no flute");
      for (const x of dim.getEntities({ type: "minecraft:item" })) x.remove(); p.teleport(base);
    }
    say(!bad.length, "catch", bad.join(", "));
  },
  /** every dragon leaves an egg that cannot be lost, and what hatches from it grows up */
  async eggs(p, dim, only) {
    const base = { ...p.location }, bad = [], out = [], inv = p.getComponent("minecraft:inventory").container, has = (id) => Array.from({ length: inv.size }, (_, i) => inv.getItem(i)?.typeId).filter((t) => t === id).length, free = () => dim.getEntities({ families: ["rw_egg"] });
    p.setDynamicProperty("rw:pets", undefined); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); for (let i = 0; i < inv.size; i++) inv.setItem(i, undefined);
    for (const id of Object.keys(DATA).filter((k) => DATA[k].egg && (!only || only.split(",").includes(k)))) {
      const at = V.add(base, { x: 0, y: 0, z: 14 }), e = dim.spawnEntity("rw:" + id, V.up(at, 0.2 + DATA[id].hover)), m = adopt(e); m.gcd = 9999; await wait(4); p.teleport(V.add(e.location, { x: 0, y: -DATA[id].hover, z: -8 }), { facingLocation: V.up(e.location, 1) }); await wait(2); const o0 = dim.getEntities({ type: "rw:bolt_orb" }).length; throwOrb(p); await wait(30); if (roster(p).ids[id] !== undefined) bad.push(id + " caught by an orb");
      if (id === "ignarok") for (let x = -6; x <= 6; x++) for (let z = -6; z <= 6; z++) dim.setBlockType({ x: Math.floor(e.location.x) + x, y: Math.floor(base.y) - 1, z: Math.floor(e.location.z) + z }, "minecraft:lava"); // it dies over lava
      m.gcd = 9999; e.applyDamage(9999, { cause: "entityAttack", damagingEntity: p }); await wait(DATA[id].clips.death[1] + 60); if (ok(e)) bad.push(id + " body stays"); if (!book(p)[id]) bad.push(id + " no journal"); const loot = dim.getEntities({ type: "minecraft:item" }); if (loot.length < 5 && id !== "ignarok") bad.push(id + " no loot " + loot.length); if (loot.some((x) => x.getComponent("minecraft:item").itemStack.typeId === "rw:soul_orb") && id === "vythra" && 0) bad.push("orb");
      let g = free(); const mineYet = has("rw:dragon_egg_" + id); if (g.length + mineYet !== 1) { bad.push(`${id} eggs ${g.length} ${mineYet}`); continue; }
      if (g[0]) { const eg = g[0]; eg.applyDamage(500); eg.setOnFire(5); await wait(40); if (ok(eg) && /lava/.test(dim.getBlock(eg.location)?.typeId)) bad.push(id + " egg stays in lava"); if (!ok(eg)) { if (has("rw:dragon_egg_" + id) !== 1) bad.push(id + " egg broke"); } /* out of the lava, to the feet of whoever is near, and into the bag */ else { p.teleport(eg.location); await wait(60); } }
      if (has("rw:dragon_egg_" + id) !== 1) { bad.push(id + " egg not picked up " + free().length); continue; } if (free().length) bad.push(id + " egg twice"); for (const x of dim.getEntities({ type: "minecraft:item" })) x.remove();
      if (id === "ignarok") dim.runCommand(`fill ${Math.floor(at.x) - 8} ${Math.floor(base.y) - 1} ${Math.floor(at.z) - 8} ${Math.floor(at.x) + 8} ${Math.floor(base.y) - 1} ${Math.floor(at.z) + 8} grass_block`);
      p.teleport(base); await wait(3); let slot = 0; for (let i = 0; i < inv.size; i++) if (inv.getItem(i)?.typeId === "rw:dragon_egg_" + id) slot = i; if (slot > 8) { inv.swapItems(slot, 0, inv); slot = 0; } p.selectedSlotIndex = slot; await wait(2);
      if (id === "vythra") { dim.runCommand("scriptevent hhtest:use Steve " + slot); await wait(6); if (free().length !== 1 || has("rw:dragon_egg_" + id)) bad.push(`using it: ${free().length} on the ground, ${has("rw:dragon_egg_" + id)} in the bag`); } else { if (!layEgg(p, id)) bad.push(id + " not laid"); inv.setItem(slot, undefined); }
      if (layEgg(p, id)) bad.push(id + " laid twice"); if (id !== "vythra") for (const k of NESTS.values()) k.left = 540; await wait(300); const w1 = quiet2(() => free()[0].getProperty("rw:warm")); let t = 300; for (; t < 1400 && !mine(p); t += 10) await wait(10); const pet = mine(p); if (!pet) { bad.push(id + " never hatched"); continue; } if (free().length) bad.push(id + " shell stays"); if (!has("rw:bond_flute")) bad.push("no flute");
      const g0 = pet.e.getProperty("rw:grow"), n = 4 * 20; const z = dim.spawnEntity("minecraft:husk", V.add(base, { x: 3, y: 0, z: 5 })); z.addEffect("resistance", 999, { amplifier: 1 }); await wait(60); if (pet.act && pet.act !== "roar") bad.push(id + " fights as a baby"); if (ok(z)) z.remove(); pet.e.applyDamage(999); await wait(2); if (!ok(pet.e) || !mine(p)) bad.push(id + " baby can be hurt");
      if (id === "vythra") { // fed by hand, the way a player does it
        inv.setItem(1, new ItemStack("minecraft:beef", 5)); p.selectedSlotIndex = 1; pet.e.teleport(V.add(p.location, { x: 0, y: 0, z: 1.6 })); await wait(3); const b0 = pet.grown; dim.runCommand("scriptevent hhtest:touch Steve rw:pet_" + id); await wait(8); if (pet.grown < b0 + 40 || inv.getItem(1)?.amount !== 4) bad.push(`feeding by touch: ${b0} to ${pet.grown}, ${inv.getItem(1)?.amount} left`);
        const a0 = Math.floor(pet.grown); home(p); await wait(4); if (!(Math.abs((roster(p).age[id] ?? -1) - a0) < 5)) bad.push("age lost " + roster(p).age[id]); callPet(p, id); await wait(10); }
      const q = mine(p); let k = 0; for (; k < 12 && q.young; k++) { await wait(9); feed(q); } await wait(6); if (q.young || q.e.getProperty("rw:grow") !== 10 || roster(p).age[id] !== undefined) bad.push(`${id} did not grow up`);
      const hs = [0, 1, 2].map((i) => { const h = dim.spawnEntity("minecraft:husk", V.add(base, { x: i * 1.6 - 2, y: 0, z: 6 })); h.addEffect("resistance", 400, { amplifier: 1 }); return h; }); await wait(200); const left = hs.filter(ok).reduce((a, h) => a + h.getComponent("minecraft:health").currentValue, 0); if (left > 48) bad.push(`${id} grown but idle ${left}`); for (const h of hs) if (ok(h)) h.remove();
      out.push(`${id}: warm ${w1}, hatched after ${t}, stage ${g0}, grown after ${k} meals, husks ${Math.round(left)} of 60`); home(p); await wait(3); if (layEgg(p, id)) bad.push(id + " a second one");
    }
    say(!bad.length, "eggs", out.join(" | ") + " " + bad.join(", "));
  },
  /** every grown dragon carries its owner: up, there, down, off, home. A young one does not, nor does it carry anyone else */
  async ride(p, dim, which = "egg") {
    const base = { ...p.location }, bad = [], out = [], h = p.getComponent("minecraft:health"), seat = (m) => quiet2(() => m.e.getComponent("minecraft:rideable")), on = (m) => ridden(p)?.id === m.e.id; const other = world.getAllPlayers().find((u) => u.id !== p.id), hurts = [], ear = world.afterEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.id === p.id) hurts.push(`${ev.damageSource.cause} ${quiet2(() => ev.damageSource.damagingEntity?.typeId) ?? ""} ${ev.damage.toFixed(1)} at ${(p.location.y - base.y).toFixed(1)} slow ${quiet2(() => p.getEffect("slow_falling")?.duration)}`); });
    let f = { x: 0, y: 0, z: 1 }; const look = (pitch, yaw) => { const c = Math.cos(pitch / 57.2958), w = V.yaw(yaw); f = { x: w.x * c, y: -Math.sin(pitch / 57.2958), z: w.z * c }; globalThis.RW_STEER = { x: 0, y: 0, f }; }, go = async (x, y, climb, n) => { globalThis.RW_STEER = { x, y, climb, f }; await wait(n); globalThis.RW_STEER = { x: 0, y: 0, f }; };
    for (const id of Object.keys(DATA).filter((k) => DATA[k].ride === "fly" && !!DATA[k].egg === (which === "egg"))) {
      const no = (t) => bad.push(id + " " + t); p.teleport(base); look(0, 0); alone(dim); hurts.length = 0;
      let m; if (DATA[id].egg) { p.setDynamicProperty("rw:pets", JSON.stringify({ ids: { [id]: 0 }, out: null, age: { [id]: 100 } })); m = callPet(p, id); await wait(12); if (seat(m) || ride(p)) no("carries someone as a baby"); home(p); await wait(4); }
      p.setDynamicProperty("rw:pets", JSON.stringify({ ids: { [id]: 0 }, out: null })); m = callPet(p, id); await wait(30); if (!seat(m)) { no("has no seat"); continue; } // one raised before this version
      if (id === "vythra" || id === "tempesta" || id === "khepra") { p.getComponent("minecraft:inventory").container.setItem(0, undefined); p.selectedSlotIndex = 0; m.e.teleport(V.add(p.location, { x: 0, y: 0, z: 2 })); await wait(2); dim.runCommand("scriptevent hhtest:touch Steve rw:pet_" + id); await wait(8); if (!on(m)) { no("touch does not mount"); ride(p); } } else if (!ride(p)) no("menu does not mount");
      await wait(20); if (!on(m) || !m.rider) { no("not riding"); continue; } const sit = p.location.y - m.e.location.y;
      look(0, 0); await go(0, 0, true, 30); const y1 = m.e.location.y - base.y; if (y1 < 6) no("does not climb " + y1.toFixed(1)); const a = { ...m.e.location }; await go(0, 1, false, 40); const far = V.flat(a, m.e.location), dz = m.e.location.z - a.z; if (far < 15 || dz < far * 0.8) no(`does not fly ${far.toFixed(1)}, ahead ${dz.toFixed(1)}`);
      const y2 = m.e.location.y; await wait(40); if (Math.abs(m.e.location.y - y2) > 2) no("does not hover " + (m.e.location.y - y2).toFixed(1)); if (!on(m)) no("fell off");
      look(0, 180); await go(0, 1, false, 40); if (Math.abs(((m.e.getRotation().y - 180 + 540) % 360) - 180) > 25) no("does not turn " + m.e.getRotation().y.toFixed(0));
      const z = dim.spawnEntity("minecraft:husk", { x: p.location.x, y: base.y, z: p.location.z - 12 }); z.addEffect("slowness", 400, { amplifier: 9 }); await wait(8); const d = V.sub(V.up(z.location, 1), p.getHeadLocation()); look(-Math.atan2(d.y, Math.hypot(d.x, d.z)) * 57.3, V.toYaw(d)); await wait(2); if (!breath(m)) no("no breath"); if (breath(m)) no("breath has no pause"); await wait(75); const hz = ok(z) ? z.getComponent("minecraft:health").currentValue : 0; if (hz >= 20) no("breath misses"); if (ok(z)) z.remove(); if (m.e.getProperty("rw:act")) no("breath never ends");
      look(60, 0); await go(0, 1, false, 60); const low = m.e.location.y - base.y; if (low > 1.5) no(`does not land ${low.toFixed(1)}, ${V.flat(m.e.location, base).toFixed(0)} from the start`); if (!on(m)) no("thrown off by the ground");
      look(0, 0); await go(0, 0, true, 40); const high = m.e.location.y - base.y; p.removeEffect("resistance"); h.setCurrentValue(h.effectiveMax); const h0 = h.currentValue; seat(m).ejectRider(p); await wait(2); if (m.rider && ridden(p)) no("still up"); let t = 0; for (; t < 300 && !p.isOnGround; t++) await wait(1); await wait(5); if (h.currentValue < h0 - 0.5) no(`hurt by the fall from ${high.toFixed(0)}: ${h0} to ${h.currentValue}, ${hurts.join("; ")}`); if (!p.isOnGround) no("never came down");
      p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); await wait(60); if (!ok(m.e) || m.rider || V.dist(m.e.location, p.location) > 24) no("lost after the ride"); if (DATA[id].hover === 0 && m.e.location.y - base.y > 1.5) no("walker stays in the air");
      const hs = [0, 1, 2].map((i) => { const e = dim.spawnEntity("minecraft:husk", V.add(p.location, { x: i * 1.6 - 2, y: 0, z: 6 })); e.addEffect("resistance", 400, { amplifier: 1 }); return e; }); await wait(200); const left = hs.filter(ok).reduce((n, e) => n + e.getComponent("minecraft:health").currentValue, 0); if (left > 58) no("no longer fights " + left); for (const e of hs) if (ok(e)) e.remove();
      if (other) { other.teleport(V.add(m.e.location, { x: 1, y: 0, z: 0 })); await wait(2); quiet2(() => seat(m).addRider(other)); await wait(12); if (ridden(other)) no("carries a stranger"); other.teleport(V.add(p.location, { x: 6, y: 0, z: 0 })); dim.runCommand("scriptevent hhtest:touch Bob rw:pet_" + id); await wait(8); if (ridden(p) || ridden(other)) no("a stranger's touch works"); other.teleport(V.add(base, { x: 20, y: 0, z: 20 })); }
      m.e.teleport(V.add(p.location, { x: 0, y: 0, z: 2 })); await wait(2); dim.runCommand("scriptevent hhtest:touch Steve rw:pet_" + id); await wait(8); if (!on(m)) { no("no second ride by touch"); ride(p); } await wait(10); await go(0, 0, true, 25); h.setCurrentValue(h.effectiveMax); home(p); await wait(3); if (ok(m.e) || mine(p)) no("does not go home"); p.removeEffect("resistance"); const h1 = h.currentValue; for (t = 0; t < 300 && !p.isOnGround; t++) await wait(1); await wait(5); if (h.currentValue < h1 - 0.5) no("hurt when it went home, " + hurts.join("; ")); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
      out.push(`${id}: seat ${sit.toFixed(2)}, climbed ${y1.toFixed(1)}, flew ${far.toFixed(0)} in 2 s, husk ${Math.round(hz)} of 20, landed at ${low.toFixed(1)}, got off at ${high.toFixed(0)}, husks after ${Math.round(left)} of 60`);
    }
    world.afterEvents.entityHurt.unsubscribe(ear); globalThis.RW_STEER = undefined; say(!bad.length, "ride", out.join(" | ") + " " + bad.join(", "));
  },
  /** the two giants: up, run, throw something, off; they fight again afterwards */
  async stride(p, dim) {
    const base = { ...p.location }, bad = [], out = []; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const id of ["eldroot", "skarn"]) {
      const no = (t) => bad.push(id + " " + t); alone(dim); p.teleport(base, { rotation: { x: 0, y: 0 } }); p.setDynamicProperty("rw:pets", JSON.stringify({ ids: { [id]: 0 }, out: null })); const m = callPet(p, id); await wait(30);
      if (!ride(p)) { no("does not carry"); continue; } await wait(20); if (ridden(p)?.id !== m.e.id || !m.rider) { no("not riding"); continue; } const sit = p.location.y - m.e.location.y, a = { ...m.e.location };
      dim.runCommand("scriptevent hhtest:walk Steve 0 1 1"); await wait(60); const far = V.flat(a, m.e.location), up = m.e.location.y - base.y; dim.runCommand("scriptevent hhtest:halt Steve"); await wait(10); if (ridden(p)?.id !== m.e.id) no("lost its rider"); if (far < 8) no("does not run " + far.toFixed(1)); if (up > 1.5) no("leaves the ground");
      const z = dim.spawnEntity("minecraft:husk", V.add(p.location, { x: 0, y: -sit, z: 9 })); z.addEffect("slowness", 400, { amplifier: 9 }); await wait(6); const d = V.norm(V.sub(V.up(z.location, 1), p.getHeadLocation())); globalThis.RW_STEER = { x: 0, y: 0, f: d }; if (!breath(m)) no("throws nothing"); await wait(80); const hz = ok(z) ? z.getComponent("minecraft:health").currentValue : 0; if (hz >= 20) no("misses"); if (ok(z)) z.remove(); globalThis.RW_STEER = undefined;
      m.e.getComponent("minecraft:rideable").ejectRider(p); await wait(30); if (m.rider || !ok(m.e)) no("still up"); const hs = [0, 1, 2].map((i) => dim.spawnEntity("minecraft:husk", V.add(p.location, { x: i * 1.6 - 2, y: 0, z: 6 }))); await wait(200); const left = hs.filter(ok).reduce((n, e) => n + e.getComponent("minecraft:health").currentValue, 0); if (left > 50) no("no longer fights " + left); for (const e of hs) if (ok(e)) e.remove(); home(p);
      out.push(`${id}: seat ${sit.toFixed(2)}, ran ${far.toFixed(1)} in 3 s, husk ${Math.round(hz)} of 20, husks after ${Math.round(left)}`);
    }
    say(!bad.length, "stride", out.join(" | ") + " " + bad.join(", "));
  },
  /** health bars: none can be skipped, each broken one brings its storm, hard blows stagger, running away does not help, and the last one is the last */
  async wrath(p, dim, which) {
    const base = { ...p.location }, bad = [], out = [], h = p.getComponent("minecraft:health"); p.addEffect("health_boost", 99999, { amplifier: 24, showParticles: false });
    for (const id of which.split(",")) {
      const no = (t) => bad.push(id + " " + t), d = DATA[id]; alone(dim); p.teleport(base); h.setCurrentValue(h.effectiveMax); const e = dim.spawnEntity("rw:" + id, V.add(base, { x: 6, y: 0.2 + (d.hover ?? 0), z: 0 })), m = adopt(e), eh = e.getComponent("minecraft:health"); m.tgt = p; await wait(20); const notes = [];
      if (m.bars !== d.bars) no("starts with " + m.bars); m.gcd = 9999; const blow = (n) => e.applyDamage(n, { cause: "entityAttack", damagingEntity: p });
      for (let i = 0; i < 12 && !m.reeling; i++) { blow(d.hp * 0.05); await wait(11); m.gcd = 9999; } if (!m.reeling) no("never staggers"); else { const a = eh.currentValue; await wait(11); blow(10); await wait(2); const lost = a - eh.currentValue; if (lost < 13) no("no opening " + lost.toFixed(1)); notes.push("staggered"); } for (let i = 0; i < 90 && m.reeling; i++) await wait(1); if (m.reeling || m.act === "stun") no("never gets up");
      for (let k = d.bars; k > 1; k--) {
        blow(99999); await wait(3); if (m.bars !== k - 1 || m.dead !== undefined) { no(`bar ${k} gives ${m.bars}`); break; } if (!m.channel) no("no storm"); if (eh.currentValue < d.hp - 1) no("bar not full " + eh.currentValue); const names = m.channel?.names.join("+"); blow(50); await wait(2); if (eh.currentValue < d.hp - 1) no("hurt in the storm"); const at = { ...e.location };
        hits = 0; globalThis.RW_LAND = []; let marks = 0, t = 0, most = 0; for (; t < 200 && m.channel; t++) { await wait(1); h.setCurrentValue(h.effectiveMax); const n = dim.getEntities({ families: ["rw_hazard"] }).length; most = Math.max(most, n); marks = Math.max(marks, n + bolts.size); } if (m.channel) no("storm never ends"); if (V.dist(at, e.location) > 3.5) no(`drifts ${V.dist(at, e.location).toFixed(1)} in the storm`); if (!hits && names !== "light" && names !== "cross") no(names + " cannot hurt " + globalThis.RW_LAND.slice(0, 5).join(" ; ")); notes.push(`${names} ${t} ticks, ${Math.round(hits)} damage, ${marks} marks`); p.teleport(base); await wait(8);
        const acts = new Set(); let n = 0, was = ""; hits = 0; for (let i = 0; i < 160; i++) { await wait(1); h.setCurrentValue(h.effectiveMax); if (m.act && m.act !== was) { n++; acts.add(m.act); } was = m.act; } notes.push(`then ${n} moves, ${Math.round(hits)} damage`); if (n < 2) no(`idle after the storm (gcd ${m.gcd} tgt ${ok(m.tgt)} act ${m.act} reel ${m.reeling} asleep ${m.asleep} far ${V.dist(p.location, e.location).toFixed(1)} dy ${(p.location.y - e.location.y).toFixed(1)} step ${m.age} leap ${!!m.leap} cd ${JSON.stringify(m.cd)} now ${system.currentTick})`); { let stuck = 0; for (let i = 0; i < 6; i++) { if (e.getProperty("rw:act") > 0 && !m.act) stuck++; await wait(1); } if (stuck > 5) no("stuck in a clip"); } // a property shows one tick late
      }
      for (let i = 0; i < 80 && m.act; i++) await wait(1); m.gcd = 9999; m.last = system.currentTick; p.teleport(V.add(base, { x: -34, y: 0, z: 0 })); let near1 = 99; for (let i = 0; i < 160; i++) { await wait(1); near1 = Math.min(near1, V.flat(p.location, e.location)); } if (near1 > 14) no("lets you run " + near1.toFixed(0)); p.teleport(base); await wait(5);
      blow(99999); await wait(3); if (m.dead === undefined) no("does not fall"); await wait(d.clips.death[1] + 30); if (d.egg ? ok(e) : !m.fallen) no("does not end"); out.push(`${id}: ${notes.join("; ")}; ran ${near1.toFixed(0)}`);
    }
    p.removeEffect("health_boost"); alone(dim); for (const x of [...dim.getEntities({ families: ["rw"] }), ...dim.getEntities({ type: "minecraft:item" })]) { mobs.delete(x.id); x.remove(); } say(!bad.length, "wrath", out.join(" | ") + " " + bad.join(", "));
  },
  /** off a dragon in mid-air and sent home from under its rider, again and again: never a scratch */
  async drops(p, dim, times = "8") {
    const base = { ...p.location }, bad = [], h = p.getComponent("minecraft:health"), ids = Object.keys(DATA).filter((k) => DATA[k].egg); let n = 0, tr = []; const ear = world.afterEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.id === p.id) bad.push(`${n} ${ev.damageSource.cause} ${quiet2(() => ev.damageSource.damagingEntity?.typeId) ?? ""} ${ev.damage.toFixed(2)} [${tr.slice(-14).join(" ")}]`); });
    for (; n < +times; n++) {
      const id = ids[n % ids.length]; alone(dim); p.teleport(base); p.setDynamicProperty("rw:pets", JSON.stringify({ ids: { [id]: 0 }, out: null })); const m = callPet(p, id); await wait(12 + (n % 7)); globalThis.RW_STEER = { x: 0, y: 0, climb: true, f: { x: 0, y: 0, z: 1 } }; if (!ride(p)) { bad.push(id + " no ride"); continue; } await wait(22 + (n % 9) * 2);
      h.setCurrentValue(h.effectiveMax); tr = []; if (n % 2) home(p); else m.e.getComponent("minecraft:rideable").ejectRider(p); let still = 0; for (let t = 0; t < 400 && still < 6; t++) { await wait(1); const y = p.location.y - base.y; if (t % 4 === 0) tr.push(`${y.toFixed(1)}${p.isOnGround ? "g" : ""}${p.getEffect("slow_falling")?.duration ?? "-"}`); still = y < 0.6 && p.isOnGround ? still + 1 : 0; } await wait(6); home(p); await wait(4);
    }
    world.afterEvents.entityHurt.unsubscribe(ear); globalThis.RW_STEER = undefined; say(!bad.length, "drops", `${n} times ` + bad.join(" | "));
  },
  /** servants at every boss's place: a fair number, on the ground, no harm to their lord, gone with it */
  async court(p, dim) {
    const base = { ...p.location }, bad = [], out = []; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
    for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); }
    for (const id of Object.keys(COURT)) {
      const list = () => [...mobs.values()].filter((m) => ok(m.e) && V.dist(m.e.location, base) < 60 && (m.lord === id || COURT[id].includes(m.id)) && !m.pet && !m.d.boss && m.dead === undefined), e = dim.spawnEntity("rw:" + id, V.add(base, { x: 0, y: 0.2 + DATA[id].hover, z: 10 })), m = adopt(e), at = V.add(base, { x: 0, y: 0, z: 10 });
      const g = muster(dim, at, id, 4), more = muster(dim, at, id, 4); await wait(6); if (g !== 4 || more) bad.push(`${id} guards ${g}, then ${more}`); const kinds = new Set(list().map((x) => x.id)); if (list().some((x) => x.e.location.y < base.y - 1 || !quiet2(() => dim.getBlock(x.e.location).isAir))) bad.push(id + " one in the ground");
      list()[0]?.e.remove(); list()[0]?.e.remove(); await wait(3); const top = muster(dim, at, id, 3, { serve: true }); if (top !== 1) bad.push(`${id} topped up ${top}`); const h = e.getComponent("minecraft:health"), full = h.effectiveMax; let own = 0; const sub = world.afterEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.id === e.id && ev.damageSource.damagingEntity?.typeId?.startsWith("rw:")) own++; }); await wait(160); world.afterEvents.entityHurt.unsubscribe(sub); if (own) bad.push(`${id} hurt by its own ${own}`);
      const n = list().length; if (n > 5) bad.push(`${id} has ${n}`); e.applyDamage(9999, { cause: "entityAttack", damagingEntity: p }); await wait(DATA[id].clips.death[1] + 50); if (list().length) bad.push(`${id} ${list().map((x) => `${x.id} of ${x.lord ?? x.boss_of} ${V.dist(x.e.location, at).toFixed(0)}`)} stay after it fell`); out.push(`${id} ${[...kinds].join("+")} ${n}`);
      for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); } for (const x of dim.getEntities({ families: ["rw_egg"] })) x.remove(); for (const x of dim.getEntities({ type: "minecraft:item" })) x.remove(); p.teleport(base); await wait(3);
    }
    // the same places again after a day, and not before
    const s = { key: "rw:ptest", kind: "boneyard", x: Math.floor(base.x), y: Math.floor(base.y) - 1, z: Math.floor(base.z) + 20 }, c = [guard(p, s), guard(p, s)]; await wait(4); for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); } const again = guard(p, s); world.setDynamicProperty("rw:gptest", world.getAbsoluteTime() - 24001); const day = guard(p, s); if (c[0] !== 4 || c[1] || again || day !== 4) bad.push(`guards: ${c} ${again} ${day}`); world.setDynamicProperty("rw:gptest", undefined); for (const x of dim.getEntities({ families: ["rw"] })) { mobs.delete(x.id); x.remove(); }
    say(!bad.length, "court", out.join(" | ") + " " + bad.join(", "));
  },
  /** all ten as companions: they fight, follow and stay friendly */
  async pets(p, dim) {
    const base = { ...p.location }, bad = [], out = [], ids = Object.keys(DATA).filter((k) => DATA[k].pet); p.addEffect("resistance", 99999, { amplifier: 1, showParticles: false }); p.addEffect("health_boost", 9999, { amplifier: 20, showParticles: false });
    p.setDynamicProperty("rw:pets", JSON.stringify({ ids: Object.fromEntries(ids.map((k) => [k, 0])), out: null })); let own = 0; const cow = [], sub = world.afterEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.id === p.id && ev.damageSource.damagingEntity?.typeId?.startsWith("rw:pet_")) own++; if (ev.hurtEntity.typeId === "minecraft:cow") cow.push(`${ev.damageSource.cause} ${quiet2(() => ev.damageSource.damagingEntity?.typeId)} ${ev.damage}`); }), pen = () => { const c = dim.spawnEntity("minecraft:cow", V.add(base, { x: -4, y: 0, z: 2 })); c.addEffect("slowness", 99999, { amplifier: 9 }); return c; }; let keep; const sub2 = world.afterEvents.entityDie.subscribe((ev) => { const t = quiet2(() => ev.deadEntity.typeId); if (t === "minecraft:cow") cow.push(`died ${ev.damageSource.cause} ${quiet2(() => ev.damageSource.damagingEntity?.typeId)}`); });
    for (const id of ids) {
      p.teleport(base); if (ok(keep)) keep.remove(); keep = pen(); cow.length = 0; const m = callPet(p, id); if (!m) { bad.push(id + " did not come"); continue; } await wait(50); if (!ok(m.e)) { bad.push(id + " left"); continue; }
      const z = []; for (let i = 0; i < 4; i++) { const e = dim.spawnEntity("minecraft:husk", V.add(base, { x: i * 1.6 - 2.4, y: 0, z: 7 })); e.addEffect("resistance", 400, { amplifier: 1 }); z.push(e); } const h0 = 4 * 20, acts = new Set();
      for (let t = 0; t < 260; t++) { await wait(1); if (m.act) acts.add(m.act); if (!z.some(ok)) break; } const left = z.filter(ok).reduce((a, e) => a + e.getComponent("minecraft:health").currentValue, 0);
      out.push(`${id} took ${Math.round(h0 - left)} with ${[...acts].join("/")}`); if (left > h0 - 12) bad.push(id + " does not fight"); if (!ok(keep) || cow.length) bad.push(`${id} harmed a cow: ${cow.join("; ")}`); for (const e of z) if (ok(e)) e.remove();
      p.teleport(V.add(base, { x: 45, y: 0, z: 0 })); await wait(50); if (!ok(m.e)) bad.push(id + " lost on the way"); else if (V.dist(m.e.location, p.location) > 16) bad.push(`${id} stayed behind ${V.dist(m.e.location, p.location).toFixed(0)}`);
      if (ok(m.e)) { const h = m.e.getComponent("minecraft:health"), v = h.currentValue; m.e.applyDamage(20, { cause: "entityAttack", damagingEntity: p }); await wait(2); if (h.currentValue < v) bad.push(`${id} hurt by its owner ${v} ${h.currentValue}`); }
      if (id === "skarn") { m.e.applyDamage(9999, { cause: "entityAttack" }); await wait(6); if (ok(m.e) || mine(p)) bad.push("no faint"); if (!(roster(p).ids.skarn > 0)) bad.push("no rest"); if (callPet(p, "skarn")) bad.push("came while resting"); } else { home(p); await wait(3); if (ok(m.e) || dim.getEntities({ families: ["rw_pet"] }).length) bad.push(id + " did not go home"); }
    }
    p.teleport(base); const r = roster(p); r.out = "khepra"; p.setDynamicProperty("rw:pets", JSON.stringify(r)); const b = comeBack(p); await wait(10); if (!b || !ok(b.e)) bad.push("not back after rejoining"); home(p);
    if (ok(keep)) keep.remove(); if (own) bad.push(`owner hurt ${own} times`); world.afterEvents.entityHurt.unsubscribe(sub); world.afterEvents.entityDie.unsubscribe(sub2); say(!bad.length, "pets", out.join(" | ") + " " + bad.join(", "));
  },
  /** bosses that wait in lairs, and bosses that need an item */
  async calls(p, dim) {
    const bad = [], out = [], home0 = { ...p.location }; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); const inv = p.getComponent("minecraft:inventory").container, clear = () => { for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } }, who = () => dim.getEntities({ families: ["rw_boss"] }).map((e) => e.typeId.slice(3)).join();
    const hold1 = (id) => { inv.setItem(0, new ItemStack(id, 2)); p.selectedSlotIndex = 0; }, left = () => inv.getItem(0)?.amount;
    hold1("rw:grave_bell"); await wait(2); if (!ringOut(p, "rw:grave_bell")) bad.push("bell silent"); if (ringOut(p, "rw:grave_bell")) bad.push("bell rang twice"); await wait(80); out.push("bell " + who() + " left " + left()); if (who() !== "ossuron" || left() !== 1) bad.push("bell"); clear(); await wait(80);
    const a = { x: Math.floor(home0.x) + 6, y: Math.floor(home0.y), z: Math.floor(home0.z) }; dim.setBlockType(a, "rw:altar"); hold1("rw:storm_pearl"); await wait(2); if (!offer(p, dim.getBlock(a))) bad.push("altar refused the pearl"); await wait(80); out.push("pearl " + who() + " left " + left()); if (who() !== "tempesta" || left() !== 1) bad.push("pearl"); clear(); dim.setBlockType(a, "minecraft:air");
    for (let y = -60; y < -45; y += 5) for (const [f, g] of [[-79, -42], [-41, -4]]) for (const [h, k] of [[-79, -42], [-41, -4]]) dim.runCommand(`fill ${f} ${y} ${h} ${g} ${y + 4} ${k} dirt`);
    for (const kind of ["den", "roost"]) {
      const s = { key: "rw:pt" + kind, kind, r: KINDS[kind].r, realm: KINDS[kind].realm, x: -40, z: -40, cx: 0, cz: 0 }, got = await new Promise((done) => { const g = build(dim, s, done); if (!g) done(g); }); if (!got) { bad.push(kind + " not built " + globalThis.RW_WHY); continue; } clear(); await wait(80);
      const L = KINDS[kind].lair; p.teleport({ x: got.x + L.at[0] + 0.5, y: got.y + L.at[1] + 0.2, z: got.z + L.at[2] + 12.5 }); await wait(4); if (!lair(p, got)) bad.push(kind + " nobody home"); await wait(150); out.push(`${kind} ${who()} ${dim.getEntities({ families: ["rw_boss"] }).map((e) => `at ${(e.location.x - got.x).toFixed(0)},${(e.location.y - got.y).toFixed(1)},${(e.location.z - got.z).toFixed(0)}`)}`); if (who() !== L.id) bad.push(kind); clear(); await wait(80); if (lair(p, got)) bad.push(kind + " wakes too often"); wipe(dim, got, 100); p.teleport(home0); await wait(5);
    }
    clear(); say(!bad.length, "calls", out.join(" | ") + " " + bad.join(", "));
  },
  /** in the open world: the ring carries a player up to a floating place, and the wind catches one who falls */
  async isles(p, dim) {
    const out = [], bad = [], hit = [], clear = () => { for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } }; let up = 0; p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); world.afterEvents.entityHurt.subscribe((ev) => { if (ev.hurtEntity.id === p.id) hit.push(`${ev.damageSource.cause} ${quiet2(() => ev.damageSource.damagingEntity?.typeId)} ${ev.damage.toFixed(1)}`); });
    for (const kind of ["isle", "roost", "airship"]) {
      const list = []; for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) { const s = site(i, j); if (s && !s.done && s.kind === kind && Math.hypot(s.x, s.z) > 100 && nearest(s).dist > s.r + 24) list.push(s); } list.sort((a, b) => Math.hypot(a.x, a.z) - Math.hypot(b.x, b.z)); let done = false;
      for (const s of list.slice(0, 4)) { if (done) break; p.addEffect("slow_falling", 200, { showParticles: false }); p.teleport({ x: s.x - 90, y: 160, z: s.z }); for (let k = 0; k < 40 && !site(s.cx, s.cz).done; k++) { await wait(10); p.addEffect("slow_falling", 60, { showParticles: false }); } await wait(80); const q = site(s.cx, s.cz); if (!q.done || q.y === -999) { out.push(`${kind} no room ${globalThis.RW_WHY ?? ""}`); globalThis.RW_WHY = undefined; continue; } done = true;
        const L = LIFT[kind], x = q.x + L.x + 0.5, z = q.z + L.z + 0.5; dim.runCommand(`tickingarea add circle ${q.x} 64 ${q.z} 4 is${kind}`); for (let k = 0; k < 40; k++) { await wait(5); if (quiet2(() => dim.getBlock({ x: q.x + 40, y: q.y, z: q.z })?.typeId && dim.getBlock({ x: q.x, y: q.y, z: q.z + 40 })?.typeId)) break; } p.removeEffect("slow_falling"); clear(); const g = dim.getBlockBelow({ x, y: q.y + L.top - 10, z }, { maxDistance: 90, includePassableBlocks: false }), y0 = (g?.location.y ?? q.y) + 1; p.teleport({ x, y: y0, z }); await wait(30); clear(); let y1 = -99, t = 0; for (; t < 240; t++) { await wait(1); y1 = p.location.y; if (p.isOnGround && y1 > q.y + 20) break; }
        out.push(`${kind} y${q.y} ring ${g?.typeId} at ${g?.location.y} up to ${y1.toFixed(0)} after ${t}, stands on ${quiet2(() => dim.getBlockBelow(p.location, { maxDistance: 5 })?.typeId)}`); if (t >= 240 || y1 < q.y + L.top - 3) bad.push(kind + " lift"); else up++;
        const at1 = p.location; if (t >= 240) out.push(`${(at1.x - x).toFixed(1)}, ${(at1.z - z).toFixed(1)} from the ring, hits ${hit.join("; ")}`); hit.length = 0; clear(); const h = p.getComponent("minecraft:health"); p.removeEffect("resistance"); h.setCurrentValue(h.effectiveMax); p.teleport({ x: q.x + 38, y: q.y + 60, z: q.z }); await wait(260); out.push(`fell to ${p.location.y.toFixed(0)} with ${h.currentValue.toFixed(0)} ${hit.join("; ")}`); if (h.currentValue < 12) bad.push(kind + " hard landing"); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); for (const e of dim.getEntities({ families: ["rw"] })) { mobs.delete(e.id); e.remove(); } dim.runCommand(`tickingarea remove is${kind}`);
      }
    }
    say(!bad.length && up >= 2, "isles", out.join(" | ") + " " + bad.join(", "));
  },
  /** new land: which biomes grow, and what lies on them */
  async biomes(p, dim) {
    const c = {}, g = {}, errs = new Set(); let seen = 0;
    for (let i = 0; i < 16; i++) { const X = 600 + (i % 4) * 420, Z = 600 + Math.floor(i / 4) * 420; dim.runCommand(`tickingarea add circle ${X} 64 ${Z} 4 bb${i}`); let ready = false; for (let k = 0; k < 40 && !ready; k++) { await wait(5); try { ready = [[44, 44], [-44, -44], [44, -44], [-44, 44], [0, 0]].every(([a, b]) => { const t = dim.getTopmostBlock({ x: X + a, z: Z + b }); return t?.typeId && t.location.y < 310; }); } catch { /* loading */ } }
      for (let a = -40; a <= 40; a += 10) for (let b = -40; b <= 40; b += 10) { try { const t = dim.getTopmostBlock({ x: X + a, z: Z + b }); let n = "?"; try { n = dim.getBiome(t.location)?.id ?? "?"; } catch (e) { errs.add(String(e).slice(0, 80)); } seen++; c[n] = (c[n] ?? 0) + 1; if (n.startsWith("rw:") || n === "?") { const k = n + "/" + t.typeId.slice(10); g[k] = (g[k] ?? 0) + 1; } } catch { /* edge */ } } dim.runCommand(`tickingarea remove bb${i}`); }
    const mine = Object.keys(c).filter((k) => k.startsWith("rw:")); say(mine.length >= 3, "biomes", `${[...errs].slice(0, 3)} ${seen} spots, mine ${mine.length}: ` + JSON.stringify(c) + " " + JSON.stringify(g));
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
/** no guards from a place that rose before the test began */
const alone = (dim) => { for (const e of dim.getEntities({ families: ["monster"] })) { mobs.delete(e.id); quiet(e); } };
/** flat land again */
const wipe = (dim, at, H) => { for (let x = -38; x < 38; x += 19) for (let z = -38; z < 38; z += 19) { for (let y = 1; y < H; y += 40) dim.runCommand(`fill ${at.x + x} ${at.y + y} ${at.z + z} ${at.x + x + 18} ${at.y + y + 39} ${at.z + z + 18} air`); dim.runCommand(`fill ${at.x + x} ${at.y - 3} ${at.z + z} ${at.x + x + 18} ${at.y - 1} ${at.z + z + 18} dirt`); dim.runCommand(`fill ${at.x + x} ${at.y} ${at.z + z} ${at.x + x + 18} ${at.y} ${at.z + z + 18} grass_block`); } };
const quiet2 = (f) => { try { return f(); } catch (e) { return undefined; } };
const quiet = (e) => { try { e.remove(); } catch { /* gone */ } };
let q = Promise.resolve();
system.afterEvents.scriptEventReceive.subscribe((ev) => {
  if (ev.id !== "rw:test") return;
  globalThis.RW_DEBUG = true;
  const [name, arg] = ev.message.trim().split(/\s+/); globalThis.RW_STILL = /^(wrath|magic|levels|stride|items|weapons|places|load|mounts|moves|catch|pets|eggs|court|sites|census|day|ride|drops)$/.test(name); // no place may rise in the middle of these
  q = q.then(async () => { globalThis.RW_ONEBAR = name !== "wrath"; const p = world.getAllPlayers()[0]; if (!p || !T[name]) return say(false, name, "no player or test"); try { await T[name](p, p.dimension, arg); } catch (e) { say(false, name, e + " " + e.stack); } });
});
