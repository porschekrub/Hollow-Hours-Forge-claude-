import { M, Gen, St, Ex, Base, Ctx, Cell, Stock, Spawn, Wood, fmod, fdiv, idiv, sizeOr, on, notOff, JList, JSet, JMap, Rng } from "./gen_core.js";


export const VARIANTS = new JMap();

{
    VARIANTS.put("skyscraper", [["ตึกกระจกฟ้า", "blue glass tower"], ["ตึกดำโมเดิร์น", "black modern tower"],
            ["ตึกออฟฟิศสีขาว", "white office tower"]]);
    VARIANTS.put("elevator", [["หอลิฟต์น้ำกระจก", "glass water elevator tower"], ["หอลิฟต์น้ำหิน", "stone water elevator tower"]]);
    VARIANTS.put("windmill", [["กังหันลมคลาสสิก ใบขาว", "classic windmill, white sails"], ["กังหันลมดัตช์ ใบแดง", "Dutch windmill, red sails"]]);
    VARIANTS.put("ship", [["เรือโจรสลัด ใบดำ มีปืนใหญ่", "pirate ship, black sails, cannons"], ["เรือสินค้า ใบขาว", "merchant ship, white sails"]]);
}

export function isCityType(id) {
    return id != null && VARIANTS.containsKey(id);
}

export function generateCity(o) {
    return (() => { switch (o.type) {
        case "elevator": return elevatorTower(o);
        case "windmill": return windmill(o);
        case "ship": return ship(o);
        default: return skyscraper(o);
    } })();
}

// ------------------------------------------------------------------ the water elevator
/** Where the elevator of a plan is, for the smoke test: up shaft x, down shaft x, shaft z, the floors' y. */
export class Lift { constructor(up, down, z, floors) { this.up = up; this.down = down; this.z = z; this.floors = floors; }
    top() {
        return this.floors[this.floors.length - 1] + 1;
    }
}

/**
 * Two shafts at (up, zs) and (up + 2, zs), glass around them (the back at zs + 1 only where nothing is yet), a door
 * into each on every floor (floor block at y = f, doors at f+1..f+2 in the row zs - 1).
 */
export function elevator(ctx, wd, l, glass) {
    let xu = l.up, xd = l.down, zs = l.z;
    let top = l.top(), cap = top + 2;
    for (let y = 0; y <= cap; y++)
        for (let x = xu - 1; x <= xd + 1; x++) {
            let shaft = x === xu || x === xd;
            if (!shaft) ctx.put(x, y, zs, glass, 2);
            ctx.put(x, y, zs - 1, glass, 2);
            if (!ctx.has(x, y, zs + 1)) ctx.put(x, y, zs + 1, glass, 2);
        }
    ctx.put(xu, 0, zs, M + "soul_sand", 1);
    ctx.put(xd, 0, zs, M + "magma_block", 1);
    for (const f of l.floors)
        for (const x of [xu, xd]) {
            ctx.del(x, f + 1, zs - 1);
            ctx.del(x, f + 2, zs - 1);
            Gen.door(ctx, wd, x, f + 1, zs - 1, "pz");
        }
    for (const x of [xu, xd]) {
        for (let y = 1; y <= top; y++) ctx.put(x, y, zs, M + "water", 6, null, Ex.item(null));
        ctx.del(x, top + 1, zs); // head room at the top
        ctx.put(x, cap, zs, glass, 2);
    }
}

// ------------------------------------------------------------------ skyscraper
export function liftOf(o) {
    let s = Gen.clamp(sizeOr(o, 1), 0, 2);
    if (("elevator" === o.type)) {
        let n = Gen.clamp(o.floors == null ? [3, 5, 8][s] : o.floors, 2, 12);
        let fl = new Array(n).fill(0);
        for (let i = 0; i < n; i++) fl[i] = i * 5;
        return new Lift(2, 4, 4, fl);
    }
    let W = Gen.dim(o.w, [11, 13, 15][s], 11, 21);
    let D = Gen.dim(o.d, [11, 13, 13][s], 11, 21);
    let n = Gen.clamp(o.floors == null ? [4, 6, 8][s] : o.floors, 2, 12);
    let c = idiv((W - 1), 2);
    let fl = new Array(n).fill(0);
    for (let i = 0; i < n; i++) fl[i] = i * 5;
    return new Lift(c - 1, c + 1, D - 2, fl);
}

export function skyscraper(o) {
    let v = fmod(Gen.variantOf(o), 3);
    let s = Gen.clamp(sizeOr(o, 1), 0, 2);
    let W = Gen.dim(o.w, [11, 13, 15][s], 11, 21);
    let D = Gen.dim(o.d, [11, 13, 13][s], 11, 21);
    let lift = liftOf(o);
    let N = lift.floors.length, FH = 5, c = idiv((W - 1), 2), R = N * FH;
    let frame = [M + "light_gray_concrete", M + "black_concrete", M + "white_concrete"][v];
    let glass = [M + "light_blue_stained_glass", M + "gray_stained_glass", M + "glass"][v];
    let floor = [M + "smooth_stone", M + "polished_deepslate", M + "polished_diorite"][v];
    let slab = [M + "smooth_stone_slab", M + "polished_deepslate_slab", M + "polished_diorite_slab"][v];
    let wd = new Wood(Gen.woodId(o.wood == null ? [0, 5, 2][v] : o.wood));
    let light = notOff(o.light);
    let ctx = new Ctx();
    for (let y = 0; y <= R; y++)
        for (let x = 0; x < W; x++)
            for (let z = 0; z < D; z++) {
                let ex = x === 0 || x === W - 1, ez = z === 0 || z === D - 1;
                if (y % FH === 0) {
                    ctx.put(x, y, z, ex || ez ? frame : floor, 1);
                    continue;
                }
                if (!ex && !ez) continue;
                let mullion = (ex && ez) || (ez && fmod(x - c, 4) === 2) || (ex && z % 4 === 0);
                ctx.put(x, y, z, mullion ? frame : glass, mullion ? 1 : 2);
            }
    // the roof: a low wall, a helipad, an antenna, a ladder up from the top floor
    for (let x = 0; x < W; x++)
        for (let z = 0; z < D; z++)
            if (x === 0 || z === 0 || x === W - 1 || z === D - 1) ctx.put(x, R + 1, z, slab, 2, St.half("bottom"));
    for (let z = 2; z <= 6; z++) {
        ctx.put(c - 2, R, z, M + "yellow_concrete", 1);
        ctx.put(c + 2, R, z, M + "yellow_concrete", 1);
    }
    for (let x = c - 1; x <= c + 1; x++) ctx.put(x, R, 4, M + "yellow_concrete", 1);
    for (let y = R + 1; y <= R + 3; y++) ctx.put(W - 2, y, D - 2, M + "iron_bars", 3);
    ctx.put(W - 2, R + 4, D - 2, M + "end_rod", 4, St.f("up"));
    let topF = lift.floors[N - 1];
    for (let y = topF + 1; y <= R; y++) {
        ctx.put(0, y, D - 2, frame, 1); // ladders don't hang on glass here
        ctx.put(1, y, D - 2, M + "ladder", 4, St.f("px"));
    }
    // the entrance: door, step, a canopy
    for (let y = 1; y <= 2; y++) ctx.del(c, y, 0);
    Gen.door(ctx, wd, c, 1, 0, "pz");
    ctx.put(c, 0, -1, M + "stone_brick_stairs", 1, St.fh("pz", "bottom"));
    for (let x = c - 1; x <= c + 1; x++) ctx.put(x, 3, -1, slab, 2, St.half("top"));
    elevator(ctx, wd, lift, glass);
    // floors: the lobby, then offices, flats, a top floor lounge
    let keep = Gen.keys(Gen.k2(lift.up, lift.z - 2), Gen.k2(lift.down, lift.z - 2), Gen.k2(c, lift.z - 2), Gen.k2(c, 1), Gen.k2(1, D - 2));
    for (let i = 0; i < N; i++) {
        let f = lift.floors[i];
        if (i === 0) { // lobby: a desk, plants, a carpet to the lifts
            for (let x = c - 3; x <= c + 3; x++)
                if (Math.abs(x - c) >= 2) ctx.put(x, 1, 3, M + "polished_andesite", 2);
            ctx.put(c - 2, 2, 3, M + "lantern", 4, St.hanging(false), Ex.opt());
            for (const x of [1, W - 2])
                for (const z of [1, D - 3]) ctx.put(x, 1, z, M + "potted_fern", 5, null, Ex.opt().withItem(M + "fern"));
            for (let z = 1; z <= lift.z - 2; z++) ctx.put(c, 1, z, M + "red_carpet", 5, null, Ex.opt());
            for (let x = lift.up; x <= lift.down; x++) ctx.put(x, 1, lift.z - 2, M + "red_carpet", 5, null, Ex.opt());
        } else {
            let roles = i === N - 1 ? ["enchant", "brewing", "bedroom"]
                    : i % 2 === 1 ? ["workshop", "storage", "kitchen"] : ["bedroom", "kitchen", "storage"];
            Gen.furnishRoom(new Gen.Room(f, 1, W - 2, 1, D - 2, keep, roles, (roles[0] === "bedroom") || (roles[2] === "bedroom") ? 1 : 0,
                    [M + "light_blue_carpet", M + "gray_carpet", M + "white_carpet"][v], wd), ctx);
        }
        if (light)
            for (let x = 2; x <= W - 3; x += 3)
                for (let z = 2; z <= lift.z - 3; z += 3) ctx.put(x, f + FH, z, M + "sea_lantern", 4);
    }
    return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "stone_bricks"));
}

// ------------------------------------------------------------------ elevator tower
export function elevatorTower(o) {
    let v = fmod(Gen.variantOf(o), 2);
    let lift = liftOf(o);
    let W = 7, D = 6, c = 3, N = lift.floors.length;
    let top = lift.floors[N - 1], R = top + 5;
    let wall = v === 0 ? M + "white_concrete" : M + "stone_bricks";
    let glass = v === 0 ? M + "glass" : M + "light_gray_stained_glass";
    let wd = new Wood(Gen.woodId(o.wood == null ? 1 : o.wood));
    let ctx = new Ctx();
    for (let y = 0; y <= R; y++)
        for (let x = 0; x < W; x++)
            for (let z = 0; z < D; z++) {
                let edge = x === 0 || z === 0 || x === W - 1 || z === D - 1;
                if (y % 5 === 0) ctx.put(x, y, z, edge ? wall : M + "polished_andesite", 1);
                else if (edge) {
                    let win = y % 5 === 3 && ((z === 0 && x !== c) || (x === 0 || x === W - 1) && z === 2);
                    ctx.put(x, y, z, win ? glass : wall, win ? 2 : 1);
                }
            }
    for (let x = 0; x < W; x++)
        for (let z = 0; z < D; z++)
            if (x === 0 || z === 0 || x === W - 1 || z === D - 1) ctx.put(x, R + 1, z, M + "stone_brick_wall", 3);
    for (let y = 1; y <= 2; y++) ctx.del(c, y, 0);
    Gen.door(ctx, wd, c, 1, 0, "pz");
    ctx.put(c, 0, -1, M + "stone_brick_stairs", 1, St.fh("pz", "bottom"));
    elevator(ctx, wd, lift, glass);
    // a ladder from the top floor to the roof
    for (let y = top + 1; y <= R; y++) {
        ctx.put(1, y, 0, wall, 1); // ladders don't hang on glass here
        ctx.put(1, y, 1, M + "ladder", 4, St.f("pz"));
    }
    if (notOff(o.light))
        for (const f of lift.floors) ctx.put(W - 2, f + 4, 1, M + "lantern", 4, St.hanging(true));
    return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "stone_bricks"));
}

// ------------------------------------------------------------------ windmill
export function windmill(o) {
    let v = fmod(Gen.variantOf(o), 2);
    let W = 7, D = 7, c = 3, HF = 6, H = 10, hub = 9;
    let base = v === 0 ? M + "cobblestone" : M + "brick_block";
    let upper = v === 0 ? M + "spruce_planks" : M + "dark_oak_planks";
    let post = v === 0 ? M + "spruce_log" : M + "dark_oak_log";
    let fence = v === 0 ? M + "spruce_fence" : M + "dark_oak_fence";
    let sail = v === 0 ? M + "white_wool" : M + "red_wool";
    let stairs = v === 0 ? M + "spruce_stairs" : M + "dark_oak_stairs";
    let full = v === 0 ? M + "spruce_planks" : M + "dark_oak_planks";
    let wd = new Wood(Gen.woodId(o.wood == null ? (v === 0 ? 1 : 5) : o.wood));
    let ctx = new Ctx();
    for (let x = 0; x < W; x++)
        for (let z = 0; z < D; z++) {
            let ex = x === 0 || x === W - 1, ez = z === 0 || z === D - 1;
            ctx.put(x, 0, z, ex || ez ? base : M + "oak_planks", 1);
            ctx.put(x, HF, z, ex || ez ? upper : M + "oak_planks", 1);
            for (let y = 1; y <= H; y++) {
                if (!ex && !ez || y === HF) continue;
                if (ex && ez) ctx.put(x, y, z, post, 1, St.axis("y"));
                else ctx.put(x, y, z, y < HF ? base : upper, 1);
            }
        }
    for (const y of [3, 8])
        for (const p of [[0, c], [W - 1, c], [c, D - 1]]) ctx.put(p[0], y, p[1], M + "glass_pane", 2);
    for (let x = 0; x < W; x++)
        for (let z = 0; z < D; z++) ctx.put(x, H + 1, z, full, 1);
    Gen.hipRoof(ctx, -1, W, -1, D, H + 1, stairs, full);
    for (let y = 1; y <= 2; y++) ctx.del(c, y, 0);
    Gen.door(ctx, wd, c, 1, 0, "pz");
    ctx.put(c, 0, -1, M + "cobblestone_stairs", 1, St.fh("pz", "bottom"));
    // the axle and the four sails, like a pinwheel
    ctx.put(c, hub, 0, post, 1, St.axis("z"));
    ctx.put(c, hub, -1, post, 3, St.axis("z"));
    ctx.put(c, hub, -2, post, 3, St.axis("z"));
    for (let k = 1; k <= 5; k++) {
        ctx.put(c, hub + k, -2, fence, 3); // up
        ctx.put(c + k, hub, -2, fence, 3); // right
        ctx.put(c, hub - k, -2, fence, 3); // down
        ctx.put(c - k, hub, -2, fence, 3); // left
        if (k >= 2) {
            ctx.put(c + 1, hub + k, -2, sail, 4);
            ctx.put(c + k, hub - 1, -2, sail, 4);
            ctx.put(c - 1, hub - k, -2, sail, 4);
            ctx.put(c - k, hub + 1, -2, sail, 4);
        }
    }
    // a ladder to the upper floor
    for (let y = 1; y <= HF; y++) ctx.put(W - 2, y, D - 2, M + "ladder", 4, St.f("nx"));
    let keep = Gen.keys(Gen.k2(W - 2, D - 2), Gen.k2(W - 3, D - 2), Gen.k2(c, 1));
    Gen.furnishRoom(new Gen.Room(0, 1, W - 2, 1, D - 2, keep, ["workshop", "kitchen"], 0, null, wd), ctx);
    Gen.furnishRoom(new Gen.Room(HF, 1, W - 2, 1, D - 2, keep, ["storage", "bedroom"], 1, M + "white_carpet", wd), ctx);
    // sacks of wheat outside
    ctx.put(W + 1, 0, 1, M + "hay_block", 3, St.axis("y"));
    ctx.put(W + 1, 0, 2, M + "hay_block", 3, St.axis("y"));
    ctx.put(W + 1, 1, 1, M + "hay_block", 3, St.axis("y"));
    ctx.put(W + 1, 0, 4, M + "composter", 3, null, Ex.opt());
    if (notOff(o.light)) {
        ctx.put(c, HF - 1, c, M + "lantern", 4, St.hanging(true));
        ctx.put(c, H, c, M + "lantern", 4, St.hanging(true));
    }
    return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "cobblestone"));
}

// ------------------------------------------------------------------ ship
export function ship(o) {
    let v = fmod(Gen.variantOf(o), 2);
    let s = Gen.clamp(sizeOr(o, 1), 0, 2);
    let W = 7, c = 3, D = [17, 21, 25][s];
    let hull = v === 0 ? M + "dark_oak_planks" : M + "spruce_planks";
    let trim = v === 0 ? M + "spruce_planks" : M + "oak_planks";
    let log = v === 0 ? M + "dark_oak_log" : M + "spruce_log";
    let fence = v === 0 ? M + "dark_oak_fence" : M + "spruce_fence";
    let sail = v === 0 ? M + "black_wool" : M + "white_wool";
    let deck = v === 0 ? M + "spruce_planks" : M + "oak_planks";
    let hullStairs = v === 0 ? M + "dark_oak_stairs" : M + "spruce_stairs";
    let wd = new Wood(Gen.woodId(v === 0 ? 5 : 1));
    let ctx = new Ctx();
    let bow = D - 6;
    let hw = new Array(D).fill(0);
    for (let z = 0; z < D; z++) hw[z] = z < bow ? 3 : Math.max(0, 3 - idiv((z - bow + 1), 2));
    for (let z = 0; z < D; z++) {
        let h = hw[z];
        for (let x = c - h; x <= c + h; x++) {
            let side = x === c - h || x === c + h;
            if (Math.abs(x - c) <= Math.max(0, h - 1) || h === 0) ctx.put(x, 0, z, hull, 1);
            for (let y = 1; y <= 3; y++) {
                if (side || z === 0) ctx.put(x, y, z, y === 3 ? trim : hull, 1);
                else if (y === 3) ctx.put(x, y, z, deck, 1);
            }
        }
        if (h > 0) { // the hull's curve
            ctx.put(c - h - 1, 2, z, hullStairs, 2, St.fh("px", "top"));
            ctx.put(c + h + 1, 2, z, hullStairs, 2, St.fh("nx", "top"));
        }
    }
    // the stern door and a step
    for (let y = 1; y <= 2; y++) ctx.del(c, y, 0);
    Gen.door(ctx, wd, c, 1, 0, "pz");
    ctx.put(c, 0, -1, M + "spruce_stairs", 1, St.fh("pz", "bottom"));
    // railings
    for (let z = 5; z < D; z++) {
        let h = hw[z];
        ctx.put(c - h, 4, z, fence, 3);
        if (h > 0) ctx.put(c + h, 4, z, fence, 3);
    }
    for (let z = D; z <= D + 2; z++) ctx.put(c, 4, z, log, 3, St.axis("z")); // the bowsprit
    // the captain's cabin at the stern
    for (let y = 4; y <= 6; y++)
        for (let x = 0; x < W; x++)
            for (let z = 0; z <= 4; z++)
                if (x === 0 || x === W - 1 || z === 0 || z === 4) ctx.put(x, y, z, (x === 0 || x === W - 1) && (z === 0 || z === 4) ? log : hull, 1,
                        (x === 0 || x === W - 1) && (z === 0 || z === 4) ? St.axis("y") : null);
    for (let x = 0; x < W; x++)
        for (let z = 0; z <= 4; z++) ctx.put(x, 7, z, M + "dark_oak_slab", 2, St.half("bottom"));
    for (const x of [0, W - 1]) ctx.put(x, 5, 2, M + "glass_pane", 2);
    ctx.put(c, 5, 0, M + "glass_pane", 2);
    for (let y = 4; y <= 5; y++) ctx.del(c, y, 4);
    Gen.door(ctx, wd, c, 4, 4, "nz");
    Gen.bed(ctx, 1, 4, 1, "nz");
    ctx.put(5, 4, 1, M + "chest", 5, St.f("nx"), Ex.opt());
    ctx.put(5, 4, 2, M + "cartography_table", 5, null, Ex.opt());
    ctx.put(4, 4, 1, M + "lectern", 5, St.f("pz"), Ex.opt());
    // masts and sails
    let masts = D >= 21 ? [idiv(D, 2) - 3, idiv(D, 2) + 3] : [idiv(D, 2)];
    for (let i = 0; i < masts.length; i++) {
        let m = masts[i], top = i === 0 && masts.length > 1 ? 12 : 14, lo = top - 6;
        for (let y = 1; y <= top; y++) ctx.put(c, y, m, log, 1, St.axis("y"));
        for (let x = c - 3; x <= c + 3; x++) {
            ctx.put(x, top - 1, m + 1, log, 3, St.axis("x"));
            for (let y = lo; y <= top - 2; y++) ctx.put(x, y, m + 1, sail, 4);
        }
        ctx.put(c, top + 1, m, sail, 4);
        if (i === masts.length - 1) // a ladder down into the hold
            for (let y = 1; y <= 3; y++) ctx.put(c, y, m - 1, M + "ladder", 4, St.f("nz"));
    }
    // the hold: barrels and chests along the sides, cannons
    for (let z = 2; z < bow - 1; z++) {
        if (z % 2 === 0) {
            ctx.put(1, 1, z, M + "barrel", 5, St.f("up"), Ex.opt());
            ctx.put(W - 2, 1, z, M + "chest", 5, St.f("nx"), Ex.opt());
        }
        if (v === 0 && z % 4 === 1 && z >= 5) {
            ctx.put(0, 2, z, M + "dispenser", 4, St.f("nx"), Ex.opt());
            ctx.put(W - 1, 2, z, M + "dispenser", 4, St.f("px"), Ex.opt());
        }
    }
    if (notOff(o.light)) {
        for (let z = 3; z < bow - 1; z += 4) ctx.put(c - 1, 2, z, M + "lantern", 4, St.hanging(true));
        ctx.put(c, 6, 2, M + "lantern", 4, St.hanging(true));
        ctx.put(c - 1, 5, D - 2, M + "lantern", 4, St.hanging(false));
        ctx.put(c - 1, 4, D - 2, fence, 3);
    }
    return Gen.finalize(ctx, W, D, Base.of().door(c).fill(hull));
}
