// The building core shared by the designs that came from the Java edition in 3.0 (redstone machines, secret house, bank,
// skyscraper, windmill, ship, designer houses). It speaks the Java generators' words (Ctx, St, Ex, Base ...) on top of
// house_common.js, and turns Java block ids into Bedrock ones. Pure functions, no Minecraft imports.
import { M, WOOD_IDS, clamp, dim, door, ironDoor, bed, gableRoof, hipRoof, finalize, woodSet, variantOf } from "./house_common.js";
import { furnishRoom, rolesFor } from "./interior.js";
export { M };

export const idiv = (a, b) => Math.trunc(a / b);
export const fdiv = (a, b) => Math.floor(a / b);
export const fmod = (a, b) => ((a % b) + b) % b;
export const sizeOr = (o, def) => (o.size == null ? def : o.size);
export const on = (b) => b === true;
export const notOff = (b) => b !== false;

export class JList extends Array {
    static get [Symbol.species]() { return Array; }
    constructor(from) { super(); if (from && typeof from !== "number") for (const x of from) this.push(x); }
    add(x) { this.push(x); return true; }
    addLast(x) { this.push(x); }
    removeFirst() { return this.shift(); }
    remove(x) { const i = this.indexOf(x); if (i >= 0) this.splice(i, 1); }
    get(i) { return this[i]; }
    size() { return this.length; }
    isEmpty() { return this.length === 0; }
    contains(x) { return this.includes(x); }
}
export class JSet extends Set { contains(x) { return this.has(x); } }
export class JMap extends Map {
    put(k, v) { this.set(k, v); }
    containsKey(k) { return this.has(k); }
    getOrDefault(k, d) { return this.has(k) ? this.get(k) : d; }
    computeIfAbsent(k, fn) { if (!this.has(k)) this.set(k, fn(k)); return this.get(k); }
}
/** Small seeded generator: the same variant always gives the same house. */
export class Rng {
    constructor(seed) { this.s = (Math.floor(seed) % 4294967296) >>> 0; for (let i = 0; i < 4; i++) this.next(); }
    next() {
        this.s = (this.s + 0x6d2b79f5) >>> 0;
        let t = this.s;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
    nextInt(n) { return Math.floor(this.next() * n); }
    nextBoolean() { return this.next() < 0.5; }
}

// ------------------------------------------------------------------ Java ids that are called something else here
const IDS = {
    bricks: "brick_block", red_bed: "bed", repeater: "unpowered_repeater", comparator: "unpowered_comparator", note_block: "noteblock",
    sugar_cane: "reeds", magma_block: "magma", oak_wall_sign: "wall_sign", redstone_wall_torch: "redstone_torch", slime_block: "slime",
    flowering_azalea_leaves: "azalea_leaves_flowered", cobblestone_stairs: "stone_stairs", end_stone_bricks: "end_bricks", snow_block: "snow",
    sea_lantern: "sea_lantern", potted_fern: "flower_pot", smooth_red_sandstone_stairs: "smooth_red_sandstone_stairs", nether_bricks: "nether_brick",
    waxed_cut_copper: "waxed_cut_copper", stonecutter: "stonecutter_block", red_mushroom: "red_mushroom", iron_trapdoor: "iron_trapdoor",
    terracotta: "hardened_clay", stone_slab: "normal_stone_slab", oak_door: "wooden_door", oak_trapdoor: "trapdoor", stripped_warped_stem: "stripped_warped_stem",
};
export function bid(id) {
    const n = id.startsWith(M) ? id.slice(10) : id;
    return M + (IDS[n] ?? n);
}

/** The item that places a block, where it isn't the block itself (only matters when the player asks it to use real blocks). */
const ITEMS = {
    redstone_wire: "redstone", reeds: "sugar_cane", pumpkin_stem: "pumpkin_seeds", melon_stem: "melon_seeds", wheat: "wheat_seeds", carrots: "carrot", potatoes: "potato",
    farmland: "dirt", water: "water_bucket", lava: "lava_bucket", unpowered_repeater: "repeater", unpowered_comparator: "comparator", wall_sign: "oak_sign", flower_pot: "flower_pot",
};
// ------------------------------------------------------------------ block states
const OPP = { px: "nx", nx: "px", pz: "nz", nz: "pz", up: "down", down: "up" };
export const St = {
    f: (f) => ({ f }),
    fh: (f, half) => ({ f, half }),
    half: (half) => ({ half }),
    axis: (axis) => ({ axis }),
    hanging: (hanging) => ({ hanging }),
    persistent: () => ({ persistent: true }),
    door: (f, upper) => ({ f, upper, hinge: false }),
    bed: (f, head) => ({ f, head }),
    note: (note) => ({ note }),
    /** a repeater / comparator that sends its signal toward `out` (f = the side its input comes from, as in the Java edition) */
    repeater: (out, delay) => ({ f: OPP[out], delay }),
    comparator: (out, sub) => ({ f: OPP[out], sub: !!sub }),
};
class ExB {
    withOpt(v) { this.opt = v; return this; }
    withDep(x, y, z) { this.dep = [x, y, z]; return this; }
    withTag(t) { this.tag = t; return this; }
    withItem(i) { this.item = i === null ? null : bid(i); return this; }
}
export const Ex = {
    item: (i) => new ExB().withItem(i),
    noItemDep: (x, y, z) => new ExB().withItem(null).withDep(x, y, z),
    opt: () => new ExB().withOpt(true),
};

// ------------------------------------------------------------------ the block map
const key = (x, y, z) => `${x},${y},${z}`;
export class Ctx {
    constructor() {
        this.map = new Map();
        this.raw = (x, y, z, id, ph, st, extra) => this.put(x, y, z, id, ph, st, extra);
        this.hasFn = (x, y, z) => this.has(x, y, z);
    }
    put(x, y, z, id, ph = 1, st, ex) {
        const e = { x, y, z, id: bid(id), ph: ph ?? 1, st: st ?? undefined };
        if (ex) {
            if (ex.item !== undefined) e.item = ex.item;
            if (ex.dep) e.dep = ex.dep;
            if (ex.opt !== undefined) e.opt = ex.opt;
            if (ex.tag) e.tag = ex.tag;
        }
        if (e.item === undefined && ITEMS[e.id.slice(10)])
            e.item = M + ITEMS[e.id.slice(10)];
        this.map.set(key(x, y, z), e);
    }
    has(x, y, z) { return this.map.has(key(x, y, z)); }
    del(x, y, z) { this.map.delete(key(x, y, z)); }
}
export class Cell { constructor(x, y, z) { this.x = x; this.y = y; this.z = z; } }
/** count of an item in one slot of the container at x y z once the build is done, with a name when given */
export class Stock { constructor(x, y, z, slot, item, count, name) { Object.assign(this, { x, y, z, slot, item, count, name }); } }
/** a creature standing at x y z once the build is done */
export class Spawn { constructor(x, y, z, type, name) { Object.assign(this, { x, y, z, type, name }); } }

class BaseB {
    door(x) { this.doorX = x; return this; }
    fill(id) { this.fillBlock = bid(id); return this; }
    cells(c) { this.clearCells = c; return this; }
    under() { this.underground = true; return this; }
}
export const Base = { of: () => new BaseB() };

export class Wood {
    constructor(w) {
        Object.assign(this, woodSet(w));
        this.trapdoor = w === "oak" ? M + "trapdoor" : M + w + "_trapdoor";
        if (w === "crimson" || w === "warped") this.leaves = M + (w === "crimson" ? "nether_wart_block" : "warped_wart_block");
        if (w === "bamboo") this.leaves = M + "jungle_leaves";
    }
}
class Room {
    constructor(y, x0, x1, z0, z1, reserved, roles, beds, carpet, wood) { Object.assign(this, { y, x0, x1, z0, z1, reserved, roles, beds, carpet, wood }); }
}
export const Gen = {
    clamp, variantOf, key, Room, Base,
    dim: (v, def, lo = 5, hi = 41) => dim(v == null ? undefined : v, def, lo, hi),
    woodId: (w) => WOOD_IDS[w] ?? "oak",
    k2: (x, z) => `${x},${z}`,
    keys: (...ks) => new JSet(ks),
    rolesFor: (floors, f) => { const r = rolesFor(floors, f); return { roles: r.roles, beds: r.beds }; },
    door: (c, wd, x, y, z, f) => door(c.raw, wd, x, y, z, f),
    ironDoor: (c, x, y, z, f) => ironDoor(c.raw, x, y, z, f),
    bed: (c, hx, y, hz, toHead) => bed(c.raw, hx, y, hz, toHead),
    gableRoof: (c, W, D, y, stairs, full, wall) => gableRoof(c.raw, W, D, y, stairs, full, wall),
    hipRoof: (c, x0, x1, z0, z1, y, stairs, full) => hipRoof(c.raw, x0, x1, z0, z1, y, stairs, full),
    furnishRoom: (r, c) => furnishRoom(r, (x, y, z, id, ph, st, ex) => { if (id) c.put(x, y, z, id, ph, st, ex); }, c.hasFn),
    finalize: (c, W, D, base) => finalize(c.map, W, D, { ...base }),
    Area: class { constructor(x0, x1, z0, z1) { Object.assign(this, { x0, x1, z0, z1 }); } },
};
