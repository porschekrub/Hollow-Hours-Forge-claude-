// The helper's outfits (18 of them, the Java edition's). The number is saved in the entity itself (helper:skin).
import { act } from "./anim.js";
export const OUTFITS = [
    ["blue", "ชุดช่างสีน้ำเงิน", /(สีน้ำเงิน|น้ำเงิน|สีฟ้า|\bblue\b)/], ["red", "ชุดช่างสีแดง", /(สีแดง|แดง|\bred\b)/], ["green", "ชุดช่างสีเขียว", /(สีเขียว|เขียว|\bgreen\b)/],
    ["purple", "ชุดช่างสีม่วง", /(สีม่วง|ม่วง|\bpurple\b|\bviolet\b)/], ["orange", "ชุดช่างสีส้ม", /(สีส้ม|ส้ม|\borange\b)/], ["black", "ชุดช่างสีดำ", /(สีดำ|ดำ|\bblack\b|\bdark\b)/],
    ["knight", "ชุดอัศวิน", /(อัศวิน|เกราะ|นักรบ|\bknight\b|\barmou?r\b|\bwarrior\b|\bpaladin\b)/], ["ninja", "ชุดนินจา", /(นินจา|\bninja\b|\bshinobi\b)/],
    ["chef", "ชุดเชฟ", /(เชฟ|พ่อครัว|แม่ครัว|กุ๊ก|\bchef\b|\bcook\b)/], ["pirate", "ชุดโจรสลัด", /(โจรสลัด|\bpirate\b)/],
    ["astronaut", "ชุดนักบินอวกาศ", /(นักบินอวกาศ|อวกาศ|\bastronaut\b|space ?suit|\bspace(man)?\b)/], ["wizard", "ชุดพ่อมด", /(พ่อมด|จอมเวท|นักเวท|เมจ|\bwizard\b|\bmage\b|\bwitch\b)/],
    ["santa", "ชุดซานต้า", /(ซานต้า|ซานตา|คริสต์มาส|คริสมาส|\bsanta\b|christmas|xmas)/], ["farmer", "ชุดชาวนา", /(ชาวนา|ชาวไร่|ชาวสวน|เกษตรกร|\bfarmer\b|overalls)/],
    ["robot", "ชุดหุ่นยนต์", /(หุ่นยนต์|โรบอท|โรบอต|\brobot\b|\bandroid\b|\bcyborg\b)/], ["miner", "ชุดคนงานเหมือง", /(คนงานเหมือง|นักขุด|ช่างเหมือง|\bminer\b|hard ?hat)/],
    ["doctor", "ชุดหมอ", /(หมอ|แพทย์|พยาบาล|\bdoctor\b|\bmedic\b|\bnurse\b)/], ["police", "ชุดตำรวจ", /(ตำรวจ|\bpolice\b|\bcop\b|\bofficer\b)/],
];
export const SCARY = 18;
const WORDS = /(เปลี่ยนชุด|เปลี่ยนเสื้อ|เปลี่ยนสกิน|เปลี่ยนลุค|ใส่ชุด|แต่งชุด|แต่งตัวเป็น|แต่งเป็น|แต่งตัว|ชุด|สกิน|คอสตูม|เครื่องแบบ|change (your )?(outfit|clothes|skin|look|costume|suit)|\boutfits?\b|\bcostumes?\b|\bskins?\b|\bwear\b|dress (up )?(as|like)|put on|\bclothes\b)/;
const find = (t, from = 0) => { for (let i = 6; i < OUTFITS.length + 6; i++) { const k = i % OUTFITS.length; if (k >= from && OUTFITS[k][2].test(t)) return k; } return -1; };
/** What a sentence says about its clothes: a number, "?" (which ones are there), "next", or undefined. */
export function outfitIn(t) {
    // "เป็นนินจาหน่อย", "be a pirate": only with the name of an outfit
    if (/^(be|become|look like|turn into) an? \w+$|^(เป็น|ลองเป็น)\S+$/.test(t) && find(t, 6) >= 0)
        return find(t, 6);
    if (!WORDS.test(t) || (t.includes("ชุดเกราะ") && /(คราฟ|ทำ|ขอ|craft|make|give)/.test(t)))
        return undefined;
    if (/(มีชุดอะไร|ชุดอะไรบ้าง|มีชุดไหน|กี่ชุด|what outfits|which outfits|list (of )?outfits|outfit list)/.test(t))
        return "?";
    const k = find(t);
    return k >= 0 ? k : "next";
}
export function getSkin(h) {
    try {
        const v = h.getProperty("helper:skin");
        return typeof v === "number" ? v : 0;
    }
    catch {
        return 0;
    }
}
export function setSkin(h, n) {
    h.setProperty("helper:skin", n);
}
/** Changes clothes ("next" = a random other one) with a spin and a puff. Returns the outfit's name. */
export function changeOutfit(h, which) {
    const was = getSkin(h);
    const n = typeof which === "number" ? which : (was + 1 + Math.floor(Math.random() * (OUTFITS.length - 1))) % OUTFITS.length;
    setSkin(h, n);
    act(h, "spin");
    try {
        for (let i = 0; i < 6; i++)
            h.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: h.location.x + (Math.random() - 0.5) * 0.8, y: h.location.y + 0.4 + Math.random(), z: h.location.z + (Math.random() - 0.5) * 0.8 });
        h.dimension.playSound("armor.equip_leather", h.location, { volume: 1 });
    }
    catch {
        /* ignore */
    }
    return OUTFITS[n][1];
}
