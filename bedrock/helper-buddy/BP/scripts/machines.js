// The buildings that came with 3.0: redstone machines, secret houses, bank, skyscraper, ship ... : their names, their
// looks, and what to tell the player when one is done. Pure functions, no Minecraft imports.
import { CROPS, FRUITS, SONGS, generateRedstone, songOf } from "./house_redstone.js";
import * as Secret from "./house_secret.js";
import * as City from "./house_city.js";
import { THEMES, pickFamily, pickVariant } from "./house_design.js";
import { fmod } from "./gen_core.js";
import { variantOf } from "./house_common.js";

/** Redstone machines: [id, Thai name]. Every one of them is run on a real server before it ships (selftest_machines.js). */
export const MACHINES = [
    ["autodoor", "ประตูอัตโนมัติ (แผ่นเหยียบ)"], ["lamp", "ไฟพื้นเปิดปิด (สวิตช์)"], ["smelter", "เตาเผาอัตโนมัติ"], ["supersmelter", "ซูเปอร์สเมลเตอร์ (เตาหลายเตา)"],
    ["sorter", "เครื่องคัดแยกของ"], ["cobblegen", "เครื่องปั๊มหิน"], ["music", "เครื่องเล่นเพลงโน้ตบล็อก"], ["canefarm", "ฟาร์มอ้อยอัตโนมัติ"],
    ["bamboofarm", "ฟาร์มไผ่อัตโนมัติ"], ["cactusfarm", "ฟาร์มกระบองเพชร"], ["fruitfarm", "ฟาร์มฟักทอง/แตงโม"], ["cropfarm", "ฟาร์มผักกดปุ่ม"],
    ["honeyfarm", "ฟาร์มรวงผึ้ง"], ["chickencooker", "เครื่องอบไก่อัตโนมัติ"], ["tradinghall", "ห้องค้าขายชาวบ้าน"], ["mobfarm", "ฟาร์มม็อบ/XP"],
    ["ironfarm", "ฟาร์มเหล็ก"], ["flyingmachine", "เครื่องบินสไลม์"],
];
export const BUILDINGS = [
    ["secrethouse", "บ้านลับ (ห้องลับหลังชั้นหนังสือ)"], ["basement", "บ้านมีเบสเมนต์"], ["storage", "บ้านเก็บของ"], ["bank", "ธนาคาร"],
    ["skyscraper", "ตึกระฟ้า (มีลิฟต์น้ำ)"], ["elevator", "ลิฟต์น้ำ"], ["windmill", "กังหันลม"], ["ship", "เรือใบ/เรือโจรสลัด"],
];
/** Machines that do not work on Bedrock (tested): the helper says so instead of building one that stands still. */
export const NOT_HERE = {
    flyingmachine: "เครื่องบินสไลม์แบบของ Java บินใน Bedrock ไม่ได้ครับ (ลูกสูบทำงานคนละแบบ ผมลองแล้วมันขยับทีเดียวแล้วหยุด) ลองเครื่องอื่นดูไหม เช่น เครื่องเล่นเพลง หรือเครื่องคัดแยกของ",
};
const MACHINE_IDS = new Set(MACHINES.map((m) => m[0]));
const NEW3 = [...BUILDINGS, ...MACHINES];
export const TYPES3 = NEW3.filter(([id]) => !NOT_HERE[id]).map(([id, th]) => ({ id, th }));
export const isMachineType = (id) => MACHINE_IDS.has(id);
export const isNew3 = (id) => MACHINE_IDS.has(id) || Secret.isSecretType(id) || City.isCityType(id);
export const generateNew3 = (o) => (MACHINE_IDS.has(o.type) ? generateRedstone(o) : Secret.isSecretType(o.type) ? Secret.generateSecret(o) : City.generateCity(o));
export function variantName3(o) {
    const v = variantOf(o);
    const vs = Secret.VARIANTS.get(o.type) ?? City.VARIANTS.get(o.type);
    if (vs)
        return vs[fmod(v, vs.length)][0];
    if (o.type === "music")
        return songOf(o).th;
    if (o.type === "fruitfarm")
        return FRUITS[fmod(v, FRUITS.length)][0];
    if (o.type === "cropfarm" && typeof o.variant === "number")
        return CROPS[Math.max(0, Math.min(2, o.variant))][1];
    return undefined;
}
export function variantCount3(type) {
    return (Secret.VARIANTS.get(type) ?? City.VARIANTS.get(type) ?? (type === "music" ? SONGS : type === "fruitfarm" ? FRUITS : [0])).length;
}
/** Types whose number of floors matters (the others don't mention floors). */
export const HAS_FLOORS = new Set(["standard", "underground", "tower", "castle", "mansion", "hotel", "hospital", "school", "library", "prison", "box", "desert", "safehouse", "skyscraper", "elevator"]);

const rnd = (n) => Math.floor(Math.random() * n);
const RECENT = new Map();
/** A look not used lately: all of them come round before one comes back. */
function pickLook(type, looks) {
    const rec = RECENT.get(type) ?? [];
    const fresh = [];
    for (let i = 0; i < looks; i++)
        if (!rec.includes(i))
            fresh.push(i);
    const v = fresh.length ? fresh[rnd(fresh.length)] : rnd(looks);
    RECENT.set(type, [...rec.filter((x) => x !== v), v].slice(-Math.max(1, looks - 1)));
    return v + looks * rnd(1000);
}
/** Settles what the player left open, so no two houses look the same. `looks`: how many looks a type has. */
export function settleLook(o0, looks) {
    const o = { ...o0 };
    const std = (o.type ?? "standard") === "standard";
    const tall = std && ((o.floors ?? 1) > 3 || (o.people ?? 0) > 2);
    if (std) {
        if (o.style === undefined)
            o.style = tall || rnd(10) < 8 ? 4 : rnd(4);
        // a style word ("modern") is a family of looks: the classic house or a designer theme of that kind
        if (o.style >= 0 && o.style <= 3 && (o.variant === undefined && !o.exactStyle || tall)) {
            const pick = pickFamily(o.style, tall, rnd);
            if (pick >= 0) {
                o.style = 4;
                o.variant = pick;
            }
        }
        if (o.style === 4)
            o.variant = pickVariant(o.variant, rnd);
    }
    if (typeof o.variant !== "number" && o.type !== "cropfarm")
        o.variant = looks > 1 ? pickLook(o.type, looks) : rnd(1000);
    return o;
}
export const themeCount = THEMES.length;

/** What a player has to know to use the finished machine. */
export const USAGE = {
    autodoor: "เดินเหยียบแผ่นหน้าประตูได้เลย ประตูจะเปิดเองแล้วปิดตามหลัง ม็อบก็เหยียบได้นะ ระวังด้วย",
    lamp: "กดคันโยกเพื่อเปิด/ปิดไฟทั้งพื้น",
    smelter: "ใส่ของที่จะเผาในหีบบน ใส่ถ่านในหีบข้าง ของที่สุกแล้วจะไหลลงหีบล่างเอง",
    supersmelter: "ใส่ของที่จะเผากับถ่านในหีบด้านบน ฮอปเปอร์จะแบ่งเข้าทุกเตา ของที่สุกไหลรวมลงหีบข้างล่าง",
    music: "กดปุ่มเพื่อเล่นเพลง กดซ้ำได้หลังเพลงจบ",
    canefarm: "พออ้อยสูงถึงตา observer ลูกสูบจะตัดให้เอง แล้วอ้อยไหลลงหีบ ต้องอยู่ใกล้ๆ ฟาร์มพืชถึงจะโตนะ",
    bamboofarm: "พอไผ่สูงถึงตา observer ลูกสูบจะตัดเหนือปล้องแรก ไผ่ร่วงลงฮอปเปอร์ไปหีบท้ายแถว เอาไปเผาแทนถ่านได้ด้วย",
    cactusfarm: "พอกระบองเพชรสูงถึงตา observer ลูกสูบจะดันปล้องที่สองให้หัก แล้วไหลไปหีบท้ายแถว บางชิ้นโดนหนามหายไปบ้างเป็นปกติ",
    fruitfarm: "พอลูกโตหน้า observer ลูกสูบจะทุบให้เอง แล้วไหลลงหีบ",
    cropfarm: "ผักโตแล้วกดปุ่มทีนึง น้ำจะพัดผักลงหีบ กดอีกทีเพื่อเก็บน้ำ แล้วปลูกใหม่ได้เลย",
    chickencooker: "มีไก่ 3 ตัวบนฮอปเปอร์แล้ว ไข่จะถูกยิงเข้าห้องอบ ลูกไก่ที่โตแล้วจะโดนลาวากลายเป็นไก่สุกลงหีบ อยู่ใกล้ๆ ไก่ถึงจะออกไข่นะ",
    tradinghall: "ชาวบ้านเข้าห้องครบแล้ว แต่ละคนจะเลือกอาชีพตามบล็อกงานข้างหน้า รอแป๊บนึงแล้วค้าขายข้ามบล็อกงานได้เลย อยากได้อาชีพ/ของใหม่ก็ทุบบล็อกงานแล้ววางใหม่ก่อนค้าขายครั้งแรก",
    honeyfarm: "ปล่อยผึ้งไว้รังละ 2 ตัวแล้ว พอรังเต็ม กรรไกรในดิสเพนเซอร์จะตัดรวงผึ้งลงหีบเอง (บางชิ้นหล่นอยู่รอบๆ รัง เดินไปเก็บได้) กรรไกรพังแล้วเติมใหม่ในดิสเพนเซอร์นะ",
    sorter: "ใส่ของในหีบบนสุดได้เลย ตัวกรองแต่ละช่องจะจำของชนิดแรกที่ผ่านมา แล้วคัดลงถังข้างล่าง (17 ชิ้นแรกของแต่ละชนิดค้างไว้เป็นตัวจำ) ของที่ไม่มีช่องรับไปหีบท้ายแถว อย่าเอาไม้ \"ตัวกั้น\" ออกนะ",
    mobfarm: "ฟาร์มม็อบต้องมืดสนิท ม็อบเกิดชั้นบน ตกลงมาเหลือเลือดนิดเดียว ตีผ่านช่องข้างล่างได้ XP ของดรอปลงหีบ ต้องยืนห่างชั้นบนอย่างน้อย 24 บล็อก ม็อบถึงจะเกิด",
    cobblegen: "ขุดหินตรงช่องได้เรื่อยๆ เดี๋ยวก้อนใหม่ก็มาเอง",
    ironfarm: "ฟาร์มเหล็กเริ่มทำงานเมื่อชาวบ้านจับคู่เตียงกับบล็อกงานครบ อยู่ใกล้ๆ ฟาร์มนะ อย่าทุบเตียงหรือบล็อกงาน",
    secrethouse: "ดึงคันโยกแล้วชั้นหนังสือจะเลื่อนเปิดทางเข้าห้องลับ ดึงกลับเพื่อปิด อย่าบอกใครล่ะ",
    elevator: "เข้าช่องฟองอากาศที่พุ่งขึ้นเพื่อขึ้น เข้าอีกช่องเพื่อลง",
    skyscraper: "ในตึกมีลิฟต์น้ำ: ช่องนึงพาขึ้น อีกช่องพาลง",
};
