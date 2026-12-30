// The helper's feelings (3.0, the Java edition's): a character picked when it is born, a mood that kind words, gifts and
// insults move a little at a time, and how much it likes its owner. A sulking helper grumbles and now and then won't do a
// job until it is asked again nicely; orders that keep the player safe (come, follow, stay, stop ...) are never refused.
// In a good mood with nothing to do it plays harmless tricks. The only blocks it touches are cake slices.
import { system } from "@minecraft/server";
import { act, setSitting } from "./anim.js";
import { getContainer, giveToPlayer, playerContainer, storageAdd } from "./storage.js";
import { foodValue, isFullHp, isKO, setEffHp, effHp, maxHp } from "./combat.js";
import { SCARY, changeOutfit, getSkin, setSkin } from "./looks.js";
import { face, isStandable, isStuck, resetProgress, steer, stopMoving } from "./move.js";
import { getPlan } from "./plan.js";
import { getMode, getName, getOwner, rt, setAi } from "./state.js";
import { dist, distXZ, itemName, safeBlock, tellOwner } from "./util.js";

export const TRAITS = {
    // th, where its mood settles, how easily it sulks, how often it plays tricks
    cheerful: { th: "ร่าเริง", base: 30, touchy: 0.5, pranky: 0.6 }, lazy: { th: "ขี้เกียจ", base: 0, touchy: 1.2, pranky: 0.5 },
    grumpy: { th: "ขี้บ่น", base: -10, touchy: 1.4, pranky: 0.4 }, playful: { th: "ขี้แกล้ง", base: 15, touchy: 0.8, pranky: 2.0 },
    shy: { th: "ขี้อาย", base: 5, touchy: 0.9, pranky: 0.7 }, clingy: { th: "ขี้อ้อน", base: 20, touchy: 0.7, pranky: 1.2 },
};
export const SULK_NAMES = ["ไม่งอนเลย", "งอนนิดหน่อย", "งอนปกติ", "งอนง่าย"];
const SULK_MULT = [0, 0.5, 1, 1.6];
const FAVOURITES = ["cake", "cookie", "sweet_berries", "poppy", "dandelion", "sunflower", "diamond", "emerald", "gold_ingot", "amethyst_shard", "honey_bottle", "pumpkin_pie", "apple", "glow_berries", "music_disc_cat"];
const TRAIT_WORDS = [["cheerful", /(ร่าเริง|สดใส|อารมณ์ดี|ใจดี|happy|cheerful)/], ["lazy", /(ขี้เกียจ|ชิล|lazy|chill)/], ["grumpy", /(ขี้บ่น|หงุดหงิด|ปากร้าย|grumpy|cranky)/],
    ["playful", /(ขี้แกล้ง|ขี้เล่น|ซน|กวน|แสบ|playful|prank|mischiev|naughty)/], ["shy", /(ขี้อาย|เขิน|เงียบ|\bshy\b|quiet)/], ["clingy", /(อ้อน|ขี้ใจน้อย|ติดเรา|clingy|affection|cuddly|sweet)/]];
const PRAISE = /(เก่ง|เยี่ยม|สุดยอด|เจ๋ง|เทพ|ดีมาก|น่ารัก|รักนะ|รักเธอ|รักแก|ชอบแก|ชอบเธอ|ภูมิใจ|ปัง|ดีเลย|\bgood (?:job|boy|girl|work)\b|\bwell done\b|\bnice\b|\bgreat\b|\bawesome\b|\bamazing\b|\bcute\b|\blove (?:you|ya)\b|\bproud\b|\bthe best\b|\bcool\b|\bperfect\b)/i;
const THANKS = /(ขอบใจ|ขอบคุณ|แต๊งกิ้ว|\bthanks?\b|\bthank you\b|\bty\b|\bthx\b)/i;
const SORRY = /(ขอโทษ|โทษที|ขอโทด|ไม่โกรธนะ|อย่าโกรธ|อย่างอน|หายงอน|งอนทำไม|ดีกันนะ|ดีกันเถอะ|คืนดี|ง้อ|ไม่เอาน่า|โอ๋ๆ|โอ๋|ยกโทษ|\bsorry\b|\bmy bad\b|\bforgive\b|\bdon'?t be mad\b|\bdon'?t be angry\b|\bmake up\b|\bfriends\?|\bi apologi[sz]e)/i;
const PET = /(ลูบหัว|ตบหัว|ตบไหล่|กอด|หอม|จุ๊บ|เกาหัว|โอ๋|\bhug\b|\bpat\b|\bpets?\b|\bhead ?pat|\bkiss\b|\bcuddle)/i;
const INSULT = /(โง่|ควาย|ปัญญาอ่อน|ไร้ประโยชน์|ห่วย|กาก|เฮงซวย|เส็งเคร็ง|น่ารำคาญ|รำคาญ|ไปตาย|ไอ้บ้า|ไอ้งั่ง|เหี้ย|สัส|สัด|ส้นตีน|\bstupid\b|\bidiot\b|\bdumb|\buseless\b|\btrash\b|\bnoob\b|\bannoying\b|\bshut up\b|\bhate you\b|\bloser\b|\bmoron\b)/i;
const NOT = /(ไม่|อย่า|not |n't |never )/i;
const PLEASE = /(นะ(?:ๆ|นะ)|ขอร้อง|ได้โปรด|นะครับ|นะคะ|นะจ๊ะ|นะจ้ะ|น้าา|น้า|หน่อยนะ|ช่วยหน่อย|ไหว้ล่ะ|\bplease\b|\bpls\b|\bplz\b|\bpretty please\b|\bi beg)/i;
const FEELING_Q = /(รู้สึก(?:ยังไง|ไง|อย่างไร)|อารมณ์(?:เป็น)?(?:ยังไง|ไง|ดีไหม|ดีมั้ย|ไม่ดี)|งอน(?:อยู่)?(?:ไหม|มั้ย|เหรอ|หรอ|ป่ะ|ปะ)|โกรธ(?:อยู่)?(?:ไหม|มั้ย|เหรอ|หรอ|ป่ะ)|ชอบ(?:ฉัน|เรา|ผม|กู|ข้า)(?:ไหม|มั้ย|ป่ะ)|เป็นไงบ้าง|สบายดีไหม|สบายดีมั้ย|how (?:are|r) (?:you|u)(?: feeling)?|how do you feel|are you (?:mad|angry|upset|ok|okay|sad|happy)|do you like me|what'?s your mood|your mood)/i;
const REFUSELINE = {"lazy": ["ไม่อยากทำอ่ะ ขี้เกียจ... ขอพักก่อน", "เดี๋ยวก่อนนะ ยังไม่อยากลุก"], "shy": ["...ไม่ทำ ยังงอนอยู่", "ขอไม่ทำได้ไหมครับ ตอนนี้ไม่อยากคุยด้วย"], "clingy": ["ไม่ทำ! ใจร้ายกับผมก่อนนี่ ง้อก่อนสิ", "งอนแล้ว ไม่ทำให้หรอก เว้นแต่จะง้อ"], "mad": ["ไม่ทำ! ยังโกรธอยู่ ไปทำเองเลย", "ไม่ล่ะครับ ตอนนี้ไม่อยากทำอะไรให้ทั้งนั้น"], "*": ["ไม่อยากทำอ่ะ งอนอยู่", "เหอะ ตอนนี้ไม่ทำหรอก", "ไม่ทำ ขอเวลาอารมณ์ดีก่อน"]};
const MAKEUPHINT = {"*": ["(ขอโทษ ให้ของขวัญ หรือขอดีๆ อีกที อาจจะยอม)", "(ลองง้อดูสิ)", "(ขอแบบดีๆ อีกทีสิ)"]};
const GRUMBLELINE = {"lazy": ["เฮ้อ... ก็ได้ ทำก็ได้", "งานอีกแล้วเหรอ เหนื่อยนะ", "ทำให้ก็ได้ แต่ขอนอนต่อทีหลังนะ"], "grumpy": ["เออๆ ทำก็ได้ สั่งอยู่นั่นแหละ", "ทำก็ได้... บ่นก่อนนะ", "ไม่เคยถามเลยว่าผมอยากทำไหม"], "shy": ["...ก็ได้", "อืม... ไปทำให้ก็ได้"], "*": ["ก็ได้ๆ ทำก็ได้ แต่ยังงอนอยู่นะ", "ทำให้ก็ได้... เพราะขอดีๆ หรอกนะ", "เฮ้อ ไปก็ได้"]};
const MADEUPLINE = {"shy": ["...อืม หายงอนแล้วก็ได้"], "clingy": ["ฮื่อ ง้อแบบนี้ใจอ่อนเลย หายงอนแล้ว!", "รู้งี้งอนบ่อยๆ ดีกว่า อิอิ"], "grumpy": ["เหอะ... ก็ได้ ยกโทษให้ครั้งนี้"], "*": ["หายงอนแล้ว! ดีกันนะ", "ก็ได้ๆ หายงอนแล้ว", "เห็นแก่ที่ง้อหรอกนะ หายแล้ว"]};
const HURTLINE = {"shy": ["...", "ทำไมพูดงั้นอ่ะ"], "clingy": ["งอนแล้วนะ!", "ใจร้ายอ่ะ"], "grumpy": ["จำไว้เลยนะ", "เออ ด่าไป เดี๋ยวก็รู้"], "*": ["เจ็บใจนะเนี่ย", "งอนละ", "พูดงี้ไม่ช่วยแล้วนะ"]};
const HAPPYLINE = {"shy": ["ขะ...ขอบคุณครับ", "เขินนะ"], "grumpy": ["เหอะ รู้แล้วน่า", "...ก็ไม่เลว"], "clingy": ["เย้! รักเหมือนกันนะ", "อีกๆ ชมอีก"], "*": ["เย้! ดีใจจัง", "แหม พูดงี้ก็เขินดิ", "ขอบคุณครับ!"]};
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const line = (table, trait, mood) => pick(table[trait] ?? (mood !== undefined && mood < -60 && table.mad) ?? table["*"]) ?? pick(table["*"]);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// ------------------------------------------------------------------ what it feels (saved with it)
export function feelings(h) {
    const r = rt(h);
    if (r.feel)
        return r.feel;
    let f;
    try {
        f = JSON.parse(h.getDynamicProperty("h:feel"));
    }
    catch {
        /* a new helper, or one from before 3.0 */
    }
    if (!f || !TRAITS[f.trait]) {
        const trait = pick(Object.keys(TRAITS));
        f = { trait, mood: TRAITS[trait].base, bond: 50, sulk: 2, pranks: true, fav: pick(FAVOURITES) };
        h.setDynamicProperty("h:feel", JSON.stringify(f));
    }
    r.feel = f;
    return f;
}
export function saveFeelings(h) {
    h.setDynamicProperty("h:feel", JSON.stringify(feelings(h)));
}
function add(h, mood, bond) {
    const f = feelings(h);
    f.mood = clamp(f.mood + mood, -100, 100);
    f.bond = clamp(f.bond + bond, 0, 100);
    saveFeelings(h);
}
const feelName = (m) => (m >= 35 ? "อารมณ์ดี" : m >= 0 ? "ปกติ" : m >= -25 ? "เซ็งๆ" : m >= -60 ? "งอน" : "โกรธ");
export const moodText = (h) => { const f = feelings(h); return `${feelName(f.mood)} • นิสัย${TRAITS[f.trait].th}`; };
/** At most once every `ticks`. */
function cooldown(h, key, ticks) {
    const c = rt(h).moodCd ??= {};
    if (system.currentTick < (c[key] ?? 0))
        return false;
    c[key] = system.currentTick + ticks;
    return true;
}
const say = (h, p, msg) => { tellOwner(p, getName(h), msg); return true; };

// ------------------------------------------------------------------ words
const negated = (t, re) => { const m = re.exec(t); return !!m && NOT.test(t.slice(Math.max(0, m.index - 12), m.index)); };
export function hearWords(t) {
    const insult = INSULT.test(t) && !negated(t, INSULT);
    return { praise: !insult && PRAISE.test(t) && !negated(t, PRAISE), thanks: THANKS.test(t), sorry: SORRY.test(t), pet: PET.test(t), insult, please: PLEASE.test(t), asks: FEELING_Q.test(t) };
}
/** Something the owner said to it: kind words cheer it up, insults hurt. True when it answered. */
export function hear(h, p, w, speak) {
    rt(h).lastTalk = system.currentTick;
    if (!(w.praise || w.thanks || w.sorry || w.pet || w.insult))
        return false;
    const f = feelings(h);
    const t = TRAITS[f.trait];
    const before = f.mood;
    let d = 0;
    if (w.praise)
        d += f.trait === "shy" ? 16 : 12;
    if (w.thanks)
        d += 6;
    if (w.pet)
        d += f.trait === "clingy" ? 18 : f.trait === "shy" ? 6 : 10;
    if (w.sorry)
        d += before < -10 ? 22 : 4;
    if (w.insult)
        d -= Math.round(18 * t.touchy);
    add(h, d, (w.praise || w.pet ? 1 : 0) + (w.sorry ? 1 : 0) - (w.insult ? 2 : 0));
    if (!speak)
        return false;
    if (before < -25 && f.mood >= -25 && (w.sorry || w.praise || w.pet)) {
        act(h, "cheer");
        return say(h, p, line(MADEUPLINE, f.trait));
    }
    if (w.insult && cooldown(h, "hurt", 400)) {
        act(h, "sulk");
        return say(h, p, line(HURTLINE, f.trait));
    }
    if ((w.praise || w.pet) && cooldown(h, "happy", 600)) {
        act(h, Math.random() < 0.33 ? "flex" : "cheer");
        return say(h, p, line(HAPPYLINE, f.trait));
    }
    if (w.sorry && before >= -25 && cooldown(h, "sorry", 400))
        return say(h, p, "ไม่เป็นไรหรอก ไม่ได้โกรธอะไรเลย");
    return false;
}
/** How it feels, in its own words. */
export function feelingLine(h) {
    const f = feelings(h);
    const now = f.mood >= 35 ? "อารมณ์ดีสุดๆ เลยครับ" : f.mood >= 0 ? "ก็ปกติดีครับ" : f.mood >= -25 ? "เซ็งๆ นิดหน่อย" : f.mood >= -60 ? "งอนอยู่! ไม่รู้ตัวเหรอ" : "โกรธอยู่ อย่าเพิ่งมายุ่ง";
    const like = f.bond >= 75 ? "ชอบอยู่กับคุณที่สุดเลย" : f.bond >= 50 ? "อยู่กับคุณก็สนุกดี" : f.bond >= 25 ? "ก็โอเคนะ" : "ช่วงนี้ไม่ค่อยปลื้มคุณเท่าไหร่";
    act(h, f.mood >= 35 ? "cheer" : f.mood >= -25 ? "yes" : "sulk");
    return `${now} ${like}`;
}

// ------------------------------------------------------------------ orders
/** Jobs it may turn down in a bad mood; everything else (come, follow, stop, fight, food ...) is always done. */
const REFUSABLE = new Set(["house", "dig", "mine", "chop", "gather", "findFood", "cook", "planttree", "wreck", "breakblocks", "deposit"]);
const bare = (s) => s.replace(/[\s!.,?]|นะ|ครับ|ค่ะ|หน่อย|ที|please|pls/g, "").toLowerCase();
const same = (a, b) => { const x = bare(a), y = bare(b); return !!x && !!y && (x === y || x.includes(y) || y.includes(x)); };
/** An order: it might grumble or (in a bad mood) not do it. False when it won't. */
export function takesOrder(h, p, kind, text, w) {
    stopTrick(h);
    const r = rt(h);
    r.lastTalk = system.currentTick;
    const f = feelings(h);
    const now = system.currentTick;
    const ref = r.refused;
    const insisted = w.sorry || (!!ref && now - ref.at < 2400 && same(text, ref.text));
    r.refusals = (r.refusals ?? []).filter((x) => now - x < 12000);
    const t = TRAITS[f.trait];
    if (f.sulk > 0 && REFUSABLE.has(kind) && !insisted && r.refusals.length < 2) {
        let c = f.mood < -60 ? 0.5 : f.mood < -30 ? 0.3 : f.mood < -15 ? 0.1 : 0;
        if (f.trait === "lazy" && f.mood < -5)
            c += 0.06;
        c = Math.min(0.6, c * t.touchy * SULK_MULT[f.sulk]) * (w.please ? 0.4 : 1);
        if (Math.random() < c) {
            const first = !r.refusals.length;
            r.refusals.push(now);
            r.refused = { text, at: now };
            act(h, "refuse");
            say(h, p, line(REFUSELINE, f.trait, f.mood) + (first || Math.random() < 0.33 ? ` §7${pick(MAKEUPHINT["*"])}` : ""));
            return false;
        }
    }
    r.refused = undefined;
    if (f.sulk > 0) {
        let g = f.mood < -15 ? 0.6 : f.mood < 0 ? 0.3 : f.trait === "lazy" || f.trait === "grumpy" ? 0.12 : 0.03;
        if ((insisted || w.please) && f.mood < 0)
            g = Math.max(g, 0.8);
        if (REFUSABLE.has(kind) && Math.random() < g) {
            act(h, "grumble");
            say(h, p, line(GRUMBLELINE, f.trait));
        }
        else if (Math.random() < 0.33)
            act(h, "yes");
    }
    if ((insisted || w.please) && f.mood < 0)
        add(h, 6, 0); // asking nicely while it sulks softens it a bit
    return true;
}

// ------------------------------------------------------------------ gifts
const GIFTS = /(^|:)(cake|cookie|pumpkin_pie|sweet_berries|glow_berries|honey_bottle|golden_apple|diamond|emerald|gold_ingot|amethyst_shard|apple|sunflower|peony|rose_bush|lilac|dandelion|poppy|blue_orchid|allium|azure_bluet|\w+_tulip|oxeye_daisy|cornflower|lily_of_the_valley|torchflower|music_disc_\w+)$/;
/** Given something nice in the hand (one goes into its bag). True when it was taken as a gift. */
export function gift(h, p) {
    const c = playerContainer(p);
    const slot = p.selectedSlotIndex;
    const it = c?.getItem(slot);
    if (!it || !GIFTS.test(it.typeId) || isKO(h) || (foodValue(it) > 0 && !isFullHp(h)) || !cooldown(h, "gift", 100))
        return false;
    const one = it.clone();
    one.amount = 1;
    if (storageAdd(h, one) > 0)
        return false;
    if (it.amount > 1) {
        it.amount--;
        c.setItem(slot, it);
    }
    else
        c.setItem(slot, undefined);
    const f = feelings(h);
    const fav = it.typeId === "minecraft:" + f.fav;
    const wasDown = f.mood < -25;
    add(h, fav ? 40 : 20, fav ? 4 : 2);
    act(h, "gift");
    hearts(h, fav ? 6 : 3);
    const name = itemName(it.typeId);
    if (wasDown && f.mood >= -25)
        say(h, p, line(MADEUPLINE, f.trait));
    else
        say(h, p, fav ? `ห๊ะ! ${name} ของโปรดผมเลย! รักที่สุด` : `ให้ผมเหรอ? ขอบคุณครับ! ${name} สวยดี`);
    return true;
}
function hearts(h, n) {
    for (let i = 0; i < n; i++)
        try {
            h.dimension.spawnParticle("minecraft:heart_particle", { x: h.location.x + (Math.random() - 0.5) * 0.9, y: h.location.y + 1.2 + Math.random() * 0.8, z: h.location.z + (Math.random() - 0.5) * 0.9 });
        }
        catch {
            /* ignore */
        }
}

// ------------------------------------------------------------------ its character, set by words
/** "นิสัยขี้อ้อน", "ห้ามงอน", "อย่าแกล้ง" ...: { k: "trait" | "sulk" | "pranks", ... } or undefined. */
export function characterIn(t) {
    if (/(อย่า|ห้าม|เลิก|ไม่ต้อง|หยุด)(แอบ)?แกล้ง|ไม่เอา(การ)?แกล้ง|\bno (more )?(pranks|tricks)\b|stop (pranking|playing tricks|the pranks)|don'?t prank/.test(t))
        return { k: "pranks", on: false };
    if (/แกล้ง(ได้|เล่นได้|ได้เลย|ได้นะ)|(เล่น)?แกล้งกันได้|you can prank|pranks? (are )?(ok|fine|on)|prank me|play tricks/.test(t))
        return { k: "pranks", on: true };
    if (/(อย่า|ห้าม|เลิก|ไม่ต้อง)(งอน|โกรธ|เหวี่ยง)(อีก|เลย|ตลอดไป)|(ห้าม|ไม่ต้อง)งอน|\bnever sulk|no sulking|always obey/.test(t))
        return { k: "sulk", n: 0 };
    if (/งอน(น้อย|นิดหน่อย|น้อยๆ|น้อยลง)|sulk (less|a little)/.test(t))
        return { k: "sulk", n: 1 };
    if (/งอน(ได้|ง่าย|เยอะ|บ่อย|ปกติ|ตามปกติ)|เอาแต่ใจได้|sulk (more|easily|normally)|you can sulk|be moody/.test(t))
        return { k: "sulk", n: /ง่าย|เยอะ|บ่อย|more|easily/.test(t) ? 3 : 2 };
    const m = /(?:นิสัย|บุคลิก|personality|character)\s*(?:แบบ|เป็น|ให้เป็น|ให้|=|:|is|to)?\s*(.*)$/.exec(t) ??
        /^(?:เป็น|ทำตัว|ทำตัวให้|be)\s*(?:คน|a |an )?((?:ร่าเริง|ขี้เกียจ|ขี้บ่น|ขี้แกล้ง|ขี้อาย|ขี้อ้อน|ขี้เล่น|ซน|cheerful|lazy|grumpy|playful|shy|clingy).*)$/.exec(t);
    if (!m)
        return undefined;
    if (/^(สุ่ม|random|any|อะไรก็ได้)/.test(m[1]))
        return { k: "trait", id: pick(Object.keys(TRAITS)) };
    const w = TRAIT_WORDS.find((x) => x[1].test(m[1]));
    return w ? { k: "trait", id: w[0] } : { k: "trait" };
}
export function setCharacter(h, p, it) {
    const f = feelings(h);
    if (it.k === "pranks") {
        f.pranks = it.on;
        say(h, p, it.on ? "ได้เลย! ระวังหลังไว้ให้ดีนะ อิอิ" : "โอเค ไม่แกล้งแล้วครับ");
    }
    else if (it.k === "sulk") {
        f.sulk = it.n;
        say(h, p, `ตกลง ต่อไปผมจะ${SULK_NAMES[it.n]}`);
    }
    else if (it.id) {
        f.trait = it.id;
        f.mood = Math.max(f.mood, TRAITS[it.id].base);
        say(h, p, `ได้ครับ ต่อไปผมจะเป็นคน${TRAITS[it.id].th}`);
        act(h, "yes");
    }
    else
        say(h, p, `ตอนนี้ผมเป็นคน${TRAITS[f.trait].th}ครับ เปลี่ยนได้ เช่น "นิสัยขี้อ้อน" (มี: ${Object.values(TRAITS).map((x) => x.th).join(" ")})`);
    saveFeelings(h);
}

// ------------------------------------------------------------------ tricks
export function stopTrick(h) {
    const r = rt(h);
    if (!r.trick)
        return;
    r.trick = undefined;
    r.tiptoe = false;
    setSitting(h, false);
    stopMoving(h);
}
/** Starts a trick: 0 hide, 1 spook, 2 cake, 3 snack, 4 beg, 5 new clothes. True if it could. */
export function startTrick(h, o, which) {
    const r = rt(h);
    const f = feelings(h);
    if (which === 0) {
        const v = o.getViewDirection();
        const l = Math.hypot(v.x, v.z) || 1;
        for (let d = 10; d >= 5; d--) {
            const s = Math.random() < 0.5 ? 3 : -3;
            const x = Math.floor(o.location.x - (v.x / l) * d + (v.z / l) * s), z = Math.floor(o.location.z - (v.z / l) * d - (v.x / l) * s);
            for (const dy of [0, 1, -1, 2, -2, 3, -3]) {
                const y = Math.floor(o.location.y + 0.01) + dy;
                if (isStandable(h, x, y, z)) {
                    r.trick = { k: "hide", at: { x: x + 0.5, y, z: z + 0.5 }, step: 0, until: system.currentTick + 1800 };
                    resetProgress(h);
                    return true;
                }
            }
        }
        return false;
    }
    if (which === 1) {
        r.trick = { k: "spook", step: 0, until: system.currentTick + 600 };
        r.tiptoe = true;
        resetProgress(h);
        return true;
    }
    if (which === 2) {
        const c = findCake(h);
        if (!c)
            return startTrick(h, o, 3);
        r.trick = { k: "cake", at: { x: c.x + 0.5, y: c.y, z: c.z + 0.5 }, cake: c, until: system.currentTick + 600 };
        resetProgress(h);
        return true;
    }
    if (which === 3) {
        const c = playerContainer(o);
        if (r.pinched || !c || dist(o.location, h.location) > 6)
            return false;
        for (let i = 0; i < c.size; i++) {
            const it = c.getItem(i);
            if (!it || i === o.selectedSlotIndex || foodValue(it) <= 0 || /golden|enchanted|stew|soup|chorus|honey/.test(it.typeId))
                continue;
            const one = it.clone();
            one.amount = 1;
            if (it.amount > 1) {
                it.amount--;
                c.setItem(i, it);
            }
            else
                c.setItem(i, undefined);
            r.pinched = { item: one, at: system.currentTick + 800 + Math.floor(Math.random() * 800) };
            try {
                o.playSound("random.pop", { volume: 0.5, pitch: 1.6 });
            }
            catch {
                /* ignore */
            }
            return say(h, o, `(แอบหยิบ ${itemName(one.typeId)} ไปชิ้นนึง) ...ไม่ได้ทำอะไรนะ`);
        }
        return false;
    }
    if (which === 4) {
        const n = itemName("minecraft:" + f.fav);
        act(h, "beg");
        return say(h, o, pick([`ขอ ${n} หน่อยได้ไหม นะๆๆ (ถือไว้แล้วกดที่ตัวผมเลย)`, `อยากได้ ${n} จัง... ใครใจดีให้หน่อย`]));
    }
    return say(h, o, `เปลี่ยนชุดใหม่เป็น${changeOutfit(h, "next")} สวยไหม?`);
}
function findCake(h) {
    const at = h.location;
    let best, bd = 1e9;
    for (let x = -10; x <= 10; x++)
        for (let z = -10; z <= 10; z++)
            for (let y = -2; y <= 2; y++) {
                const p = { x: Math.floor(at.x) + x, y: Math.floor(at.y + 0.5) + y, z: Math.floor(at.z) + z };
                const d = x * x + y * y + z * z;
                if (d < bd && safeBlock(h.dimension, p)?.typeId === "minecraft:cake") {
                    bd = d;
                    best = p;
                }
            }
    return best;
}
function boo(h, o, found) {
    const r = rt(h);
    r.tiptoe = false;
    setSitting(h, false);
    if (getSkin(h) !== SCARY) {
        h.setDynamicProperty("h:skinWas", getSkin(h));
        setSkin(h, SCARY);
        r.scaryUntil = system.currentTick + 60;
    }
    try {
        h.applyImpulse({ x: 0, y: 0.35, z: 0 });
        face(h, { x: o.location.x, y: o.location.y + 1.6, z: o.location.z });
        h.dimension.playSound("mob.zombie.say", h.location, { volume: 1.2, pitch: 0.6 });
        h.dimension.playSound("mob.endermen.stare", h.location, { volume: 0.6, pitch: 1.4 });
        for (let i = 0; i < 8; i++)
            h.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: h.location.x + (Math.random() - 0.5) * 0.8, y: h.location.y + 1 + Math.random() * 0.5, z: h.location.z + (Math.random() - 0.5) * 0.8 });
    }
    catch {
        /* ignore */
    }
    act(h, "boo");
    say(h, o, pick(found ? ["แฮ่!!! ตกใจมั้ย 555", "เจอแล้วเหรอ? แฮ่!!!"] : ["บู้!!! 555 หน้าเหวอเลย", "ข้างหลังนะ!!! ล้อเล่น 555"]));
    add(h, 5, 0);
    r.trick = undefined;
}
function calmFace(h) {
    const r = rt(h);
    if (getSkin(h) !== SCARY || (r.scaryUntil && system.currentTick < r.scaryUntil))
        return;
    r.scaryUntil = undefined;
    const was = h.getDynamicProperty("h:skinWas");
    setSkin(h, typeof was === "number" && was !== SCARY ? was : 0);
}
function tickTrick(h, o) {
    const r = rt(h);
    const k = r.trick;
    const now = system.currentTick;
    setAi(h, "work");
    const walk = (to, near) => {
        const res = steer(h, to, near);
        return res.status === "moving" && !isStuck(h, distXZ(h.location, to), 60);
    };
    if (k.k === "hide") {
        if (k.step === 0) {
            if (walk(k.at, 0.8))
                return;
            stopMoving(h);
            k.step = 1;
            setSitting(h, true);
        }
        if (dist(o.location, h.location) < 3.5)
            return boo(h, o, true);
        if (now >= k.until) {
            stopTrick(h);
            act(h, "sulk");
            say(h, o, "ไม่มาหาผมเลยอ่ะ แอบตั้งนาน เบื่อละ");
        }
        return;
    }
    if (k.k === "spook") {
        const v = o.getViewDirection();
        const l = Math.hypot(v.x, v.z) || 1;
        const behind = { x: o.location.x - (v.x / l) * 1.6, y: o.location.y, z: o.location.z - (v.z / l) * 1.6 };
        if (now < k.until && dist(h.location, o.location) > 2.2 && walk(behind, 0.9))
            return;
        if (dist(h.location, o.location) > 6)
            return stopTrick(h);
        return boo(h, o, false);
    }
    // the cake
    if (now < k.until && distXZ(h.location, k.at) > 1.9 && walk(k.at, 1.5))
        return;
    stopTrick(h);
    if (dist(h.location, k.at) > 3)
        return;
    face(h, k.at);
    const f = feelings(h);
    const want = 1 + Math.floor(Math.random() * (f.mood < 10 || f.trait === "lazy" ? 4 : 2));
    let ate = 0;
    for (; ate < want; ate++) {
        const b = safeBlock(h.dimension, k.cake);
        if (b?.typeId !== "minecraft:cake")
            break;
        const n = b.permutation.getState("bite_counter");
        if (n < 6)
            b.setPermutation(b.permutation.withState("bite_counter", n + 1));
        else
            b.setType("minecraft:air");
        h.dimension.playSound("random.eat", h.location, { volume: 0.8 });
    }
    if (!ate)
        return;
    setEffHp(h, Math.min(maxHp(h), effHp(h) + ate));
    add(h, 4 * ate, 0);
    act(h, ate >= 3 ? "laugh" : "eat");
    say(h, o, ate >= 3 ? "(ปากเลอะครีม) ...เค้กอะไร? ไม่เห็นมีเลย" : "ขอชิมเค้กนิดนึงนะ อร่อยมาก อิอิ");
}
function giveBack(h, o) {
    const r = rt(h);
    const it = r.pinched.item;
    r.pinched = undefined;
    const f = feelings(h);
    if (!o) {
        storageAdd(h, it);
        return;
    }
    if (f.mood < 0 || (f.trait === "lazy" && Math.random() < 0.5) || Math.random() < 0.25) {
        act(h, "eat");
        h.dimension.playSound("random.eat", h.location, { volume: 0.8 });
        say(h, o, `กิน ${itemName(it.typeId)} ที่หยิบมาไปแล้ว อร่อยดี ขอบใจนะ 555`);
        return;
    }
    giveToPlayer(o, it);
    say(h, o, `เอ้า คืนให้ ${itemName(it.typeId)} แอบหยิบไปเมื่อกี้ ล้อเล่นน่า`);
}
/** Every tick. True while a trick needs its body. */
export function tickMood(h, tick, busy) {
    const r = rt(h);
    const now = system.currentTick;
    if (tick % 20 === 7)
        calmFace(h);
    const o = getOwner(h);
    if (r.pinched && now >= r.pinched.at)
        giveBack(h, o);
    const mode = getMode(h);
    const free = (mode === "follow" || mode === "stay") && !busy && !getPlan(h) && !isKO(h);
    if (tick % 1200 === 611)
        minute(h, o, mode, free);
    if (!r.trick)
        return false;
    if (!o || o.dimension.id !== h.dimension.id || !free || mode !== r.trickMode) {
        stopTrick(h);
        return false;
    }
    tickTrick(h, o);
    return !!r.trick;
}
function minute(h, o, mode, free) {
    const f = feelings(h);
    const t = TRAITS[f.trait];
    const r = rt(h);
    const home = clamp(t.base + Math.trunc((f.bond - 50) / 3), -40, 70);
    f.mood = f.mood < home ? Math.min(home, f.mood + 4) : Math.max(home, f.mood - 3);
    if (o) {
        const near = o.dimension.id === h.dimension.id && dist(o.location, h.location) < 24;
        r.lastTalk ??= system.currentTick;
        if (near && system.currentTick - r.lastTalk > 24000) {
            if (f.trait === "clingy") {
                f.mood = clamp(f.mood - 3, -100, 100);
                if (cooldown(h, "lonely", 18000))
                    say(h, o, pick(["เหงาอ่ะ คุยกับผมหน่อยสิ", "ไม่สนใจผมเลยนะ งอนแล้ว"]));
            }
        }
        else if (near && Math.random() < 0.2)
            f.bond = Math.min(100, f.bond + 1);
        const working = mode !== "follow" && mode !== "stay" && mode !== "goto";
        if (working && near && f.mood < -10 && f.sulk > 0 && Math.random() < 0.33 && cooldown(h, "work", 4800))
            say(h, o, pick(["งานเยอะจังวะวันนี้", "มือจะหักแล้วเนี่ย", "ไม่มีใครเห็นค่าเลย...", f.trait === "lazy" ? "อยากนอนนน" : "เมื่อไหร่จะเสร็จเนี่ย"]));
        // a trick, now and then
        if (free && near && f.pranks && f.mood >= -10 && Math.random() < 0.12 * t.pranky * (f.mood > 40 ? 1.4 : 1) && cooldown(h, "trick", 7200)) {
            const hp = o.getComponent("minecraft:health");
            if (!hp || hp.currentValue > 10) {
                r.trickMode = mode;
                startTrick(h, o, Math.floor(Math.random() * 6));
            }
        }
    }
    saveFeelings(h);
}
