// The automatic test of the redstone machines on a real Bedrock server: builds each one the way the helper does, runs it
// and looks whether it really does its job.   /scriptevent helper:test machines <facing> [type ...]
import { BlockPermutation, ItemStack, system, world } from "@minecraft/server";
import { placePlan, toWorld } from "./builder.js";
import { generateHouse } from "./house_gen.js";
import { MACHINES, NOT_HERE } from "./machines.js";
import { secretOf } from "./house_secret.js";
import { liftOf } from "./house_city.js";

const wait = (t) => new Promise((r) => system.runTimeout(r, t));
const M = "minecraft:";
const count = (blk, id) => {
    const c = blk?.getComponent("minecraft:inventory")?.container;
    let n = 0;
    for (let i = 0; c && i < c.size; i++)
        if (c.getItem(i)?.typeId === M + id)
            n += c.getItem(i).amount;
    return n;
};
const put = (blk, slot, id, n) => blk.getComponent("minecraft:inventory").container.setItem(slot, new ItemStack(M + id, n));

/** One machine standing in the test world. */
class Site {
    constructor(dim, opts, o, facing) {
        this.dim = dim;
        const r = placePlan(dim, opts, o, facing);
        this.j = r.j;
        this.plan = r.plan;
        this.bad = r.bad;
    }
    w(x, y, z) { return toWorld(this.j, x, y, z); }
    at(x, y, z) { return this.dim.getBlock(this.w(x, y, z)); }
    all(id) { return this.plan.blocks.filter((b) => b.id === M + id); }
    find(id, y) { const b = this.plan.blocks.find((b) => b.id === M + id && (y === undefined || b.y === y)); return b && this.at(b.x, b.y, b.z); }
    /** how many of an item are in the machine's chests and hoppers */
    got(id, kinds = ["chest", "hopper", "barrel"]) { let n = 0; for (const k of kinds) for (const b of this.all(k)) n += count(this.at(b.x, b.y, b.z), id); return n; }
    set(x, y, z, id, states) { this.at(x, y, z).setPermutation(BlockPermutation.resolve(M + id, states)); }
    flip(x, y, z, state, v) { const b = this.at(x, y, z); b.setPermutation(b.permutation.withState(state, v)); }
    ents(q, pad = 1) {
        const a = this.w(this.plan.minX - pad, -1, this.plan.minZ - pad), b = this.w(this.plan.maxX + pad, this.plan.maxY + 1, this.plan.maxZ + pad);
        const inBox = (e) => { const l = e.location; return l.x >= Math.min(a.x, b.x) && l.x <= Math.max(a.x, b.x) + 1 && l.z >= Math.min(a.z, b.z) && l.z <= Math.max(a.z, b.z) + 1 && l.y >= a.y && l.y <= b.y + 1; };
        return this.dim.getEntities(q).filter(inBox);
    }
    /** blocks that are not what the plan put there */
    wrong(skip = []) {
        const out = {};
        const SAME = { unlit_redstone_lamp: "redstone_lamp", flowing_water: "water", flowing_lava: "lava", lit_furnace: "furnace", powered_repeater: "unpowered_repeater", powered_comparator: "unpowered_comparator", unlit_redstone_torch: "redstone_torch" };
        for (const b of this.plan.blocks) {
            const n = this.at(b.x, b.y, b.z)?.typeId.slice(10);
            const want = b.id.slice(10);
            if (n !== want && !skip.includes(want) && SAME[n] !== want && !(want === "bee_nest" && n === "beehive") && !(want === "water" && n === "bubble_column"))
                (out[`${want}->${n}`] ??= []).push(`${b.x},${b.y},${b.z}`);
        }
        return out;
    }
}
const log2 = (x) => console.warn("[test] trace " + x);
world.afterEvents.entityDie.subscribe((ev) => { try { log2(`${ev.deadEntity.typeId} died: ${ev.damageSource.cause} ${ev.damageSource.damagingEntity?.typeId ?? ""}`); } catch { /* gone */ } });
world.beforeEvents.entityRemove.subscribe((ev) => { const e = ev.removedEntity; if (/cow|zombie/.test(e.typeId)) log2(`${e.typeId} removed at ${JSON.stringify(e.location)}`); });
const T = {
    async autodoor(s) {
        const cow = s.dim.spawnEntity(M + "cow", { ...center(s.w(2, 1, 0)) });
        const seen = [];
        for (let i = 0; i < 8; i++) {
            seen.push(cow.isValid ? `${cow.location.x.toFixed(1)},${(cow.location.y - s.j.oy).toFixed(1)},${cow.location.z.toFixed(1)}` : "gone");
            await wait(1);
        }
        log2("cow " + seen.join(" | "));
        await wait(8);
        const open = s.at(2, 1, 1).permutation.getState("open_bit");
        cow.remove();
        await wait(50);
        return { ok: open === true && s.at(2, 1, 1).permutation.getState("open_bit") === false, open };
    },
    async lamp(s) {
        s.flip(2, 1, 2, "open_bit", true);
        await wait(6);
        const lit = s.all("redstone_lamp").filter((b) => s.at(b.x, b.y, b.z).typeId === M + "lit_redstone_lamp").length;
        s.flip(2, 1, 2, "open_bit", false);
        await wait(10);
        const still = s.all("redstone_lamp").filter((b) => s.at(b.x, b.y, b.z).typeId === M + "lit_redstone_lamp").length;
        return { ok: lit === 5 && still === 0, lit, still };
    },
    async smelter(s) {
        put(s.at(1, 4, 1), 0, "raw_iron", 4);
        put(s.at(0, 3, 1), 0, "coal", 2);
        await wait(500);
        const n = count(s.at(1, 0, 1), "iron_ingot");
        return { ok: n >= 1, ingots: n };
    },
    async supersmelter(s) {
        put(s.find("chest", 4), 0, "raw_iron", 16);
        put(s.find("chest", 3), 0, "coal", 8);
        await wait(700);
        const n = count(s.find("chest", 0), "iron_ingot"), lit = s.all("furnace").filter((b) => s.at(b.x, b.y, b.z).typeId === M + "lit_furnace").length;
        return { ok: n >= 2, ingots: n, lit };
    },
    opts_sorter: { w: 3 },
    async sorter(s) {
        const c = s.find("chest", 4);
        put(c, 0, "cobblestone", 30);
        put(c, 1, "dirt", 30);
        const before = `${s.at(0, 0, 1).typeId.slice(10)} ${s.at(0, 0, 3).typeId.slice(10)} lock ${s.at(0, 1, 1).permutation.getState("toggle_bit")}`;
        const tr = [];
        for (let i = 0; i < 340; i++) {
            await wait(5);
            const now = `${count(s.at(0, 2, 1), "cobblestone")}/${count(s.at(0, 1, 1), "cobblestone")} ${s.at(0, 0, 1).typeId === M + "redstone_torch" ? "T" : "-"}${s.at(0, 1, 1).permutation.getState("toggle_bit") ? "L" : "-"}${s.at(0, 0, 3).typeId === M + "powered_repeater" ? "R" : "-"}${s.at(0, 2, 3).permutation.getState("redstone_signal")}`;
            if (now !== tr[tr.length - 1])
                tr.push(now);
        }
        log2(tr.slice(0, 90).join(" | "));
        const k = ["cobblestone", "dirt"];
        const r = [0, 1].map((x) => [count(s.at(x, 1, 0), k[x]) + count(s.at(x, 1, 1), k[x]), count(s.at(x, 1, 0), k[1 - x]) + count(s.at(x, 1, 1), k[1 - x]), count(s.at(x, 2, 1), k[x])]);
        const st = [0, 1].map((x) => `${s.at(x, 0, 1).typeId.slice(10)} ${s.at(x, 0, 3).typeId.slice(10)} dust ${s.at(x, 2, 3).permutation.getState("redstone_signal")}/${s.at(x, 1, 4).permutation.getState("redstone_signal")} lock ${s.at(x, 1, 1).permutation.getState("toggle_bit")}`);
        return { ok: r.every(([a, b]) => a >= 5 && b === 0), sorted: JSON.stringify(r), st, before };
    },
    async cobblegen(s) {
        await wait(120);
        const a = s.at(1, 2, 2).typeId;
        s.set(1, 2, 2, "air");
        await wait(80);
        const b = s.at(1, 2, 2).typeId;
        const lava = s.at(1, 2, 1).typeId;
        return { ok: a === M + "cobblestone" && b === a && lava === M + "lava", a, b, lava };
    },
    opts_music: { variant: 0 },
    async music(s) {
        const reps = s.all("unpowered_repeater");
        const btn = s.all("stone_button")[0];
        s.flip(btn.x, btn.y, btn.z, "button_pressed_bit", true);
        await wait(30);
        const on1 = reps.filter((b) => s.at(b.x, b.y, b.z).typeId === M + "powered_repeater").length;
        const st = s.all("chiseled_stone_bricks")[0];
        s.set(st.x, st.y, st.z, "redstone_block");
        await wait(560);
        const on = reps.filter((b) => s.at(b.x, b.y, b.z).typeId === M + "powered_repeater").length;
        return { ok: on1 > 0 && on === reps.length, button: on1, on, of: reps.length };
    },
    canefarm: (s) => stalks(s, "reeds", "sugar_cane"),
    bamboofarm: (s) => stalks(s, "bamboo", "bamboo"),
    cactusfarm: (s) => stalks(s, "cactus", "cactus"),
    opts_fruitfarm: { variant: 0 },
    async fruitfarm(s) {
        const stems = s.all("pumpkin_stem");
        for (const b of stems) {
            const st = s.at(b.x, b.y, b.z);
            s.set(b.x, b.y, b.z + 1, "pumpkin");
            st.setPermutation(st.permutation.withState("growth", 7).withState("facing_direction", { north: 2, south: 3, west: 4, east: 5 }[s.j.facing]));
        }
        await wait(200);
        const n = s.got("pumpkin");
        return { ok: n >= stems.length - 1, n, of: stems.length, wire: s.at(1, 4, 2).permutation.getState("redstone_signal") };
    },
    async cropfarm(s) {
        for (const c of ["wheat", "carrots", "potatoes"])
            for (const b of s.all(c))
                s.flip(b.x, b.y, b.z, "growth", 7);
        const btn = s.all("stone_button")[0];
        const press = async () => { s.flip(btn.x, btn.y, btn.z, "button_pressed_bit", true); await wait(20); s.flip(btn.x, btn.y, btn.z, "button_pressed_bit", false); };
        await press();
        await wait(20);
        const water = s.at(2, 1, 1)?.typeId;
        await wait(160);
        await press();
        await wait(60);
        const back = s.all("dispenser").filter((b) => count(s.at(b.x, b.y, b.z), "water_bucket") === 1).length;
        const n = s.got("wheat") + s.got("carrot") + s.got("potato");
        return { ok: n >= 10 && back === s.all("dispenser").length, n, back, of: s.all("dispenser").length, water };
    },
    async honeyfarm(s) {
        for (const b of s.all("beehive"))
            s.flip(b.x, b.y, b.z, "honey_level", 5);
        await wait(80);
        const n = s.got("honeycomb");
        const bees = s.ents({ type: M + "bee" }, 12).length;
        const lv = s.all("beehive").map((b) => s.at(b.x, b.y, b.z).permutation.getState("honey_level")).join("");
        const loose = s.ents({ type: M + "item" }, 3).map((e) => { const l = e.location; return `${e.getComponent("minecraft:item").itemStack.typeId.slice(10)}@${(l.x - s.j.ox).toFixed(1)},${(l.y - s.j.oy).toFixed(1)},${(l.z - s.j.oz).toFixed(1)}`; }).join(" ");
        return { ok: n >= 1.5 * s.all("beehive").length, n, loose, bees, lv, shears: s.got("shears", ["dispenser"]) };
    },
    async chickencooker(s) {
        const d = s.find("dispenser");
        for (let i = 0; i < 6; i++)
            put(d, i, "egg", 16);
        await wait(700);
        const left = s.got("egg", ["dispenser", "hopper"]);
        const room = (e) => { const a = s.w(0, 1, 0), b = s.w(4, 1, 4), l = e.location; return l.x >= Math.min(a.x, b.x) && l.x <= Math.max(a.x, b.x) + 1 && l.z >= Math.min(a.z, b.z) && l.z <= Math.max(a.z, b.z) + 1 && l.y < a.y + 1.5; };
        const chicks = s.ents({ type: M + "chicken" }).filter(room);
        for (const c of chicks)
            try { c.triggerEvent("minecraft:ageable_grow_up"); } catch { /* grown */ }
        await wait(200);
        const n = s.got("cooked_chicken"), hens = s.ents({ type: M + "chicken" }).length;
        return { ok: left < 60 && n >= 1, eggsLeft: left, chicks: chicks.length, cooked: n, hensLeft: hens };
    },
    async tradinghall(s) {
        await wait(900);
        const v = s.ents({ type: M + "villager_v2" });
        const jobs = v.map((e) => e.getComponent("minecraft:variant")?.value ?? -1);
        return { ok: v.length >= 5 && jobs.every((x) => x > 0), jobs: jobs.join(",") };
    },
    async mobfarm(s) {
        const z = s.dim.spawnEntity(M + "zombie", center(s.w(9, 22, 2)));
        z.addTag("t_mob");
        z.nameTag = "t";
        await wait(500);
        const l = z.isValid ? z.location : undefined;
        const hp = z.isValid ? z.getComponent("minecraft:health").currentValue : 0;
        const y = l ? l.y - s.j.oy : -1;
        const dark = s.at(3, 23, 3)?.getLightLevel?.();
        const n = s.got("rotten_flesh");
        return { ok: z.isValid && y < 3 && hp <= 4, y: y.toFixed(1), hp, dark, n };
    },
    async ironfarm(s) {
        let seen = 0;
        const where = [];
        for (let i = 0; i < 100 && s.got("iron_ingot") < 3; i++) {
            await wait(50);
            const g = s.ents({ type: M + "iron_golem" }, 12);
            seen = Math.max(seen, g.length);
            if (g.length && where.length < 4)
                where.push(g.map((e) => `${(e.location.x - s.j.ox).toFixed(0)},${(e.location.y - s.j.oy).toFixed(0)},${(e.location.z - s.j.oz).toFixed(0)}`).join("/"));
        }
        const jobs = s.ents({ type: M + "villager_v2" }).map((e) => e.getComponent("minecraft:variant")?.value ?? -1);
        return { ok: s.got("iron_ingot") > 0, iron: s.got("iron_ingot"), seen, where, jobs: jobs.join(",") };
    },
    async flyingmachine(s) {
        const btn = s.all("stone_button")[0];
        s.flip(btn.x, btn.y, btn.z, "button_pressed_bit", true);
        await wait(300);
        const b0 = s.all("sticky_piston")[0];
        let far;
        for (let d = 0; d < 60 && far === undefined; d++)
            for (const k of [d, -d])
                if (s.at(b0.x, b0.y, b0.z + k)?.typeId === M + "sticky_piston")
                    far = k;
        return { ok: Math.abs(far ?? 0) >= 6, far };
    },
    opts_secrethouse: { variant: 0, size: 1, wood: 1, light: true, furniture: true },
    async secrethouse(s) {
        const q = secretOf(s.j.opts);
        const door = () => [1, 2].map((y) => s.at(q.dx, y, q.r).typeId.slice(10)).join("+");
        const a = door();
        const lev = s.at(q.leverX, 1, q.r);
        lev.setPermutation(lev.permutation.withState("open_bit", true));
        await wait(20);
        const b = door();
        lev.setPermutation(lev.permutation.withState("open_bit", false));
        await wait(20);
        const c = door();
        return { ok: a === "bookshelf+bookshelf" && b === "air+air" && c === a, a, b, c };
    },
    opts_elevator: { variant: 0, size: 1, floors: 4, wood: 1, light: true, furniture: true },
    async elevator(s) {
        const l = liftOf(s.j.opts);
        await wait(60);
        let up = 0, down = 0;
        for (let y = 1; y <= l.top(); y++) {
            const a = s.at(l.up, y, l.z), b = s.at(l.down, y, l.z);
            up += a.typeId === M + "bubble_column" && !a.permutation.getState("drag_down") ? 1 : 0;
            down += b.typeId === M + "bubble_column" && !!b.permutation.getState("drag_down") ? 1 : 0;
        }
        return { ok: up === l.top() && down === l.top(), up, down, of: l.top() };
    },
};
const center = (w) => ({ x: w.x + 0.5, y: w.y, z: w.z + 0.5 });
/** Cane, bamboo, cactus: grown to three blocks, the pistons cut them and the pieces reach the chest. */
async function stalks(s, id, item) {
    const st = s.all(id);
    for (const b of st) {
        s.at(b.x, b.y + 1, b.z).setPermutation(s.at(b.x, b.y, b.z).permutation);
        s.at(b.x, b.y + 2, b.z).setPermutation(s.at(b.x, b.y, b.z).permutation);
    }
    await wait(260);
    const n = s.got(item);
    const cut = st.filter((b) => s.at(b.x, b.y, b.z).typeId === M + id && s.at(b.x, b.y + 1, b.z).typeId !== M + id).length;
    return { ok: cut === st.length && n >= st.length, got: n, cut, of: st.length };
}
const FACES = ["south", "north", "east", "west"];
/** Where the plan's box starts when its corner should be at `c`. */
function originFor(opts, c, facing) {
    const plan = generateHouse(opts);
    const j = { ox: 0, oy: 0, oz: 0, facing };
    const a = toWorld(j, plan.minX, 0, plan.minZ), b = toWorld(j, plan.maxX, 0, plan.maxZ);
    return { x: c.x - Math.min(a.x, b.x), y: c.y, z: c.z - Math.min(a.z, b.z) };
}
const CELL = 22;
async function runAll(list, facing, layer, log) {
    const dim = world.getDimension("overworld");
    const res = await Promise.all(list.map(async (type, i) => {
        if (!type)
            return undefined;
        await wait(1 + i * 4);
        const c = { x: -36 + (i % 5) * CELL, y: -44 + layer * 45, z: -36 + Math.floor(i / 5) * CELL }; // (the ones with mobs are near the player, far ones vanish)
        try {
            const opts = { type, size: 1, light: true, furniture: true, ...(T["opts_" + type] ?? {}) };
            dim.fillBlocks(new BlockVolumeOf({ x: c.x - 1, y: c.y - 1, z: c.z - 1 }, { x: c.x + 21, y: c.y - 1, z: c.z + 21 }), M + "stone");
            const s = new Site(dim, opts, originFor(opts, c, facing), facing);
            await wait(20);
            const wrong = s.wrong();
            const r = T[type] ? await T[type](s) : { ok: true };
            const ok = r.ok && !s.bad.length;
            log(`${ok ? "ok  " : "BAD "} ${facing} ${type} ${JSON.stringify(r)}${s.bad.length ? " no block: " + s.bad.join(",") : ""}${Object.keys(wrong).length ? " changed: " + JSON.stringify(wrong) : ""}`);
            return ok ? undefined : type;
        }
        catch (e) {
            log(`BAD  ${facing} ${type} ${e} ${String(e?.stack).split("\n").slice(0, 2).join(" | ")}`);
            return type;
        }
    }));
    return res.filter(Boolean);
}
import { BlockVolume as BlockVolumeOf } from "@minecraft/server";
/** Looks for a way to make the item filter work here: one lane, 40 stones, then nothing more. */
export async function sortprobe(p, args, log) {
    const dim = p.dimension;
    await Promise.all(["sticks7", "sticks1", "fast7", "fast1"].map(async (kind, i) => {
        dim.fillBlocks(new BlockVolumeOf({ x: -34 + i * 14, y: -21, z: 59 }, { x: -24 + i * 14, y: -21, z: 67 }), M + "stone");
        const s = new Site(dim, { type: "sorter", size: 0 }, { x: -30 + i * 14, y: -20, z: 60 }, "south");
        const box = (x, y, z) => s.at(x, y, z).getComponent("minecraft:inventory").container;
        if (kind.endsWith("1"))
            for (let x = 0; x < 4; x++) for (let k = 1; k < 5; k++) box(x, 2, 1).setItem(k, new ItemStack(M + "stick", 1));
        if (kind.startsWith("fast")) { s.set(-1, 3, 1, "stone"); s.set(0, 4, 1, "chest"); }
        await wait(20);
        const top = kind.startsWith("fast") ? s.at(0, 4, 1) : s.find("chest", 4);
        const kinds = ["cobblestone", "dirt", "cobblestone", "sand", "dirt", "cobblestone"];
        kinds.forEach((k, j) => put(top, j, k, j > 2 ? 20 : 64));
        const tr = [];
        for (let t = 0; t < 4600 && tr.length < 400; t += 2) {
            await wait(2);
            const now = `${count(s.at(0, 2, 1), "cobblestone")}/${count(s.at(0, 1, 1), "cobblestone")}${s.at(0, 1, 1).permutation.getState("toggle_bit") ? "L" : "-"}${s.at(0, 2, 3).permutation.getState("redstone_signal")}`;
            if (now !== tr[tr.length - 1]?.slice(tr[tr.length - 1].indexOf(":") + 1)) tr.push(t + ":" + now);
            if (t > 800 && !["cobblestone", "dirt", "sand"].some((k) => count(top, k)) && t % 400 === 0) break;
        }
        const list = (c) => { const r = []; for (let q = 0; q < c.size; q++) { const it = c.getItem(q); if (it) r.push(it.typeId.slice(10, 14) + it.amount); } return r.join("+"); };
        log(`sortprobe ${kind}: filters ${[0, 1, 2, 3].map((x) => list(box(x, 2, 1))).join(" , ")} barrels ${[0, 1, 2, 3].map((x) => list(box(x, 1, 0)) || "-").join(" , ")} rest ${list(box(4, 3, 1))}`);
        log(`sortprobe ${kind}: ${tr.slice(20, 60).join(" ")} ... ${tr.slice(-30).join(" ")}`);
    }));
}
export async function machines(p, args, log) {
    const facing = FACES.includes(args[0]) ? args[0] : "south";
    const only = args.slice(1);
    const list = only.length ? only : [...MACHINES.map((m) => m[0]).filter((t) => !NOT_HERE[t]), "secrethouse", "elevator"];
    // the ones the test puts mobs in come near the player: far away, mobs vanish
    const near = { autodoor: 6, mobfarm: 7 };
    for (const t in near)
        if (list.includes(t)) {
            while (list.length <= near[t]) list.push("");
            const i = list.indexOf(t);
            [list[i], list[near[t]]] = [list[near[t]], t];
        }
    const y = -44 + FACES.indexOf(facing) * 45;
    if (y > 0) {
        p.dimension.getBlock({ x: 0, y: y + 26, z: 0 }).setType(M + "stone");
        p.teleport({ x: 0.5, y: y + 27, z: 0.5 });
    }
    const bad = await runAll(list, facing, FACES.indexOf(facing), log);
    if (bad.length)
        throw new Error(facing + ": " + bad.join(", "));
}
/** Every new building in every look: all blocks exist and stand where the plan puts them. */
export async function buildings(p, args, log) {
    const dim = world.getDimension("overworld");
    const c = { x: -60, y: 130, z: -60 };
    const todo = [];
    for (const [type, n] of [["secrethouse", 3], ["basement", 3], ["storage", 2], ["bank", 2], ["skyscraper", 3], ["elevator", 2], ["windmill", 2], ["ship", 2]])
        for (let v = 0; v < n; v++)
            todo.push({ type, variant: v, size: v % 3, wood: v * 3, light: true, furniture: true });
    for (let t = 0; t < 21; t++)
        todo.push({ type: "standard", style: 4, variant: t + 21 * (7 + t * 13), size: t % 3, floors: 1 + (t % 4), light: true, furniture: true, pool: t % 2 === 0, wood: t % 9, people: t === 5 ? 6 : undefined });
    let bad = 0;
    for (let i = 0; i < todo.length; i++) {
        const facing = FACES[i % 4];
        const at = { x: c.x + (i % 3) * 40, y: c.y + (i % 2) * 90, z: c.z + (Math.floor(i / 3) % 3) * 40 };
        const s = new Site(dim, todo[i], originFor(todo[i], at, facing), facing);
        await wait(10);
        const wrong = s.wrong(["gravel"]); // (this test builds in the air)
        const n = Object.values(wrong).reduce((a, b) => a + b.length, 0);
        if (s.bad.length || n > s.plan.blocks.length * 0.01) {
            bad++;
            log(`BAD  ${JSON.stringify(todo[i])} no block: ${[...new Set(s.bad)]} changed: ${JSON.stringify(wrong)}`);
        }
        else if (n)
            log(`ok   ${todo[i].type} ${todo[i].variant} changed: ${JSON.stringify(wrong)}`);
        for (const e of s.ents({ type: M + "item" }, 3))
            e.remove();
        for (const b of s.plan.blocks) // room for the next one
            try { s.at(b.x, b.y, b.z).setType(M + "air"); } catch { /* unloaded */ }
        await wait(2);
    }
    log(`buildings: ${todo.length - bad} of ${todo.length} stand as planned`);
    if (bad)
        throw new Error(bad + " buildings lose blocks");
}
