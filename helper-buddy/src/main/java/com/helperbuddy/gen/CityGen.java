package com.helperbuddy.gen;

import com.helperbuddy.gen.Gen.Base;
import com.helperbuddy.gen.Gen.Ctx;
import com.helperbuddy.gen.Gen.Ex;
import com.helperbuddy.gen.Gen.Opts;
import com.helperbuddy.gen.Gen.Plan;
import com.helperbuddy.gen.Gen.St;
import com.helperbuddy.gen.Gen.Wood;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

import static com.helperbuddy.gen.Gen.M;

/**
 * Skyscraper (glass floors and a water elevator), a water elevator tower on its own, a windmill and a sailing ship.
 *
 * The water elevator (Java): two one-block shafts full of water source blocks behind glass. Soul sand under the first
 * makes a bubble column that pushes up, a magma block under the second one that pulls down. Each floor has a door into
 * each shaft: a door holds the water back, and walking through it puts you in the column. The water stops one block
 * under the top floor's door top, so at the top you float with your head in the air and step out.
 */
public final class CityGen {
    private CityGen() {}

    public static final Map<String, String[][]> VARIANTS = new LinkedHashMap<>();

    static {
        VARIANTS.put("skyscraper", new String[][] {{"ตึกกระจกฟ้า", "blue glass tower"}, {"ตึกดำโมเดิร์น", "black modern tower"},
                {"ตึกออฟฟิศสีขาว", "white office tower"}});
        VARIANTS.put("elevator", new String[][] {{"หอลิฟต์น้ำกระจก", "glass water elevator tower"}, {"หอลิฟต์น้ำหิน", "stone water elevator tower"}});
        VARIANTS.put("windmill", new String[][] {{"กังหันลมคลาสสิก ใบขาว", "classic windmill, white sails"}, {"กังหันลมดัตช์ ใบแดง", "Dutch windmill, red sails"}});
        VARIANTS.put("ship", new String[][] {{"เรือโจรสลัด ใบดำ มีปืนใหญ่", "pirate ship, black sails, cannons"}, {"เรือสินค้า ใบขาว", "merchant ship, white sails"}});
    }

    public static boolean isCityType(String id) {
        return id != null && VARIANTS.containsKey(id);
    }

    public static Plan generate(Opts o) {
        return switch (o.type) {
            case "elevator" -> elevatorTower(o);
            case "windmill" -> windmill(o);
            case "ship" -> ship(o);
            default -> skyscraper(o);
        };
    }

    // ------------------------------------------------------------------ the water elevator
    /** Where the elevator of a plan is, for the smoke test: up shaft x, down shaft x, shaft z, the floors' y. */
    public record Lift(int up, int down, int z, int[] floors) {
        public int top() {
            return floors[floors.length - 1] + 1;
        }
    }

    /**
     * Two shafts at (up, zs) and (up + 2, zs), glass around them (the back at zs + 1 only where nothing is yet), a door
     * into each on every floor (floor block at y = f, doors at f+1..f+2 in the row zs - 1).
     */
    static void elevator(Ctx ctx, Wood wd, Lift l, String glass) {
        int xu = l.up, xd = l.down, zs = l.z;
        int top = l.top(), cap = top + 2;
        for (int y = 0; y <= cap; y++)
            for (int x = xu - 1; x <= xd + 1; x++) {
                boolean shaft = x == xu || x == xd;
                if (!shaft) ctx.put(x, y, zs, glass, 2);
                ctx.put(x, y, zs - 1, glass, 2);
                if (!ctx.has(x, y, zs + 1)) ctx.put(x, y, zs + 1, glass, 2);
            }
        ctx.put(xu, 0, zs, M + "soul_sand", 1);
        ctx.put(xd, 0, zs, M + "magma_block", 1);
        for (int f : l.floors)
            for (int x : new int[] {xu, xd}) {
                ctx.del(x, f + 1, zs - 1);
                ctx.del(x, f + 2, zs - 1);
                Gen.door(ctx, wd, x, f + 1, zs - 1, "pz");
            }
        for (int x : new int[] {xu, xd}) {
            for (int y = 1; y <= top; y++) ctx.put(x, y, zs, M + "water", 6, null, Ex.item(null));
            ctx.del(x, top + 1, zs); // head room at the top
            ctx.put(x, cap, zs, glass, 2);
        }
    }

    // ------------------------------------------------------------------ skyscraper
    public static Lift liftOf(Opts o) {
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        if ("elevator".equals(o.type)) {
            int n = Gen.clamp(o.floors == null ? new int[] {3, 5, 8}[s] : o.floors, 2, 12);
            int[] fl = new int[n];
            for (int i = 0; i < n; i++) fl[i] = i * 5;
            return new Lift(2, 4, 4, fl);
        }
        int W = Gen.dim(o.w, new int[] {11, 13, 15}[s], 11, 21);
        int D = Gen.dim(o.d, new int[] {11, 13, 13}[s], 11, 21);
        int n = Gen.clamp(o.floors == null ? new int[] {4, 6, 8}[s] : o.floors, 2, 12);
        int c = (W - 1) / 2;
        int[] fl = new int[n];
        for (int i = 0; i < n; i++) fl[i] = i * 5;
        return new Lift(c - 1, c + 1, D - 2, fl);
    }

    static Plan skyscraper(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 3);
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {11, 13, 15}[s], 11, 21);
        int D = Gen.dim(o.d, new int[] {11, 13, 13}[s], 11, 21);
        Lift lift = liftOf(o);
        int N = lift.floors.length, FH = 5, c = (W - 1) / 2, R = N * FH;
        String frame = new String[] {M + "light_gray_concrete", M + "black_concrete", M + "white_concrete"}[v];
        String glass = new String[] {M + "light_blue_stained_glass", M + "gray_stained_glass", M + "glass"}[v];
        String floor = new String[] {M + "smooth_stone", M + "polished_deepslate", M + "polished_diorite"}[v];
        String slab = new String[] {M + "smooth_stone_slab", M + "polished_deepslate_slab", M + "polished_diorite_slab"}[v];
        Wood wd = new Wood(Gen.woodId(o.wood == null ? new int[] {0, 5, 2}[v] : o.wood));
        boolean light = Opts.notOff(o.light);
        Ctx ctx = new Ctx();
        for (int y = 0; y <= R; y++)
            for (int x = 0; x < W; x++)
                for (int z = 0; z < D; z++) {
                    boolean ex = x == 0 || x == W - 1, ez = z == 0 || z == D - 1;
                    if (y % FH == 0) {
                        ctx.put(x, y, z, ex || ez ? frame : floor, 1);
                        continue;
                    }
                    if (!ex && !ez) continue;
                    boolean mullion = (ex && ez) || (ez && Math.floorMod(x - c, 4) == 2) || (ex && z % 4 == 0);
                    ctx.put(x, y, z, mullion ? frame : glass, mullion ? 1 : 2);
                }
        // the roof: a low wall, a helipad, an antenna, a ladder up from the top floor
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++)
                if (x == 0 || z == 0 || x == W - 1 || z == D - 1) ctx.put(x, R + 1, z, slab, 2, St.half("bottom"));
        for (int z = 2; z <= 6; z++) {
            ctx.put(c - 2, R, z, M + "yellow_concrete", 1);
            ctx.put(c + 2, R, z, M + "yellow_concrete", 1);
        }
        for (int x = c - 1; x <= c + 1; x++) ctx.put(x, R, 4, M + "yellow_concrete", 1);
        for (int y = R + 1; y <= R + 3; y++) ctx.put(W - 2, y, D - 2, M + "iron_bars", 3);
        ctx.put(W - 2, R + 4, D - 2, M + "end_rod", 4, St.f("up"));
        int topF = lift.floors[N - 1];
        for (int y = topF + 1; y <= R; y++) ctx.put(1, y, D - 2, M + "ladder", 4, St.f("px"));
        // the entrance: door, step, a canopy
        for (int y = 1; y <= 2; y++) ctx.del(c, y, 0);
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 0, -1, M + "stone_brick_stairs", 1, St.fh("pz", "bottom"));
        for (int x = c - 1; x <= c + 1; x++) ctx.put(x, 3, -1, slab, 2, St.half("top"));
        elevator(ctx, wd, lift, glass);
        // floors: the lobby, then offices, flats, a top floor lounge
        Set<String> keep = Gen.keys(Gen.k2(lift.up, lift.z - 2), Gen.k2(lift.down, lift.z - 2), Gen.k2(c, lift.z - 2), Gen.k2(c, 1), Gen.k2(1, D - 2));
        for (int i = 0; i < N; i++) {
            int f = lift.floors[i];
            if (i == 0) { // lobby: a desk, plants, a carpet to the lifts
                for (int x = c - 3; x <= c + 3; x++)
                    if (Math.abs(x - c) >= 2) ctx.put(x, 1, 3, M + "polished_andesite", 2);
                ctx.put(c - 2, 2, 3, M + "lantern", 4, St.hanging(false), Ex.opt());
                for (int x : new int[] {1, W - 2})
                    for (int z : new int[] {1, D - 3}) ctx.put(x, 1, z, M + "potted_fern", 5, null, Ex.opt().withItem(M + "fern"));
                for (int z = 1; z <= lift.z - 2; z++) ctx.put(c, 1, z, M + "red_carpet", 5, null, Ex.opt());
                for (int x = lift.up; x <= lift.down; x++) ctx.put(x, 1, lift.z - 2, M + "red_carpet", 5, null, Ex.opt());
            } else {
                String[] roles = i == N - 1 ? new String[] {"enchant", "brewing", "bedroom"}
                        : i % 2 == 1 ? new String[] {"workshop", "storage", "kitchen"} : new String[] {"bedroom", "kitchen", "storage"};
                Gen.furnishRoom(new Gen.Room(f, 1, W - 2, 1, D - 2, keep, roles, roles[0].equals("bedroom") || roles[2].equals("bedroom") ? 1 : 0,
                        new String[] {M + "light_blue_carpet", M + "gray_carpet", M + "white_carpet"}[v], wd), ctx);
            }
            if (light)
                for (int x = 2; x <= W - 3; x += 3)
                    for (int z = 2; z <= lift.z - 3; z += 3) ctx.put(x, f + FH, z, M + "sea_lantern", 4);
        }
        return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "stone_bricks"));
    }

    // ------------------------------------------------------------------ elevator tower
    static Plan elevatorTower(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 2);
        Lift lift = liftOf(o);
        int W = 7, D = 6, c = 3, N = lift.floors.length;
        int top = lift.floors[N - 1], R = top + 5;
        String wall = v == 0 ? M + "white_concrete" : M + "stone_bricks";
        String glass = v == 0 ? M + "glass" : M + "light_gray_stained_glass";
        Wood wd = new Wood(Gen.woodId(o.wood == null ? 1 : o.wood));
        Ctx ctx = new Ctx();
        for (int y = 0; y <= R; y++)
            for (int x = 0; x < W; x++)
                for (int z = 0; z < D; z++) {
                    boolean edge = x == 0 || z == 0 || x == W - 1 || z == D - 1;
                    if (y % 5 == 0) ctx.put(x, y, z, edge ? wall : M + "polished_andesite", 1);
                    else if (edge) {
                        boolean win = y % 5 == 3 && ((z == 0 && x != c) || (x == 0 || x == W - 1) && z == 2);
                        ctx.put(x, y, z, win ? glass : wall, win ? 2 : 1);
                    }
                }
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++)
                if (x == 0 || z == 0 || x == W - 1 || z == D - 1) ctx.put(x, R + 1, z, M + "stone_brick_wall", 3);
        for (int y = 1; y <= 2; y++) ctx.del(c, y, 0);
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 0, -1, M + "stone_brick_stairs", 1, St.fh("pz", "bottom"));
        elevator(ctx, wd, lift, glass);
        // a ladder from the top floor to the roof
        for (int y = top + 1; y <= R; y++) ctx.put(1, y, 1, M + "ladder", 4, St.f("pz"));
        if (Opts.notOff(o.light))
            for (int f : lift.floors) ctx.put(W - 2, f + 4, 1, M + "lantern", 4, St.hanging(true));
        return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "stone_bricks"));
    }

    // ------------------------------------------------------------------ windmill
    static Plan windmill(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 2);
        int W = 7, D = 7, c = 3, HF = 6, H = 10, hub = 9;
        String base = v == 0 ? M + "cobblestone" : M + "brick_block";
        String upper = v == 0 ? M + "spruce_planks" : M + "dark_oak_planks";
        String post = v == 0 ? M + "spruce_log" : M + "dark_oak_log";
        String fence = v == 0 ? M + "spruce_fence" : M + "dark_oak_fence";
        String sail = v == 0 ? M + "white_wool" : M + "red_wool";
        String stairs = v == 0 ? M + "spruce_stairs" : M + "dark_oak_stairs";
        String full = v == 0 ? M + "spruce_planks" : M + "dark_oak_planks";
        Wood wd = new Wood(Gen.woodId(o.wood == null ? (v == 0 ? 1 : 5) : o.wood));
        Ctx ctx = new Ctx();
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                boolean ex = x == 0 || x == W - 1, ez = z == 0 || z == D - 1;
                ctx.put(x, 0, z, ex || ez ? base : M + "oak_planks", 1);
                ctx.put(x, HF, z, ex || ez ? upper : M + "oak_planks", 1);
                for (int y = 1; y <= H; y++) {
                    if (!ex && !ez || y == HF) continue;
                    if (ex && ez) ctx.put(x, y, z, post, 1, St.axis("y"));
                    else ctx.put(x, y, z, y < HF ? base : upper, 1);
                }
            }
        for (int y : new int[] {3, 8})
            for (int[] p : new int[][] {{0, c}, {W - 1, c}, {c, D - 1}}) ctx.put(p[0], y, p[1], M + "glass_pane", 2);
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) ctx.put(x, H + 1, z, full, 1);
        Gen.hipRoof(ctx, -1, W, -1, D, H + 1, stairs, full);
        for (int y = 1; y <= 2; y++) ctx.del(c, y, 0);
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 0, -1, M + "cobblestone_stairs", 1, St.fh("pz", "bottom"));
        // the axle and the four sails, like a pinwheel
        ctx.put(c, hub, 0, post, 1, St.axis("z"));
        ctx.put(c, hub, -1, post, 3, St.axis("z"));
        ctx.put(c, hub, -2, post, 3, St.axis("z"));
        for (int k = 1; k <= 5; k++) {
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
        for (int y = 1; y <= HF; y++) ctx.put(W - 2, y, D - 2, M + "ladder", 4, St.f("nx"));
        Set<String> keep = Gen.keys(Gen.k2(W - 2, D - 2), Gen.k2(W - 3, D - 2), Gen.k2(c, 1));
        Gen.furnishRoom(new Gen.Room(0, 1, W - 2, 1, D - 2, keep, new String[] {"workshop", "kitchen"}, 0, null, wd), ctx);
        Gen.furnishRoom(new Gen.Room(HF, 1, W - 2, 1, D - 2, keep, new String[] {"storage", "bedroom"}, 1, M + "white_carpet", wd), ctx);
        // sacks of wheat outside
        ctx.put(W + 1, 0, 1, M + "hay_block", 3, St.axis("y"));
        ctx.put(W + 1, 0, 2, M + "hay_block", 3, St.axis("y"));
        ctx.put(W + 1, 1, 1, M + "hay_block", 3, St.axis("y"));
        ctx.put(W + 1, 0, 4, M + "composter", 3, null, Ex.opt());
        if (Opts.notOff(o.light)) {
            ctx.put(c, HF - 1, c, M + "lantern", 4, St.hanging(true));
            ctx.put(c, H, c, M + "lantern", 4, St.hanging(true));
        }
        return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "cobblestone"));
    }

    // ------------------------------------------------------------------ ship
    static Plan ship(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 2);
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = 7, c = 3, D = new int[] {17, 21, 25}[s];
        String hull = v == 0 ? M + "dark_oak_planks" : M + "spruce_planks";
        String trim = v == 0 ? M + "spruce_planks" : M + "oak_planks";
        String log = v == 0 ? M + "dark_oak_log" : M + "spruce_log";
        String fence = v == 0 ? M + "dark_oak_fence" : M + "spruce_fence";
        String sail = v == 0 ? M + "black_wool" : M + "white_wool";
        String deck = v == 0 ? M + "spruce_planks" : M + "oak_planks";
        String hullStairs = v == 0 ? M + "dark_oak_stairs" : M + "spruce_stairs";
        Wood wd = new Wood(Gen.woodId(v == 0 ? 5 : 1));
        Ctx ctx = new Ctx();
        int bow = D - 6;
        int[] hw = new int[D];
        for (int z = 0; z < D; z++) hw[z] = z < bow ? 3 : Math.max(0, 3 - (z - bow + 1) / 2);
        for (int z = 0; z < D; z++) {
            int h = hw[z];
            for (int x = c - h; x <= c + h; x++) {
                boolean side = x == c - h || x == c + h;
                if (Math.abs(x - c) <= Math.max(0, h - 1) || h == 0) ctx.put(x, 0, z, hull, 1);
                for (int y = 1; y <= 3; y++) {
                    if (side || z == 0) ctx.put(x, y, z, y == 3 ? trim : hull, 1);
                    else if (y == 3) ctx.put(x, y, z, deck, 1);
                }
            }
            if (h > 0) { // the hull's curve
                ctx.put(c - h - 1, 2, z, hullStairs, 2, St.fh("px", "top"));
                ctx.put(c + h + 1, 2, z, hullStairs, 2, St.fh("nx", "top"));
            }
        }
        // the stern door and a step
        for (int y = 1; y <= 2; y++) ctx.del(c, y, 0);
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 0, -1, M + "spruce_stairs", 1, St.fh("pz", "bottom"));
        // railings
        for (int z = 5; z < D; z++) {
            int h = hw[z];
            ctx.put(c - h, 4, z, fence, 3);
            if (h > 0) ctx.put(c + h, 4, z, fence, 3);
        }
        for (int z = D; z <= D + 2; z++) ctx.put(c, 4, z, log, 3, St.axis("z")); // the bowsprit
        // the captain's cabin at the stern
        for (int y = 4; y <= 6; y++)
            for (int x = 0; x < W; x++)
                for (int z = 0; z <= 4; z++)
                    if (x == 0 || x == W - 1 || z == 0 || z == 4) ctx.put(x, y, z, (x == 0 || x == W - 1) && (z == 0 || z == 4) ? log : hull, 1,
                            (x == 0 || x == W - 1) && (z == 0 || z == 4) ? St.axis("y") : null);
        for (int x = 0; x < W; x++)
            for (int z = 0; z <= 4; z++) ctx.put(x, 7, z, M + "dark_oak_slab", 2, St.half("bottom"));
        for (int x : new int[] {0, W - 1}) ctx.put(x, 5, 2, M + "glass_pane", 2);
        ctx.put(c, 5, 0, M + "glass_pane", 2);
        for (int y = 4; y <= 5; y++) ctx.del(c, y, 4);
        Gen.door(ctx, wd, c, 4, 4, "nz");
        Gen.bed(ctx, 1, 4, 1, "nz");
        ctx.put(5, 4, 1, M + "chest", 5, St.f("nx"), Ex.opt());
        ctx.put(5, 4, 2, M + "cartography_table", 5, null, Ex.opt());
        ctx.put(4, 4, 1, M + "lectern", 5, St.f("pz"), Ex.opt());
        // masts and sails
        int[] masts = D >= 21 ? new int[] {D / 2 - 3, D / 2 + 3} : new int[] {D / 2};
        for (int i = 0; i < masts.length; i++) {
            int m = masts[i], top = i == 0 && masts.length > 1 ? 12 : 14, lo = top - 6;
            for (int y = 1; y <= top; y++) ctx.put(c, y, m, log, 1, St.axis("y"));
            for (int x = c - 3; x <= c + 3; x++) {
                ctx.put(x, top - 1, m + 1, log, 3, St.axis("x"));
                for (int y = lo; y <= top - 2; y++) ctx.put(x, y, m + 1, sail, 4);
            }
            ctx.put(c, top + 1, m, sail, 4);
            if (i == masts.length - 1) // a ladder down into the hold
                for (int y = 1; y <= 3; y++) ctx.put(c, y, m - 1, M + "ladder", 4, St.f("nz"));
        }
        // the hold: barrels and chests along the sides, cannons
        for (int z = 2; z < bow - 1; z++) {
            if (z % 2 == 0) {
                ctx.put(1, 1, z, M + "barrel", 5, St.f("up"), Ex.opt());
                ctx.put(W - 2, 1, z, M + "chest", 5, St.f("nx"), Ex.opt());
            }
            if (v == 0 && z % 4 == 1 && z >= 5) {
                ctx.put(0, 2, z, M + "dispenser", 4, St.f("nx"), Ex.opt());
                ctx.put(W - 1, 2, z, M + "dispenser", 4, St.f("px"), Ex.opt());
            }
        }
        if (Opts.notOff(o.light)) {
            for (int z = 3; z < bow - 1; z += 4) ctx.put(c - 1, 2, z, M + "lantern", 4, St.hanging(true));
            ctx.put(c, 6, 2, M + "lantern", 4, St.hanging(true));
            ctx.put(c - 1, 5, D - 2, M + "lantern", 4, St.hanging(false));
            ctx.put(c - 1, 4, D - 2, fence, 3);
        }
        return Gen.finalize(ctx, W, D, Base.of().door(c).fill(hull));
    }
}
