// The automatic test of what is new in 3.0 around the helper itself: its moves, clothes, moods, tricks, planting, tearing
// down, and a machine built from start to end by the helper.   /scriptevent helper:test life
import { ItemStack, system } from "@minecraft/server";
import { act } from "./anim.js";
import { MOVES } from "./anim_data.js";
import { makeHouseJob, placePlan, startJob } from "./builder.js";
import { getSkin } from "./looks.js";
import { feelings, gift, saveFeelings, startTrick } from "./mood.js";
import { getMode, rt, setModeProp } from "./state.js";
import { storageAdd } from "./storage.js";
import { handleTalk } from "./talk.js";

const wait = (t) => new Promise((r) => system.runTimeout(r, t));
const need = (c, why) => { if (!c) throw new Error(why); };
const M = "minecraft:";
const count = (dim, a, b, id) => { let n = 0; for (let x = a.x; x <= b.x; x++) for (let y = a.y; y <= b.y; y++) for (let z = a.z; z <= b.z; z++) if (dim.getBlock({ x, y, z })?.typeId === M + id) n++; return n; };
export async function life(p, h, log) {
    const dim = p.dimension;
    const at = { x: Math.floor(p.location.x), y: Math.floor(p.location.y), z: Math.floor(p.location.z) };
    // moves: the number for the resource pack goes up and comes back to nothing
    setModeProp(h, "stay");
    await wait(5);
    act(h, "cheer");
    await wait(2);
    const v = h.getProperty("helper:act");
    need(v > 0 && Object.values(MOVES).some((m) => m[0] === v), "act " + v);
    await wait(80);
    // clothes and character by words
    const f = feelings(h);
    f.sulk = 0;
    f.pranks = false;
    f.mood = 20;
    saveFeelings(h);
    await handleTalk(p, h, "ใส่ชุดนินจา");
    await wait(2);
    need(getSkin(h) === 7, "outfit " + getSkin(h));
    await handleTalk(p, h, "โง่จัง");
    need(f.mood < 20, "an insult does nothing: " + f.mood);
    const low = f.mood;
    await handleTalk(p, h, "ขอโทษนะ เก่งมากเลย");
    need(f.mood > low, "kind words do nothing");
    await handleTalk(p, h, "นิสัยขี้อ้อน");
    need(f.trait === "clingy", "trait " + f.trait);
    p.getComponent("minecraft:inventory").container.setItem(p.selectedSlotIndex, new ItemStack(M + "diamond", 2));
    const m0 = f.mood;
    need(gift(h, p) && f.mood > m0 && p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex).amount === 1, "gift");
    p.getComponent("minecraft:inventory").container.setItem(p.selectedSlotIndex, undefined);
    // sitting
    await handleTalk(p, h, "นั่ง");
    await wait(5);
    need(h.getProperty("helper:sit") === true && getMode(h) === "stay", "sit");
    await handleTalk(p, h, "ตามมา");
    await wait(5);
    need(h.getProperty("helper:sit") === false, "stand up");
    log("life: moves, clothes, moods, gift, sitting ok");
    // tricks: each one starts and ends
    for (let i = 0; i < 6; i++) {
        const r = rt(h);
        r.trickMode = getMode(h);
        if (i === 2)
            dim.getBlock({ x: at.x + 3, y: at.y, z: at.z }).setType(M + "cake");
        if (i === 3) {
            dim.getBlock({ x: at.x + 3, y: at.y, z: at.z }).setType(M + "air");
            h.teleport({ x: at.x + 1.5, y: at.y, z: at.z + 1.5 });
            await wait(3);
            p.getComponent("minecraft:inventory").container.setItem(5, new ItemStack(M + "bread", 3));
        }
        const ok = startTrick(h, p, i);
        need(ok, "trick " + i + " does not start");
        for (let k = 0; k < 30 && r.trick && !(i === 0 && r.trick.step === 1); k++)
            await wait(10);
        const how = r.trick ? "still " + r.trick.k + " step " + r.trick.step : "over";
        r.trick = undefined;
        log(`life: trick ${i} started ${ok}, ${how}, face ${getSkin(h)}`);
        await wait(65);
        need(getSkin(h) !== 18, "the scary face stays on");
        if (i === 3) {
            const bread = () => p.getComponent("minecraft:inventory").container.getItem(5)?.amount;
            need(bread() === 2, "bread " + bread());
            r.pinched.at = 0;
            await wait(60);
            need(!r.pinched, "the bread is not given back");
        }
    }
    // trees
    storageAdd(h, new ItemStack(M + "birch_sapling", 3));
    await handleTalk(p, h, "ปลูกต้นเบิร์ช 3 ต้น");
    for (let i = 0; i < 60 && getMode(h) === "wreck"; i++)
        await wait(10);
    const near = [{ x: at.x - 16, y: at.y - 2, z: at.z - 16 }, { x: at.x + 16, y: at.y + 1, z: at.z + 16 }];
    const trees = count(dim, ...near, "birch_sapling");
    need(trees === 3, "planted " + trees);
    // its own last build comes down again, the chests stay
    const job = { opts: { type: "smelter", size: 1, variant: 1 }, ox: at.x + 4, oy: at.y, oz: at.z + 4, facing: "south" };
    placePlan(dim, job.opts, { x: job.ox, y: job.oy, z: job.oz }, job.facing);
    h.setDynamicProperty("h:lastBuilt", JSON.stringify({ dim: dim.id, ...job }));
    const box = [{ x: at.x + 2, y: at.y, z: at.z + 3 }, { x: at.x + 8, y: at.y + 5, z: at.z + 8 }];
    need(count(dim, ...box, "hopper") === 3, "smelter not placed " + count(dim, ...box, "hopper"));
    await handleTalk(p, h, "รื้อบ้านที่สร้าง");
    for (let i = 0; i < 60 && getMode(h) === "wreck"; i++)
        await wait(10);
    const left = ["hopper", "furnace", "polished_andesite", "lantern"].map((x) => count(dim, ...box, x));
    need(left.every((n) => n === 0) && count(dim, ...box, "chest") === 3, "left standing " + left + ", chests " + count(dim, ...box, "chest"));
    for (let y = 0; y < 5; y++)
        for (let x = 2; x < 9; x++)
            for (let z = 3; z < 9; z++)
                if (dim.getBlock({ x: at.x + x, y: at.y + y, z: at.z + z }).typeId === M + "chest")
                    dim.getBlock({ x: at.x + x, y: at.y + y, z: at.z + z }).setType(M + "air");
    // a building nobody remembers: the one closest by
    dim.fillBlocks(new Vol({ x: at.x + 5, y: at.y, z: at.z + 5 }, { x: at.x + 7, y: at.y + 3, z: at.z + 7 }), M + "stone_bricks");
    await handleTalk(p, h, "รื้อบ้านนี้");
    for (let i = 0; i < 60 && getMode(h) === "wreck"; i++)
        await wait(10);
    need(count(dim, ...box, "stone_bricks") === 0, "bricks left " + count(dim, ...box, "stone_bricks"));
    log("life: trees, tearing down ok");
    // the helper builds a machine by itself, from the words to the last block
    for (const e of dim.getEntities({ type: M + "item" }))
        e.remove();
    h.setDynamicProperty("h:speed", 3);
    const { job: j, site } = makeHouseJob(p, { type: "sorter", w: 4, size: 1, speed: 2, light: true, furniture: true });
    need(site.ok, "no room: " + site.reason);
    startJob(h, j);
    for (let i = 0; i < 80 && getMode(h) === "build"; i++)
        await wait(10);
    const sb = [{ x: at.x - 12, y: at.y, z: at.z - 12 }, { x: at.x + 12, y: at.y + 6, z: at.z + 12 }];
    const got = ["comparator", "repeater", "redstone_torch", "barrel", "chest"].map((x) => /^(comp|rep)/.test(x) ? count(dim, ...sb, "powered_" + x) + count(dim, ...sb, "unpowered_" + x) : count(dim, ...sb, x));
    need(getMode(h) !== "build" && got.join() === "5,10,4,4,2", "built " + got);
    h.setDynamicProperty("h:speed", 0);
}
import { BlockVolume as Vol } from "@minecraft/server";
