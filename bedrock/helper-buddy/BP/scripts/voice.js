// The helper's voice (3.1). An add-on can only play sounds that are in its own resource pack, so every line was recorded
// beforehand (bedrock/helper-buddy/voice) and this file finds the recording that belongs to a chat message. It needs no
// internet and no key. Numbers and item names stay in the chat; the voice says the rest of the sentence.
// Everybody chooses their own loudness and language; the tone belongs to the helper, so two helpers don't sound alike.
import { system } from "@minecraft/server";
import { NAME_LINES, VOICE_LINES } from "./voice_data.js";
import { ownedHelpers } from "./registry.js";
import { getName } from "./state.js";
import { dist, onTell } from "./util.js";

export const LANGS = [["th", "ไทย"], ["en", "อังกฤษ (English)"]];
/** Played a little higher or lower: 0 = one of the others, by the helper's own number. */
export const TONES = [["ตามตัวผู้ช่วย (แต่ละตัวไม่เหมือนกัน)", 0], ["ปกติ", 1], ["เล็กน่ารัก", 1.14], ["ทุ้ม", 0.9]];
const OWN_TONES = [1, 1.07, 0.95, 1.13, 0.91, 1.03];
const LINES = VOICE_LINES.map(([id, pat, th, en]) => ({ id, re: new RegExp("^(?:" + pat + ")"), ticks: { th, en } }));
const BY_ID = new Map(LINES.map((l) => [l.id, l]));
for (const [id, th, en] of Object.values(NAME_LINES))
    BY_ID.set(id, { id, ticks: { th, en } });

/** The recording for a chat message, or undefined when there is none (long lists, the player's own words). */
export function lineFor(msg, name) {
    const t = msg.replace(/§./g, "").replace(/\s+/g, " ").trim();
    const l = LINES.find((x) => x.re.test(t));
    // it introduces itself by name when it still has one of the names it was born with
    if (l && (l.id === "greet" || l.id === "who") && Object.hasOwn(NAME_LINES, name))
        return BY_ID.get(NAME_LINES[name][0]);
    return l;
}

// ------------------------------------------------------------------ what a player chose (saved with the player)
const num = (v, def, lo, hi) => (typeof v === "number" ? Math.max(lo, Math.min(hi, v)) : def);
export function voiceSettings(p) {
    return { volume: num(p.getDynamicProperty("helper:voiceVol"), 100, 0, 100), lang: num(p.getDynamicProperty("helper:voiceLang"), 0, 0, LANGS.length - 1) };
}
export function setVoice(p, volume, lang) {
    if (volume !== undefined)
        p.setDynamicProperty("helper:voiceVol", Math.round(num(volume, 100, 0, 100)));
    if (lang !== undefined)
        p.setDynamicProperty("helper:voiceLang", lang);
    // the new voice is heard at once, not after the sentence that is still playing
    hush(p);
}
export const toneOf = (h) => num(h.getDynamicProperty("h:tone"), 0, 0, TONES.length - 1);
export function setTone(h, n) {
    h.setDynamicProperty("h:tone", n);
}
function pitchOf(h) {
    const t = toneOf(h);
    if (t)
        return TONES[t][1];
    let n = 0;
    for (const c of String(h.id))
        n = (n * 31 + c.charCodeAt(0)) % 9973;
    return OWN_TONES[n % OWN_TONES.length];
}

// ------------------------------------------------------------------ playing
// One voice per helper: what it says in one go is played in a row; something new cuts off what is still playing.
const speaking = new Map();
/** For the automatic test: what was played last. */
export const HEARD = { id: undefined, count: 0, errors: 0 };
const soundId = (lang, id) => `helper.voice.${lang}.${id}`;
function stop(p, id) {
    try {
        p.runCommand(`stopsound @s ${id}`);
    }
    catch {
        /* the player is gone */
    }
}
/** Stops what this player's helpers are saying. */
export function hush(p) {
    for (const [k, s] of speaking)
        if (s.player === p.id) {
            s.run++;
            if (s.playing)
                stop(p, s.playing);
            speaking.delete(k);
        }
}
function next(p, h, s, run) {
    if (s.run !== run)
        return;
    const l = s.queue.shift();
    s.playing = undefined;
    if (!l || !p.isValid)
        return;
    const v = voiceSettings(p);
    if (v.volume <= 0)
        return;
    const lang = LANGS[v.lang][0];
    const id = soundId(lang, l.id);
    let pitch = 1;
    try {
        const o = { volume: v.volume / 100, pitch: 1 };
        if (h.isValid) {
            pitch = o.pitch = pitchOf(h);
            // close by: from where it stands. Far away (the command book): softer, as if over a radio
            if (h.dimension.id === p.dimension.id && dist(h.location, p.location) < 14)
                o.location = { x: h.location.x, y: h.location.y + 1, z: h.location.z };
            else
                o.volume *= 0.6;
        }
        p.playSound(id, o);
        s.playing = id;
        HEARD.id = id;
        HEARD.count++;
    }
    catch (e) {
        HEARD.errors++;
        HEARD.why = String(e);
    }
    system.runTimeout(() => next(p, h, s, run), Math.ceil(l.ticks[lang] / pitch) + 4);
}
/** Says a chat message aloud, when there is a recording for it. */
export function speak(p, name, msg) {
    const l = lineFor(msg, name);
    if (!l || voiceSettings(p).volume <= 0)
        return;
    const h = ownedHelpers(p).find((x) => getName(x) === name);
    if (!h)
        return;
    const now = system.currentTick;
    let s = speaking.get(h.id);
    if (!s || s.player !== p.id) {
        s = { player: p.id, queue: [], run: 0, at: -100, playing: undefined };
        speaking.set(h.id, s);
    }
    if (now - s.at <= 5 && (s.playing || s.queue.length)) {
        // part of the same answer
        if (s.queue.length < 2)
            s.queue.push(l);
        return;
    }
    if (s.playing)
        stop(p, s.playing);
    s.at = now;
    s.queue = [l];
    s.run++;
    next(p, h, s, s.run);
}
onTell((p, name, msg) => {
    try {
        speak(p, name, msg);
    }
    catch (e) {
        HEARD.errors++;
        HEARD.why = String(e);
    }
});

// ------------------------------------------------------------------ orders about the voice
/** "ปิดเสียง", "เบาเสียงหน่อย", "พูดอังกฤษ" ...: { k: "voice", ... } or undefined. */
export function voiceIn(t) {
    if (/(พูด|เสียง|ภาษา)(เป็น)?(ภาษา)?\s*(อังกฤษ|english)|speak english|english voice/.test(t))
        return { k: "voice", lang: 1 };
    if (/(พูด|เสียง|ภาษา)(เป็น)?(ภาษา)?\s*(ไทย|thai)|speak thai|thai voice/.test(t))
        return { k: "voice", lang: 0 };
    if (/((?<!เ)ปิด|ไม่เอา|ไม่ต้องมี|หยุด)\s*(เสียง|พูดออกเสียง)|ไม่ต้องพูด|หยุดพูด|เลิกพูด|เงียบ(ๆ|หน่อย|ก่อน|ได้แล้ว|ไปเลย|ซะ)|^เงียบ$|\bmute\b|voice off|turn off (your |the )?voice|(be|keep) quiet|stop talking/.test(t))
        return { k: "voice", vol: 0 };
    if (/เปิด\s*เสียง|พูดออกเสียง|พูดได้แล้ว|\bunmute\b|voice on|turn on (your |the )?voice/.test(t))
        return { k: "voice", vol: 100 };
    if (/เบา\s*เสียง|(เสียง|พูด)\s*เบา|(ลด|หรี่)\s*เสียง|\bquieter\b|voice down|speak softer/.test(t))
        return { k: "voice", step: -30 };
    if (/(เพิ่ม|เร่ง)\s*เสียง|(เสียง|พูด)\s*ดัง|\blouder\b|voice up|speak up/.test(t))
        return { k: "voice", step: 30 };
    return undefined;
}
/** Does it, and returns what to answer. */
export function cmdVoice(p, it) {
    const v = voiceSettings(p);
    if (it.lang !== undefined) {
        setVoice(p, v.volume > 0 ? undefined : 100, it.lang);
        return `ทดสอบเสียง ต่อไปผมจะพูดภาษา${it.lang ? "อังกฤษ" : "ไทย"} §7(ข้อความในแชทยังเป็นภาษาไทยนะ)`;
    }
    // turning it down never turns it off, "ปิดเสียง" does
    const to = it.vol !== undefined ? (it.vol ? v.volume || it.vol : 0) : Math.max(10, Math.min(100, v.volume + it.step));
    setVoice(p, to);
    return to ? `ทดสอบเสียง ความดังตอนนี้ §e${to}%§r` : "ปิดเสียงพูดแล้ว §7(พิมพ์ \"เปิดเสียง\" ถ้าอยากฟังอีก)";
}
