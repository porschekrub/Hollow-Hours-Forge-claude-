// The automatic test of what is new in 3.0 around the helper itself: its moves, clothes, moods, tricks, planting, tearing
// down, and a machine built from start to end by the helper.   /scriptevent helper:test life
import { ItemStack, system } from "@minecraft/server";
import { act } from "./anim.js";
import { MOVES } from "./anim_data.js";
import { makeHouseJob, placePlan, startJob } from "./builder.js";
import { getSkin } from "./looks.js";
import { feelings, gift, saveFeelings, startTrick } from "./mood.js";
import { getMode, getName, rt, setModeProp } from "./state.js";
import { storageAdd } from "./storage.js";
import { tellOwner } from "./util.js";
import { handleTalk } from "./talk.js";

import { THEMES } from "./house_design.js";
import { BUILDINGS, MACHINES, NOT_HERE } from "./machines.js";
import { HEARD, setTone, setVoice, toneOf, voiceSettings } from "./voice.js";
import { FORMS, MENUS, buildMenu, houseDesignMenu, settingsMenu } from "./ui.js";

/** Opens every new menu on the real server and taps through it, up to "start building?" (a wrong value makes the game throw). */
export async function menus(p, h, log) {
    let seen = 0;
    const go = async (name, fn, ...path) => {
        const left = [...path];
        FORMS.answer = () => {
            seen++;
            const a = left.shift();
            return a === undefined ? { canceled: true } : Array.isArray(a) ? { canceled: false, formValues: a } : { canceled: false, selection: a };
        };
        try {
            await fn(p, h);
        }
        catch (e) {
            throw new Error(`menu ${name} ${JSON.stringify(path)}: ${e} ${String(e?.stack).split("\n")[0]}`);
        }
        finally {
            FORMS.answer = undefined;
        }
        need(!left.length || name === "types", `menu ${name} ${JSON.stringify(path)}: ${left.length} taps left over`);
        await wait(1);
    };
    await go("main", MENUS.main);
    await go("settings", settingsMenu);
    await go("design", houseDesignMenu);
    await go("build", buildMenu, 0);
    for (let i = 0; i < THEMES.length; i++)
        await go("themes", buildMenu, 1, i, [i % 3, 1 + (i % 4), i % 2 ? 4 : 0, i % 2 === 0]);
    for (const [k, list] of [[2, BUILDINGS], [3, MACHINES.filter((m) => !NOT_HERE[m[0]])]])
        for (let i = 0; i < list.length; i++)
            await go("types", buildMenu, k, i, [2, 4, 4]);
    await go("more", MENUS.more, 1, 1);
    await go("character", MENUS.character, [3, 2, 1, true]);
    await wait(2);
    need(getSkin(h) === 3 && feelings(h).sulk === 1 && feelings(h).pranks === true, "the character menu saves nothing");
    // the voice window: English, half as loud, the small voice
    await go("voice", MENUS.voice, [50, 1, 2]);
    need(voiceSettings(p).volume === 50 && voiceSettings(p).lang === 1 && toneOf(h) === 2, "the voice menu saves nothing " + JSON.stringify(voiceSettings(p)));
    await wait(5);
    need(HEARD.id === "helper.voice.en.voice_test", "the voice menu plays " + HEARD.id);
    log(`menus: ${seen} windows opened`);
}

/** The voice: the right recording for what it says, one at a time, and silent when it is turned off. */
export async function voice(p, h, log) {
    const said = async (text, id) => {
        await wait(8);
        const n = HEARD.count;
        await handleTalk(p, h, text);
        await wait(3);
        need(HEARD.count === n + 1 && HEARD.id === "helper.voice." + id, `"${text}" plays ${HEARD.count - n} x ${HEARD.id}, not ${id} ${HEARD.why ?? ""}`);
    };
    const f = feelings(h);
    f.sulk = 0;
    f.mood = 20;
    f.trait = "cheerful";
    saveFeelings(h);
    setVoice(p, 100, 0);
    setTone(h, 0);
    await said("พูดไทย", "th.voice_test");
    await said("ตามมา", "th.follow");
    await said("ใส่ชุดนินจา", "th.outfit07");
    await said("เพชรอยู่ที่ไหน", "th.kb_diamond");
    await said("speak english", "en.voice_test");
    await said("รอตรงนั้น", "en.stay");
    await said("พูดไทย", "th.voice_test");
    // two sentences in one go: the second waits for the first
    await wait(8);
    let n = HEARD.count;
    tellOwner(p, getName(h), "สร้างปราสาทเสร็จแล้ว!");
    tellOwner(p, getName(h), "เข้าช่องฟองอากาศที่พุ่งขึ้นเพื่อขึ้น");
    await wait(3);
    need(HEARD.count === n + 1 && HEARD.id === "helper.voice.th.built27", "first of two: " + HEARD.id);
    await wait(140);
    need(HEARD.count === n + 2 && HEARD.id === "helper.voice.th.use_elevator", "second of two: " + HEARD.id);
    // quieter, off, on
    await handleTalk(p, h, "เบาเสียงหน่อย");
    need(voiceSettings(p).volume === 70, "volume " + voiceSettings(p).volume);
    await handleTalk(p, h, "ปิดเสียง");
    await wait(8);
    n = HEARD.count;
    await handleTalk(p, h, "ตามมา");
    await wait(3);
    need(voiceSettings(p).volume === 0 && HEARD.count === n, "it talks although the voice is off");
    await handleTalk(p, h, "เปิดเสียง");
    await wait(3);
    need(voiceSettings(p).volume === 100 && HEARD.count === n + 1, "the voice does not come back");
    need(!HEARD.errors, `${HEARD.errors} errors: ${HEARD.why}`);
    log(`voice: ${HEARD.count} recordings played`);
}

const wait = (t) => new Promise((r) => system.runTimeout(r, t));
const need = (c, why) => { if (!c) throw new Error(why); };
const M = "minecraft:";
const count = (dim, a, b, id) => { let n = 0; for (let x = a.x; x <= b.x; x++) for (let y = a.y; y <= b.y; y++) for (let z = a.z; z <= b.z; z++) if (dim.getBlock({ x, y, z })?.typeId === M + id) n++; return n; };
export async function life(p, h, log) {
    const dim = p.dimension;
    const at = { x: Math.floor(p.location.x), y: Math.floor(p.location.y), z: Math.floor(p.location.z) };
    // a slime killed before this leaves small ones behind, and the helper would get up to fight them
    for (const e of dim.getEntities({ families: ["monster"] }))
        e.remove();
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
    need(h.getProperty("helper:sit") === true && getMode(h) === "stay", `sit: ${h.getProperty("helper:sit")} ${getMode(h)} mobs: ${dim.getEntities({ location: h.location, maxDistance: 20, families: ["monster"] }).map((e) => e.typeId).join(",")}`);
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
        await wait(90);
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
    need(getMode(h) !== "build" && got.join() === "4,8,4,4,2", "built " + got);
    h.setDynamicProperty("h:speed", 0);
}
import { BlockVolume as Vol } from "@minecraft/server";
