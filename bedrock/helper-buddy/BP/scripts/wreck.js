// Jobs that change what is already there (3.0): planting trees, tearing a building down, breaking blocks. The helper's own
// last build comes down exactly as it was put up; any other building is the one the player looks at. Chests, barrels and
// other people's things in them are left alone.
import { system } from "@minecraft/server";
import { act } from "./anim.js";
import { isNatural, planCells } from "./builder.js";
import { addXp } from "./combat.js";
import { hopToward, isStuck, resetProgress, steer, stopMoving } from "./move.js";
import { getName, getOwner, getSettings, rt, setAi, setHome, setModeProp, setWorking, workMult } from "./state.js";
import { getContainer, getTool, storeOrDrop } from "./storage.js";
import { breakPlan, computeDrops } from "./tools.js";
import { center, dist, distXZ, floorV, isPassable, safeBlock, tellOwner } from "./util.js";

const MAX = 6000;
const M = "minecraft:";
export const SAPLINGS = [
    ["dark_oak_sapling", /(โอ๊คดำ|โอ๊คมืด|โอ๊คเข้ม|dark ?oak)/], ["cherry_sapling", /(ซากุระ|เชอร์รี่|เชอรี่|cherry)/], ["mangrove_propagule", /(โกงกาง|แมงโกรฟ|mangrove)/],
    ["birch_sapling", /(เบิร์ช|เบิช|birch)/], ["spruce_sapling", /(สปรูซ|ต้นสน|spruce|pine)/], ["jungle_sapling", /(ป่าดิบ|จังเกิ้ล|จังเกิล|jungle)/],
    ["acacia_sapling", /(อะคาเซีย|อาคาเซีย|อะเคเชีย|acacia)/], ["pale_oak_sapling", /(โอ๊คซีด|pale ?oak)/], ["oak_sapling", /(โอ๊ค|โอ๊ก|oak)/],
];
const SAP = new Set(SAPLINGS.map((s) => M + s[0]));
const STRUCTURE = "(บ้าน|ตึก|อาคาร|สิ่งก่อสร้าง|โครงสร้าง|ฐาน|หอ|กำแพง|ปราสาท|ฟาร์ม|สะพาน|กระท่อม|เครื่อง|เรือ|กังหัน|ลิฟต์|ธนาคาร|ที่(เธอ|นาย|แก|มึง|เอ็ง|คุณ)?(เพิ่ง)?สร้าง|ทั้งหลัง)";
const RE_PLANT = /ปลูกต้นไม้|ปลูกต้น(?!ข้าว)|ปลูกป่า|ปลูก(ต้น)?กล้า|ปลูกไม้|ลงต้นกล้า|\bplant (\d+ |some |a few |a |an |more )?([a-z]+ ){0,2}(trees?|saplings?|propagules?)\b|plant a forest|grow (some |a few |\d+ )?trees|reforest/;
const RE_WRECK = new RegExp("(ทำลาย|รื้อ|ทุบ|พัง|ถล่ม)(ทิ้ง)?(ให้หมด)?\\s*" + STRUCTURE + "|รื้อถอน|รื้อทิ้ง|^รื้อ$|\\bdemolish|\\b(tear|knock|pull|take) (it |this |that |them |the [a-z ]+ |my [a-z ]+ |your [a-z ]+ )?down\\b" +
    "|\\b(destroy|wreck|dismantle|remove|break down) (the |this |that |my |your )?(whole )?(house|building|structure|base|tower|wall|castle|farm|bridge|hut|thing you built|build|whole thing)");
/** Planting trees, tearing a building down, breaking blocks (or undefined). `n`: numbers read, `blk`: the block named. */
export function wreckIn(t, n, blk, qty) {
    if (RE_PLANT.test(n)) {
        const q = /(\d+)/.exec(n);
        return { k: "planttree", n: q ? Math.min(64, Number(q[1])) : 5, item: SAPLINGS.find((s) => s[1].test(t))?.[0] };
    }
    if (/(คริสตัล|crystal|มังกร|dragon|wither|วิเธอร์)/.test(t))
        return undefined;
    if (RE_WRECK.test(t))
        return { k: "wreck", last: /ที่(เธอ|นาย|แก|มึง|เอ็ง|คุณ)?(เพิ่ง)?สร้าง|เมื่อกี้|เมื่อกี๊|ล่าสุด|you (just )?(built|made)|your (house|build|building)/.test(t) };
    if (!/(ทุบ|ทำลาย|พัง|ขุดทิ้ง|\bbreak|\bdestroy|\bsmash)/.test(t))
        return undefined;
    const a = /(-?\d+)[\s,]+(-?\d+)[\s,]+(-?\d+)\s*(?:ถึง|จนถึง|to|until|and|และ|กับ|-|ไป)\s*(-?\d+)[\s,]+(-?\d+)[\s,]+(-?\d+)/.exec(n);
    if (a) {
        const v = a.slice(1).map(Number);
        return { k: "breakblocks", from: { x: v[0], y: v[1], z: v[2] }, to: { x: v[3], y: v[4], z: v[5] } };
    }
    if (blk && !/(บล็อ[คก](นี้|นั้น)|this block|that block)/.test(t))
        return { k: "breakblocks", ids: blk.ids, name: blk.th, n: qty ?? 10 };
    if (/(บล็อ[คก]|\bblocks?\b)/.test(t))
        return { k: "breakblocks" };
    return undefined;
}
// ------------------------------------------------------------------ starting one
function looked(p) {
    try {
        return p.getBlockFromViewDirection({ maxDistance: 64 })?.block?.location;
    }
    catch {
        return undefined;
    }
}
const KEEP = /(bedrock|chest|barrel|shulker_box|portal|end_gateway|mob_spawner|trial_spawner|vault|command_block|barrier|structure_block|jigsaw)/;
const breakable = (b) => !!b && !b.isAir && !b.isLiquid && !KEEP.test(b.typeId);
export function startWreck(h, p, it) {
    const j = { kind: it.k, todo: undefined, count: 0, seed: looked(p), at: floorV(p.location), ...it };
    if (dist(p.location, h.location) > 40 || p.dimension.id !== h.dimension.id)
        j.at = floorV(h.location);
    rt(h).wreck = j;
    setHome(h, floorV(h.location));
    setModeProp(h, "wreck");
    resetProgress(h);
}
export const wreckStatus = (h) => { const j = rt(h).wreck; return j?.total ? `${Math.round((100 * j.count) / j.total)}%` : undefined; };
export const wreckBusy = (h) => !!rt(h).wreck;
const tell = (h, msg) => tellOwner(getOwner(h), getName(h), msg);
function done(h, msg, xp = 0) {
    rt(h).wreck = undefined;
    setWorking(h, false);
    stopMoving(h);
    if (msg)
        tell(h, msg);
    if (xp) {
        addXp(h, xp);
        act(h, "cheer");
    }
    setModeProp(h, "stay");
}
// ------------------------------------------------------------------ looking around, a bit every tick
/** Works through a list of places without holding up the game. */
function* spots(a, b) {
    for (let y = Math.max(a.y, b.y); y >= Math.min(a.y, b.y); y--)
        for (let x = Math.min(a.x, b.x); x <= Math.max(a.x, b.x); x++)
            for (let z = Math.min(a.z, b.z); z <= Math.max(a.z, b.z); z++)
                yield { x, y, z };
}
const SAME = { lit_redstone_lamp: "redstone_lamp", lit_furnace: "furnace", lit_smoker: "smoker", lit_blast_furnace: "blast_furnace", powered_repeater: "unpowered_repeater", powered_comparator: "unpowered_comparator", unlit_redstone_torch: "redstone_torch", flowing_water: "water", flowing_lava: "lava", bubble_column: "water", dirt: "farmland" };
function* findLast(h, j) {
    let last;
    try {
        last = JSON.parse(h.getDynamicProperty("h:lastBuilt"));
    }
    catch {
        /* nothing built yet */
    }
    if (!last || last.dim !== h.dimension.id)
        return;
    const wet = [], dry = [];
    for (const c of planCells(last)) {
        const b = safeBlock(h.dimension, c);
        const n = b?.typeId;
        if (b && !b.isAir && (n === c.id || M + (SAME[n?.slice(10)] ?? "-") === c.id) && !KEEP.test(n))
            (b.isLiquid || n === M + "bubble_column" ? wet : dry).push({ x: c.x, y: c.y, z: c.z });
        yield;
    }
    // water and lava first, or they run down when the walls go
    j.todo = [...wet, ...dry.sort((a, b) => b.y - a.y)];
    j.own = true;
}
const built = (b, trees) => breakable(b) && !isNatural(b, trees);
function* findLooked(h, j) {
    const dim = h.dimension;
    const trees = new Map();
    let seed = j.seed && built(safeBlock(dim, j.seed), trees) ? j.seed : undefined;
    if (!seed) {
        let bd = 1e9;
        for (const p of spots({ x: j.at.x - 10, y: j.at.y - 2, z: j.at.z - 10 }, { x: j.at.x + 10, y: j.at.y + 5, z: j.at.z + 10 })) {
            const d = dist(p, j.at);
            if (d < bd && built(safeBlock(dim, p), trees)) {
                bd = d;
                seed = p;
            }
            yield;
        }
    }
    if (!seed)
        return;
    const k = (p) => `${p.x},${p.y},${p.z}`;
    const seen = new Set([k(seed)]);
    const q = [seed];
    const out = [];
    for (let i = 0; i < q.length && out.length < MAX; i++) {
        const p = q[i];
        out.push(p);
        for (let dx = -1; dx <= 1; dx++)
            for (let dy = -1; dy <= 1; dy++)
                for (let dz = -1; dz <= 1; dz++) {
                    const n = { x: p.x + dx, y: p.y + dy, z: p.z + dz };
                    const key = k(n);
                    if (seen.has(key) || Math.abs(n.x - seed.x) > 48 || Math.abs(n.y - seed.y) > 64 || Math.abs(n.z - seed.z) > 48)
                        continue;
                    seen.add(key);
                    if (built(safeBlock(dim, n), trees))
                        q.push(n);
                    yield;
                }
    }
    j.todo = out.sort((a, b) => b.y - a.y);
}
function* findBlocks(h, j) {
    const dim = h.dimension;
    const out = [];
    if (j.from) {
        for (const p of spots(j.from, j.to)) {
            if (out.length >= MAX)
                break;
            if (breakable(safeBlock(dim, p)))
                out.push(p);
            yield;
        }
    }
    else if (j.ids) {
        const c = floorV(h.location);
        for (const p of spots({ x: c.x - 16, y: c.y - 8, z: c.z - 16 }, { x: c.x + 16, y: c.y + 8, z: c.z + 16 })) {
            if (j.ids.includes(safeBlock(dim, p)?.typeId))
                out.push(p);
            yield;
        }
        out.sort((a, b) => dist(a, h.location) - dist(b, h.location));
        out.length = Math.min(out.length, j.n);
    }
    else if (j.seed && breakable(safeBlock(dim, j.seed)))
        out.push(j.seed);
    j.todo = out;
}
const SOIL = new Set(["grass_block", "dirt", "coarse_dirt", "podzol", "rooted_dirt", "mycelium", "mud", "moss_block"].map((x) => M + x));
const LOW = /(short_grass|tall_grass|fern|dead_bush|flower|dandelion|poppy|tulip|orchid|allium|bluet|daisy|snow_layer|leaf_litter|petals|bush|dry_grass)/;
/** Room for a tree: earth below, air above it for 5 blocks, no tree or sapling right next to it. */
function treeSpot(dim, p) {
    if (!SOIL.has(safeBlock(dim, { x: p.x, y: p.y - 1, z: p.z })?.typeId))
        return false;
    for (let y = 0; y < 5; y++) {
        const b = safeBlock(dim, { x: p.x, y: p.y + y, z: p.z });
        if (!b || (!b.isAir && !(y === 0 && LOW.test(b.typeId))))
            return false;
    }
    for (let dx = -1; dx <= 1; dx++)
        for (let dz = -1; dz <= 1; dz++)
            if (/(_log|_stem|sapling|propagule)$/.test(safeBlock(dim, { x: p.x + dx, y: p.y, z: p.z + dz })?.typeId ?? ""))
                return false;
    return true;
}
function* findTreeSpots(h, j) {
    const c = j.at;
    const out = [];
    for (let dx = -14; dx <= 14; dx += 4)
        for (let dz = -14; dz <= 14; dz += 4)
            for (let dy = 4; dy >= -4; dy--) {
                const p = { x: c.x + dx, y: c.y + dy, z: c.z + dz };
                yield;
                if ((dx || dz) && treeSpot(h.dimension, p)) {
                    out.push(p);
                    break;
                }
            }
    j.todo = out.sort((a, b) => dist(a, c) - dist(b, c));
}
// ------------------------------------------------------------------ every tick
/** Walks close to a block. True when it can reach it (after a while it reaches it "by magic", so nothing gets stuck). */
function near(h, j, p, reach = 6) {
    const d = distXZ(h.location, center(p));
    if (d <= reach) {
        j.walk = 0;
        stopMoving(h);
        return true;
    }
    j.walk = (j.walk ?? 0) + 1;
    const res = steer(h, center(p), reach - 0.5);
    if (res.status === "blocked" || res.status === "cliff" || isStuck(h, d, 30)) {
        if (!hopToward(h, center(p)))
            j.walk += 10;
        resetProgress(h);
    }
    return j.walk > 120;
}
function saplingSlot(h, item) {
    const c = getContainer(h);
    for (let i = 1; c && i < c.size; i++) {
        const it = c.getItem(i);
        if (it && (item ? it.typeId === M + item : SAP.has(it.typeId)))
            return i;
    }
    return -1;
}
function tickPlant(h, j) {
    if (j.count >= j.n)
        return done(h, `ปลูกต้นไม้เสร็จแล้ว §e${j.count}§r ต้น!`, 3);
    const slot = saplingSlot(h, j.item);
    if (slot < 0)
        return done(h, j.count ? `ปลูกไป §e${j.count}§r ต้น ต้นกล้าหมดแล้ว` : "ผมไม่มีต้นกล้าเลย ส่ง§eต้นกล้า§rให้ผมก่อนนะ (ตัดไม้แล้วเปิด \"เก็บต้นกล้า\" ในตั้งค่า ผมจะเก็บมาเองด้วย)");
    while (j.todo.length && !treeSpot(h.dimension, j.todo[0]))
        j.todo.shift();
    if (!j.todo.length)
        return done(h, j.count ? `ปลูกไป §e${j.count}§r ต้น แถวนี้ไม่มีที่ว่างเหลือแล้ว` : "แถวนี้ไม่มีดินว่างให้ปลูกต้นไม้เลย ไปที่โล่งๆ ที่เป็นหญ้าแล้วสั่งใหม่นะ");
    const p = j.todo[0];
    if (!near(h, j, p, 2.6))
        return;
    if (j.wait > system.currentTick)
        return;
    j.todo.shift();
    const c = getContainer(h);
    const it = c.getItem(slot);
    try {
        h.dimension.getBlock(p).setType(it.typeId);
        h.dimension.playSound("dig.grass", center(p), { volume: 0.8 });
    }
    catch {
        return;
    }
    if (it.amount > 1) {
        it.amount--;
        c.setItem(slot, it);
    }
    else
        c.setItem(slot, undefined);
    j.count++;
    act(h, "plant");
    j.wait = system.currentTick + 16;
}
export function tickWreck(h) {
    const j = rt(h).wreck;
    setAi(h, "work");
    if (!j) {
        setModeProp(h, "stay"); // the game was restarted meanwhile
        return;
    }
    if (!j.todo) {
        j.find ??= j.kind === "planttree" ? findTreeSpots(h, j) : j.kind === "breakblocks" ? findBlocks(h, j) : findBuilding(h, j);
        for (let i = 0; i < 900; i++)
            if (j.find.next().done) {
                j.todo ??= [];
                break;
            }
        if (!j.todo)
            return;
        j.find = undefined;
        j.total = j.kind === "planttree" ? j.n : j.todo.length;
        if (j.kind === "planttree")
            return;
        if (!j.todo.length)
            return done(h, j.kind === "wreck" ? "ไม่เจอสิ่งก่อสร้างให้รื้อครับ มองไปที่บ้านหรือสิ่งก่อสร้างที่จะให้รื้อแล้วสั่งใหม่นะ" : "แถวนี้ไม่มีบล็อกแบบนั้นให้ทุบเลยครับ (มองไปที่บล็อกแล้วสั่ง \"ทุบบล็อกนี้\" ก็ได้)");
        if (j.kind === "wreck")
            tell(h, `เริ่มรื้อแล้วนะ ทั้งหมด §e${j.total}§r บล็อก (หีบกับของในหีบผมไม่แตะนะ) §7สั่ง "หยุด" ได้ตลอด`);
    }
    if (j.kind === "planttree")
        return tickPlant(h, j);
    if (!j.todo.length) {
        if (j.kind === "wreck" && j.own)
            h.setDynamicProperty("h:lastBuilt", undefined);
        return done(h, j.kind === "wreck" ? `รื้อเสร็จแล้ว! §e${j.count}§r บล็อก ของที่ได้อยู่ในกระเป๋าผมนะ` : `ทุบเสร็จแล้ว §e${j.count}§r บล็อก!`, 5);
    }
    j.budget = Math.min(8, (j.budget ?? 0) + 0.5 * workMult(h));
    while (j.budget >= 1 && j.todo.length) {
        const p = j.todo[0];
        const b = safeBlock(h.dimension, p);
        const wet = b && (b.isLiquid || b.typeId === M + "bubble_column");
        if (!b || (!wet && !breakable(b))) {
            j.todo.shift();
            continue;
        }
        if (!near(h, j, p))
            return;
        j.todo.shift();
        j.budget--;
        breakOne(h, b, wet, j);
        j.count++;
    }
    setWorking(h, true, "mine");
}
function* findBuilding(h, j) {
    if (j.last || !j.seed || !built(safeBlock(h.dimension, j.seed), new Map()))
        yield* findLast(h, j);
    if (!j.todo?.length) {
        j.todo = undefined;
        yield* findLooked(h, j);
    }
}
function breakOne(h, b, wet, j) {
    const p = b.location;
    const dim = h.dimension;
    try {
        if (!wet) {
            const tool = getTool(h);
            const drops = computeDrops(b, tool, { ...breakPlan(b.typeId, tool), canHarvest: true });
            // what was in a furnace or hopper falls out by itself; the block goes into the bag
            const keepJunk = getSettings(h).keepJunk;
            for (const it of drops.items)
                if (keepJunk || !j.bagFull)
                    if (!storeOrDrop(h, it, center(p)))
                        j.bagFull = true;
        }
        const id = b.typeId;
        b.setType(M + "air");
        if (j.count % 3 === 0) {
            dim.playSound(/glass/.test(id) ? "random.glass" : /(planks|log|wood|fence|stairs|door)/.test(id) ? "dig.wood" : "dig.stone", center(p), { volume: 0.6 });
            dim.spawnParticle("minecraft:basic_crit_particle", center(p));
        }
    }
    catch {
        /* that one stays */
    }
}
