// How the helper moves its body (3.0, the Java edition's 95 animations). A move has several variants and the pick avoids
// the ones played last; idle, walk and run change style every so often; while it stands around it now and then fidgets.
// The numbers behind the names come from anim_data.js; the resource pack plays them (see tools/make_helper_rp.py).
import { system } from "@minecraft/server";
import { MOVES } from "./anim_data.js";
import { getMode, getOwner, rt } from "./state.js";

/** Kind of action -> its variants. */
export const ACTIONS = {
    hello: ["hello_jump", "hello_bow", "hello_salute", "hello_spin", "wave_both"], wave: ["wave", "wave_both", "wave_tiny"],
    cheer: ["cheer", "cheer_pump", "cheer_clap", "cheer_flip", "cheer_dance"], swing: ["swing", "swing_side", "swing_big"],
    place: ["place", "place_left", "place_crouch"], attack: ["attack", "attack_upper", "attack_spin"], shoot: ["shoot"], eat: ["eat", "eat_nom"],
    jump: ["jump_tuck", "jump_star"], hurt: ["hurt_a", "hurt_b"], refuse: ["refuse_cross", "refuse_hand", "no_shake"], grumble: ["grumble", "tap_foot"],
    sulk: ["sulk_turn", "sulk_pout"], gift: ["gift_hug", "gift_spin", "cheer_clap"], laugh: ["laugh_belly", "laugh_point", "giggle"],
    think: ["think", "scratch_head"], yes: ["yes_nod", "yes_thumbs", "salute_quick"], no: ["no_shake", "refuse_hand"], point: ["point"], beckon: ["beckon"],
    boo: ["boo"], scared: ["scared"], bow: ["bow", "hello_bow"], beg: ["beg"], craft: ["craft"], fish: ["fish_cast"], plant: ["plant", "place_crouch"],
    spin: ["spin", "gift_spin"], dance: ["cheer_dance", "air_guitar", "moonwalk"], tease: ["raspberry", "come_at_me", "peekaboo", "laugh_point"], flex: ["flex"],
};
/** Little things it does on its own while it stands around. */
const FIDGETS = ["stretch", "yawn", "scratch_head", "look_around", "check_backpack", "shrug", "kick_pebble", "sneeze", "antenna_wiggle", "spin", "flex", "air_guitar",
    "juggle", "peekaboo", "yoga", "salute_quick", "tap_foot", "moonwalk", "raspberry", "think", "cheer_dance"];
/** What a job looks like while it goes on (these play over and over). */
const WORK = {
    mine: ["mine_a_loop", "mine_b_loop"], chop: ["chop_a_loop", "chop_b_loop"], dig: ["dig_a_loop", "dig_b_loop"], build: ["place_loop", "place_left_loop", "place_crouch_loop"],
    plant: ["plant_loop"], craft: ["craft_loop"], eat: ["eat_loop", "eat_nom_loop"], work: ["work_loop"],
};
const rnd = (n) => Math.floor(Math.random() * n);

function st(h) {
    const r = rt(h);
    return r.anim ??= { sent: undefined, until: 0, value: 0, work: undefined, workOff: 0, workValue: 0, workSwap: 0, styleAt: 0, style: undefined, fidgetAt: system.currentTick + 100, recent: [], recentFidgets: [] };
}
function setProp(h, name, v) {
    try {
        h.setProperty(name, v);
    }
    catch {
        /* not loaded */
    }
}
/** Picks from `options`, skipping the last ones played; never the very last one when there is a choice. */
function pick(options, recent, keep) {
    let c = options.filter((o) => !recent.includes(o));
    if (!c.length)
        c = options.filter((o) => o !== recent[0]);
    const got = (c.length ? c : options)[rnd((c.length ? c : options).length)];
    const i = recent.indexOf(got);
    if (i >= 0)
        recent.splice(i, 1);
    recent.unshift(got);
    recent.length = Math.min(recent.length, keep);
    return got;
}
function play(h, name) {
    const m = MOVES[name];
    if (!m)
        return;
    const a = st(h);
    // the same move twice in a row needs a moment of nothing in between to start again
    a.value = m[0];
    a.until = system.currentTick + m[1];
    if (a.sent === m[0]) {
        setProp(h, "helper:act", 0);
        a.sent = 0;
        a.until += 2;
        return;
    }
    setProp(h, "helper:act", m[0]);
    a.sent = m[0];
}
/** Plays an action ("cheer", "wave", "attack" ...): one of its variants. */
export function act(h, kind) {
    try {
        const v = ACTIONS[kind];
        if (!v || !h.isValid || h.getProperty("helper:ko") === true)
            return;
        const a = st(h);
        const now = system.currentTick;
        // the same kind again before the last one is over would cut it off with a jump: let it finish
        if (a.kind === kind && now < a.until && now - a.at < 10)
            return;
        a.kind = kind;
        a.at = now;
        play(h, pick(v, a.recent, 3));
    }
    catch {
        /* cosmetic only */
    }
}
/** Starts or ends the look of a job (called for every block, so an end only counts when no new block follows soon). */
export function workLook(h, on, kind = "work") {
    const a = st(h);
    if (on) {
        if (a.work !== kind)
            a.workSwap = 0;
        a.work = kind;
        a.workOff = 0;
    }
    else if (a.work && !a.workOff)
        a.workOff = system.currentTick + 7;
}
export function setSitting(h, on) {
    const r = rt(h);
    if (r.sitting === on)
        return;
    r.sitting = on;
    setProp(h, "helper:sit", on);
}
/** Keeps the body going: called every tick. */
export function tickAnim(h, tick) {
    const a = st(h);
    const now = system.currentTick;
    if (a.workOff && now >= a.workOff) {
        a.work = undefined;
        a.workOff = 0;
    }
    let want = 0;
    if (now < a.until)
        want = a.value;
    else if (a.work) {
        if (now >= a.workSwap) {
            a.workValue = MOVES[pick(WORK[a.work] ?? WORK.work, a.recentWork ??= [], 1)][0];
            a.workSwap = now + 60 + rnd(60);
        }
        want = a.workValue;
    }
    if (want !== a.sent) {
        setProp(h, "helper:act", want);
        a.sent = want;
    }
    if (tick % 10 !== 3)
        return;
    if (now >= a.styleAt) {
        a.idle = rnd(5);
        a.walk = rnd(3);
        a.run = rnd(3);
        a.sit = rnd(2);
        a.styleAt = now + 240 + rnd(360);
    }
    const mode = getMode(h);
    const resting = mode === "follow" || mode === "stay";
    let sneak = false;
    if (mode === "follow")
        sneak = getOwner(h)?.isSneaking === true;
    const style = a.idle + 5 * (sneak || rt(h).tiptoe ? 3 : a.walk) + 20 * a.run + 60 * a.sit;
    if (style !== a.style) {
        setProp(h, "helper:style", style);
        a.style = style;
    }
    let still = resting && !a.work && now >= a.until && !rt(h).sitting && !rt(h).trick;
    if (still) {
        const v = h.getVelocity();
        still = Math.abs(v.x) + Math.abs(v.z) < 0.03;
    }
    if (!still)
        a.fidgetAt = Math.max(a.fidgetAt, now + 60);
    else if (now >= a.fidgetAt) {
        play(h, pick(FIDGETS, a.recentFidgets, 5));
        a.fidgetAt = now + 120 + rnd(200);
    }
}
