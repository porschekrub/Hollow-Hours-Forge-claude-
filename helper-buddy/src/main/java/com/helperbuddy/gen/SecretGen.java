package com.helperbuddy.gen;

import com.helperbuddy.gen.Gen.Base;
import com.helperbuddy.gen.Gen.Cell;
import com.helperbuddy.gen.Gen.Ctx;
import com.helperbuddy.gen.Gen.Ex;
import com.helperbuddy.gen.Gen.Opts;
import com.helperbuddy.gen.Gen.Plan;
import com.helperbuddy.gen.Gen.St;
import com.helperbuddy.gen.Gen.Wood;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static com.helperbuddy.gen.Gen.M;

/**
 * Secret house (a bookshelf wall whose door slides away with sticky pistons, a ladder down to a hidden room), a house
 * with a basement, a storage house and a bank.
 *
 * The secret door (Java): two sticky pistons behind the bookshelf wall face the room and hold two bookshelves in the
 * wall. A redstone wall torch next to the lower piston powers it, and the block above the torch (strongly powered by
 * the torch) powers the upper one. The torch hangs on a block that a lever in a small niche of the wall powers: lever on,
 * torch off, the pistons pull the bookshelves back and the doorway opens over a ladder shaft (the cell under the
 * doorway); lever off, the door closes again. Nothing of it shows from the room but the lever.
 */
public final class SecretGen {
    private SecretGen() {}

    public static final Map<String, String[][]> VARIANTS = new LinkedHashMap<>();

    static {
        VARIANTS.put("secrethouse", new String[][] {{"บ้านไม้ ห้องลับหลังชั้นหนังสือ", "wooden cottage, secret room behind the bookshelves"},
                {"บ้านหิน ห้องลับหลังชั้นหนังสือ", "stone cottage, secret room behind the bookshelves"}, {"บ้านอิฐ ห้องลับหลังชั้นหนังสือ", "brick house, secret room behind the bookshelves"}});
        VARIANTS.put("basement", new String[][] {{"บ้านไม้ + เบสเมนต์ห้องนั่งเล่น", "wooden house + basement lounge"}, {"บ้านหิน + เบสเมนต์เวิร์กช็อป", "stone house + basement workshop"},
                {"บ้านอิฐ + เบสเมนต์ห้องเก็บของ", "brick house + basement storeroom"}});
        VARIANTS.put("storage", new String[][] {{"โกดังไม้ บาร์เรลเต็มผนัง", "wooden warehouse, barrel walls"}, {"ห้องเก็บของหิน + มุมคราฟต์", "stone storeroom + crafting corner"}});
        VARIANTS.put("bank", new String[][] {{"ธนาคารหินอ่อนขาว", "white marble bank"}, {"ธนาคารหินทรายคลาสสิก", "classic sandstone bank"}});
    }

    public static boolean isSecretType(String id) {
        return id != null && VARIANTS.containsKey(id);
    }

    public static Plan generate(Opts o) {
        return switch (o.type) {
            case "basement" -> basementHouse(o);
            case "storage" -> storage(o);
            case "bank" -> bank(o);
            default -> secretHouse(o);
        };
    }

    record Mat(String wall, String pillar, boolean log, String floor, String stairs, String full, String slab) {}

    static Mat mat(int v, Wood wd) {
        return switch (Math.floorMod(v, 3)) {
            case 1 -> new Mat(M + "stone_bricks", M + "spruce_log", true, M + "spruce_planks", M + "deepslate_tile_stairs", M + "deepslate_tiles", M + "deepslate_tile_slab");
            case 2 -> new Mat(M + "brick_block", M + "dark_oak_log", true, M + "oak_planks", M + "spruce_stairs", M + "spruce_planks", M + "spruce_slab");
            default -> new Mat(wd.planks, wd.log, true, wd.planks, M + "dark_oak_stairs", M + "dark_oak_planks", M + "dark_oak_slab");
        };
    }

    static void pillar(Ctx ctx, int x, int y, int z, Mat m) {
        ctx.put(x, y, z, m.pillar, 1, m.log ? St.axis("y") : null);
    }

    /**
     * Walls, floor, ceiling, gable roof and the front door of a plain house W x D with walls H high (y 1..H). No side
     * window at z >= zNoWin, none in the back wall unless backWindows.
     */
    static void shell(Ctx ctx, int W, int D, int H, Mat m, Wood wd, int zNoWin, boolean backWindows) {
        int c = (W - 1) / 2;
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) ctx.put(x, 0, z, x == 0 || z == 0 || x == W - 1 || z == D - 1 ? m.wall : m.floor, 1);
        for (int y = 1; y <= H; y++)
            for (int x = 0; x < W; x++)
                for (int z = 0; z < D; z++) {
                    boolean ex = x == 0 || x == W - 1, ez = z == 0 || z == D - 1;
                    if (!ex && !ez) continue;
                    if (ex && ez) pillar(ctx, x, y, z, m);
                    else ctx.put(x, y, z, m.wall, 1);
                }
        String glass = M + "glass_pane";
        for (int y = 2; y <= H - 1; y++) {
            for (int z = 2; z <= D - 3; z++)
                if (z % 3 == 2 && z < zNoWin) {
                    ctx.put(0, y, z, glass, 2);
                    ctx.put(W - 1, y, z, glass, 2);
                }
            for (int x : new int[] {c - 2, c + 2})
                if (x >= 2 && x <= W - 3) {
                    ctx.put(x, y, 0, glass, 2);
                    if (backWindows) ctx.put(x, y, D - 1, glass, 2);
                }
        }
        for (int x = 1; x <= W - 2; x++)
            for (int z = 1; z <= D - 2; z++) ctx.put(x, H + 1, z, m.floor, 1);
        Gen.gableRoof(ctx, W, D, H + 1, m.stairs, m.full, m.wall);
        for (int z = 0; z < D; z++) { // eaves
            ctx.put(-1, H, z, m.stairs, 2, St.fh("px", "bottom"));
            ctx.put(W, H, z, m.stairs, 2, St.fh("nx", "bottom"));
        }
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 0, -1, m.stairs, 1, St.fh("pz", "bottom"));
        for (int x : new int[] {c - 1, c + 1}) {
            ctx.put(x, 1, -1, wd.fence, 3);
            ctx.put(x, 2, -1, M + "lantern", 4, St.hanging(false));
        }
    }

    /** Lanterns hanging from the ceiling (y = H + 1) every few blocks. */
    static void ceilingLights(Ctx ctx, int x0, int x1, int z0, int z1, int H) {
        for (int x = x0 + 1; x <= x1 - 1; x += 3)
            for (int z = z0 + 1; z <= z1 - 1; z += 3)
                if (!ctx.has(x, H, z)) ctx.put(x, H, z, M + "lantern", 4, St.hanging(true));
    }

    /** A room under the house: floor at yF, room y yF+1..-2, ceiling at y = -1 (just under the house floor). */
    static void basement(Ctx ctx, List<Cell> clear, int W, int D, int yF, String wall, String floor, boolean light) {
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                boolean edge = x == 0 || z == 0 || x == W - 1 || z == D - 1;
                ctx.put(x, yF, z, edge ? wall : floor, 1);
                ctx.put(x, -1, z, edge ? wall : floor, 1);
                for (int y = yF + 1; y <= -2; y++) {
                    if (edge) ctx.put(x, y, z, wall, 1);
                    else clear.add(new Cell(x, y, z));
                }
            }
        if (light)
            for (int x = 2; x <= W - 3; x += 3)
                for (int z = 2; z <= D - 3; z += 3) ctx.put(x, -1, z, M + "sea_lantern", 4);
    }

    // ------------------------------------------------------------------ secret house
    /** The secret door's cells, for the smoke test: the doorway column x at the bookshelf wall z, the lever. */
    public record Secret(int dx, int r, int leverX) {}

    public static Secret secretOf(Opts o) {
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {9, 11, 13}[s], 9, 21);
        int D = Gen.dim(o.d, new int[] {10, 11, 13}[s], 9, 21);
        return new Secret(W - 3, D - 4, W - 2);
    }

    static Plan secretHouse(Opts o) {
        int v = Gen.variantOf(o);
        Wood wd = new Wood(Gen.woodId(o.wood));
        Mat m = mat(v, wd);
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {9, 11, 13}[s], 9, 21);
        int D = Gen.dim(o.d, new int[] {10, 11, 13}[s], 9, 21);
        int H = 4, c = (W - 1) / 2;
        Secret sc = secretOf(o);
        int r = sc.r, dx = sc.dx, lx = sc.leverX;
        boolean light = Opts.notOff(o.light);
        Ctx ctx = new Ctx();
        List<Cell> clear = new ArrayList<>();
        shell(ctx, W, D, H, m, wd, r, false);
        // the bookshelf wall, with the lever in a small niche
        for (int x = 1; x <= W - 2; x++)
            for (int y = 1; y <= H; y++)
                if (!(x == lx && y == 1) && !(x == dx && y <= 2)) ctx.put(x, y, r, M + "bookshelf", 1);
        ctx.put(lx, 1, r, M + "lever", 4, St.fh("nz", "wall"), Ex.item(M + "lever"));
        // behind it, a solid strip that hides the mechanism
        for (int x = 1; x <= W - 2; x++)
            for (int y = 1; y <= H; y++)
                for (int z = r + 1; z <= D - 2; z++) ctx.put(x, y, z, wd.planks, 1);
        for (int y = 1; y <= 2; y++) {
            ctx.put(dx, y, r + 1, M + "bookshelf", 1); // the door blocks, pushed into the wall when the pistons extend
            ctx.put(dx, y, r + 2, M + "sticky_piston", 5, St.f("nz"), Ex.item(M + "sticky_piston"));
        }
        ctx.put(lx, 1, r + 2, M + "redstone_wall_torch", 4, St.f("pz"), Ex.item(M + "redstone_torch"));
        int yF = -5;
        // the living room in front of the bookshelves
        if (Opts.notOff(o.furniture)) {
            Gen.furnishRoom(new Gen.Room(0, 1, W - 2, 1, r - 1, Gen.keys(Gen.k2(c, 1), Gen.k2(c, 2), Gen.k2(dx, r - 1), Gen.k2(lx, r - 1), Gen.k2(dx - 1, r - 1)),
                    new String[] {"kitchen", "bedroom"}, 1, M + "red_carpet", wd), ctx);
        }
        if (light) ceilingLights(ctx, 1, W - 2, 1, r - 1, H);
        // the hidden room
        basement(ctx, clear, W, D, yF, m.wall, m.floor, light);
        for (int y = yF + 1; y <= -2; y++) ctx.put(dx, y, r + 1, m.wall, 1); // holds the ladder
        // the ladder shaft under the doorway, down to the hidden room
        for (int y = yF + 1; y <= 0; y++) ctx.put(dx, y, r, M + "ladder", 4, St.f("nz"), Ex.item(M + "ladder"));
        int y1 = yF + 1;
        String[] treasure = {M + "gold_block", M + "diamond_block", M + "emerald_block", M + "lapis_block"};
        int ti = 0;
        for (int x = 2; x <= W - 4; x += 2) {
            ctx.put(x, y1, D - 2, M + "chest", 5, St.f("nz"), Ex.opt());
            ctx.put(x + 1, y1, D - 2, treasure[ti++ % treasure.length], 5, null, Ex.opt());
        }
        if (Opts.notOff(o.furniture))
            Gen.furnishRoom(new Gen.Room(yF, 1, W - 2, 1, D - 3, Gen.keys(Gen.k2(dx, r), Gen.k2(dx, r - 1), Gen.k2(dx - 1, r), Gen.k2(dx + 1, r)),
                    new String[] {"bedroom", "enchant", "brewing", "storage"}, 1, M + "black_carpet", wd), ctx);
        return Gen.finalize(ctx, W, D, Base.of().door(c).cells(clear).fill(M + "cobblestone"));
    }

    // ------------------------------------------------------------------ house with a basement
    static Plan basementHouse(Opts o) {
        int v = Gen.variantOf(o);
        Wood wd = new Wood(Gen.woodId(o.wood));
        Mat m = mat(v, wd);
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {9, 11, 13}[s], 9, 21);
        int D = Gen.dim(o.d, new int[] {9, 11, 13}[s], 9, 21);
        int H = 4, c = (W - 1) / 2;
        boolean light = Opts.notOff(o.light);
        Ctx ctx = new Ctx();
        List<Cell> clear = new ArrayList<>();
        shell(ctx, W, D, H, m, wd, D, true);
        int yF = -5;
        basement(ctx, clear, W, D, yF, m.wall, m.floor, light);
        // stairs down along the right wall, toward the back: stair k at (sx, -1-k, z0+k)
        int sx = W - 2, z0 = D - 6;
        for (int k = 0; k <= 3; k++) {
            int z = z0 + k, y = -1 - k;
            ctx.put(sx, y, z, m.stairs, 1, St.fh("nz", "bottom"));
            for (int yy = y + 1; yy <= y + 3; yy++) {
                ctx.del(sx, yy, z);
                if (yy < 0) clear.add(new Cell(sx, yy, z));
            }
        }
        for (int z = z0; z <= z0 + 2; z++) ctx.put(sx - 1, 1, z, wd.fence, 3); // railing along the hole
        String[] roles = switch (Math.floorMod(v, 3)) {
            case 1 -> new String[] {"workshop", "kitchen", "storage"};
            case 2 -> new String[] {"storage", "storage", "kitchen"};
            default -> new String[] {"bedroom", "enchant", "brewing"};
        };
        java.util.Set<String> keepDown = Gen.keys();
        for (int z = z0; z <= z0 + 4; z++) {
            keepDown.add(Gen.k2(sx, z));
            keepDown.add(Gen.k2(sx - 1, z));
        }
        if (Opts.notOff(o.furniture)) {
            java.util.Set<String> keepUp = Gen.keys(Gen.k2(c, 1), Gen.k2(c, 2));
            for (int z = z0 - 1; z <= z0 + 3; z++) {
                keepUp.add(Gen.k2(sx, z));
                keepUp.add(Gen.k2(sx - 1, z));
            }
            Gen.furnishRoom(new Gen.Room(0, 1, W - 2, 1, D - 2, keepUp, new String[] {"kitchen", "bedroom"}, 1, M + "light_gray_carpet", wd), ctx);
            Gen.furnishRoom(new Gen.Room(yF, 1, W - 2, 1, D - 2, keepDown, roles, 1, M + "brown_carpet", wd), ctx);
        }
        if (light) ceilingLights(ctx, 1, W - 2, 1, D - 2, H);
        return Gen.finalize(ctx, W, D, Base.of().door(c).cells(clear).fill(M + "cobblestone"));
    }

    // ------------------------------------------------------------------ storage house
    static Plan storage(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 2);
        Wood wd = new Wood(Gen.woodId(o.wood));
        Mat m = v == 0 ? new Mat(wd.planks, wd.log, true, M + "spruce_planks", M + "spruce_stairs", M + "spruce_planks", M + "spruce_slab")
                : new Mat(M + "stone_bricks", M + "polished_andesite", false, M + "polished_andesite", M + "stone_brick_stairs", M + "stone_bricks", M + "stone_brick_slab");
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {9, 11, 13}[s], 9, 25);
        int D = Gen.dim(o.d, new int[] {11, 13, 15}[s], 9, 25);
        int H = 5, c = (W - 1) / 2;
        Ctx ctx = new Ctx();
        shell(ctx, W, D, H, m, wd, 0, false); // no side windows: the walls are shelves
        // barrel walls, three high, along both sides and the back
        for (int y = 1; y <= 3; y++) {
            for (int z = 1; z <= D - 2; z++) {
                ctx.put(1, y, z, M + "barrel", 5, null, Ex.opt());
                ctx.put(W - 2, y, z, M + "barrel", 5, null, Ex.opt());
            }
            for (int x = 2; x <= W - 3; x++) ctx.put(x, y, D - 2, M + "barrel", 5, null, Ex.opt());
        }
        // shelves in the middle: rows of chests with an aisle around them
        for (int z = 3; z <= D - 5; z += 3)
            for (int x = 3; x <= W - 4; x++)
                if (x != c) ctx.put(x, 1, z, M + "chest", 5, St.f(z % 2 == 0 ? "nz" : "pz"), Ex.opt());
        // drop-off chute by the door: throw things in the hopper, they fall into the chest
        ctx.put(c - 1, 1, 1, M + "chest", 5, St.f("pz"), Ex.opt());
        ctx.put(c - 1, 2, 1, M + "hopper", 5, St.f("down"), Ex.opt());
        if (v == 1) { // crafting corner by the door
            ctx.put(c + 1, 1, 1, M + "crafting_table", 5, null, Ex.opt());
            ctx.put(c + 2, 1, 1, M + "furnace", 5, St.f("pz"), Ex.opt());
            ctx.put(c + 2, 2, 1, M + "smoker", 5, St.f("pz"), Ex.opt());
        } else {
            ctx.put(c + 1, 1, 1, M + "barrel", 5, null, Ex.opt());
            ctx.put(c + 2, 1, 1, M + "crafting_table", 5, null, Ex.opt());
        }
        if (Opts.notOff(o.light)) ceilingLights(ctx, 2, W - 3, 2, D - 3, H);
        return Gen.finalize(ctx, W, D, Base.of().door(c).fill(M + "cobblestone"));
    }

    // ------------------------------------------------------------------ bank
    static Plan bank(Opts o) {
        int v = Math.floorMod(Gen.variantOf(o), 2);
        String wall = v == 0 ? M + "quartz_block" : M + "cut_sandstone";
        String pillarId = v == 0 ? M + "quartz_pillar" : M + "chiseled_sandstone";
        String stairs = v == 0 ? M + "quartz_stairs" : M + "sandstone_stairs";
        String slab = v == 0 ? M + "quartz_slab" : M + "sandstone_slab";
        String floor = v == 0 ? M + "polished_diorite" : M + "smooth_sandstone";
        String trim = v == 0 ? M + "gold_block" : M + "chiseled_red_sandstone";
        Wood wd = new Wood(Gen.woodId(o.wood == null ? 5 : o.wood));
        int s = Gen.clamp(o.sizeOr(1), 0, 2);
        int W = Gen.dim(o.w, new int[] {13, 15, 17}[s], 11, 25);
        int D = Gen.dim(o.d, new int[] {14, 16, 18}[s], 12, 25);
        int H = 6, c = (W - 1) / 2;
        boolean light = Opts.notOff(o.light);
        Ctx ctx = new Ctx();
        St col = v == 0 ? St.axis("y") : null;
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                boolean edge = x == 0 || z == 0 || x == W - 1 || z == D - 1;
                ctx.put(x, 0, z, edge ? wall : (x + z) % 2 == 0 ? floor : wall, 1);
                for (int y = 1; y <= H; y++)
                    if (edge) {
                        boolean corner = (x == 0 || x == W - 1) && (z == 0 || z == D - 1);
                        ctx.put(x, y, z, corner ? pillarId : wall, 1, corner ? col : null);
                    }
                ctx.put(x, H + 1, z, wall, 1);
                if (edge) ctx.put(x, H + 2, z, slab, 2, St.half("bottom"));
            }
        // tall windows in the sides
        for (int z = 2; z <= D - 3; z += 3)
            for (int y = 2; y <= H - 2; y++) {
                ctx.put(0, y, z, M + "glass_pane", 2);
                ctx.put(W - 1, y, z, M + "glass_pane", 2);
            }
        // front: columns, steps, a gold band and big doors
        for (int x = 1; x <= W - 2; x++) {
            ctx.put(x, 0, -1, floor, 1);
            ctx.put(x, 0, -2, floor, 1);
            ctx.put(x, 0, -3, stairs, 1, St.fh("pz", "bottom"));
            ctx.put(x, H + 1, -1, wall, 1);
            ctx.put(x, H + 1, -2, wall, 1);
            ctx.put(x, H + 2, -2, slab, 2, St.half("bottom"));
            ctx.put(x, H, 0, trim, 1);
        }
        for (int x = 1; x <= W - 2; x += 2)
            if (Math.abs(x - c) >= 2)
                for (int y = 1; y <= H; y++) ctx.put(x, y, -2, pillarId, 1, col);
        for (int x = c - 1; x <= c + 1; x += 2) Gen.door(ctx, wd, x, 1, 0, "pz");
        ctx.put(c, 1, 0, wall, 1);
        ctx.put(c, 2, 0, wall, 1);
        for (int x = c - 1; x <= c + 1; x++) ctx.put(x, 3, 0, M + "glass", 2);
        // the counter: bars over it, a gap at the left end
        int zv = D - 6, zc = Math.min(D / 2 - 1, zv - 3);
        for (int x = 2; x <= W - 2; x++) {
            ctx.put(x, 1, zc, slab, 3, St.half("top"));
            ctx.put(x, 2, zc, M + "iron_bars", 3);
        }
        // the vault: thick wall, iron door opened by a button on each side
        for (int x = 1; x <= W - 2; x++)
            for (int y = 1; y <= H; y++) ctx.put(x, y, zv, M + "polished_blackstone_bricks", 1);
        Gen.ironDoor(ctx, c, 1, zv, "pz");
        ctx.put(c + 1, 2, zv - 1, M + "stone_button", 4, St.fh("nz", "wall"), Ex.item(M + "stone_button"));
        ctx.put(c + 1, 2, zv + 1, M + "stone_button", 4, St.fh("pz", "wall"), Ex.item(M + "stone_button"));
        for (int x = 1; x <= W - 2; x++)
            for (int z = zv + 1; z <= D - 2; z++) ctx.put(x, 0, z, M + "polished_blackstone", 1);
        String[] gold = {M + "gold_block", M + "diamond_block", M + "emerald_block", M + "gold_block", M + "iron_block", M + "netherite_block"};
        int gi = 0;
        for (int x = 2; x <= W - 3; x++) {
            if (Math.abs(x - c) <= 1) continue;
            ctx.put(x, 1, D - 2, gold[gi++ % gold.length], 5, null, Ex.opt());
            ctx.put(x, 2, D - 2, M + "chest", 5, St.f("nz"), Ex.opt());
        }
        for (int z = zv + 2; z <= D - 3; z++) {
            ctx.put(1, 1, z, M + "chest", 5, St.f("px"), Ex.opt());
            ctx.put(W - 2, 1, z, M + "chest", 5, St.f("nx"), Ex.opt());
        }
        // the lobby: red carpet to the counter, benches, plants
        for (int z = 1; z < zc; z++) ctx.put(c, 1, z, M + "red_carpet", 5, null, Ex.opt());
        for (int z = 2; z < zc - 1; z += 2) {
            ctx.put(2, 1, z, wd.stairs, 5, St.f("nx"), Ex.opt());
            ctx.put(W - 3, 1, z, wd.stairs, 5, St.f("px"), Ex.opt());
        }
        for (int x : new int[] {1, W - 2}) ctx.put(x, 1, 1, M + "potted_fern", 5, null, Ex.opt().withItem(M + "fern"));
        // behind the counter: desks
        for (int x = 2; x <= W - 3; x += 3) ctx.put(x, 1, zc + 2, M + "lectern", 5, St.f("nz"), Ex.opt());
        if (light) {
            for (int x = 2; x <= W - 3; x += 3)
                for (int z = 2; z <= D - 3; z += 3)
                    if (z != zv) ctx.put(x, H, z, M + "lantern", 4, St.hanging(true));
            ctx.put(c, H + 1, -1, M + "glowstone", 1);
        }
        return Gen.finalize(ctx, W, D, Base.of().door(c - 1).fill(M + "cobblestone"));
    }
}
