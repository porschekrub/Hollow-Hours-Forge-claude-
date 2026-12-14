package com.helperbuddy.gen;

import com.helperbuddy.gen.Gen.Ctx;
import com.helperbuddy.gen.Gen.Ex;
import com.helperbuddy.gen.Gen.Opts;
import com.helperbuddy.gen.Gen.Plan;
import com.helperbuddy.gen.Gen.St;
import com.helperbuddy.gen.Gen.Wood;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;
import java.util.function.IntUnaryOperator;

import static com.helperbuddy.gen.Gen.M;

/**
 * Designer houses (style 4): a new look on every order. One number (the variant) picks a theme (its blocks), a shape
 * (box, L, T, U), a roof (gable, hip, flat, steep), the window pattern, pillars, porch or balcony, garden, chimney and
 * the rest, so two orders almost never give the same house. variant % THEMES.length is the theme.
 */
public final class DesignGen {
    private DesignGen() {}

    static final int GABLE = 1, HIP = 2, FLAT = 4, STEEP = 8;

    /** The blocks of one look. `roofs` says which roofs suit it (GABLE | HIP | FLAT | STEEP). */
    public record Theme(String th, String en, String wall, String base, String band, String pillar, String roofStairs, String roofSlab, String roofFull,
                        String floor, String ceiling, String glass, String wood, String light, String lantern, String hedge, String flower, String path,
                        String carpet, int roofs) {}

    static Theme t(String th, String en, String wall, String base, String band, String pillar, String rs, String rsl, String rf, String floor, String ceiling,
                   String glass, String wood, String light, String lantern, String hedge, String flower, String path, String carpet, int roofs) {
        return new Theme(th, en, M + wall, M + base, M + band, M + pillar, M + rs, M + rsl, M + rf, M + floor, M + ceiling, M + glass, wood, M + light, M + lantern,
                M + hedge, M + flower, M + path, M + carpet, roofs);
    }

    public static final Theme[] THEMES = {
            t("บ้านสแกนดิเนเวีย", "Scandinavian house", "birch_planks", "polished_andesite", "spruce_planks", "stripped_spruce_log", "dark_oak_stairs", "dark_oak_slab",
                    "dark_oak_planks", "spruce_planks", "birch_planks", "glass_pane", "spruce", "sea_lantern", "lantern", "spruce_leaves", "flowering_azalea_leaves",
                    "gravel", "light_gray_carpet", GABLE | STEEP),
            t("บ้านญี่ปุ่น", "Japanese house", "calcite", "stone_bricks", "dark_oak_planks", "dark_oak_log", "deepslate_tile_stairs", "deepslate_tile_slab", "deepslate_tiles",
                    "bamboo_planks", "spruce_planks", "white_stained_glass_pane", "cherry", "pearlescent_froglight", "lantern", "cherry_leaves", "cherry_leaves", "gravel",
                    "green_carpet", HIP | GABLE),
            t("บ้านเมดิเตอร์เรเนียน", "Mediterranean villa", "white_terracotta", "smooth_sandstone", "smooth_sandstone", "cut_sandstone", "smooth_red_sandstone_stairs",
                    "smooth_red_sandstone_slab", "smooth_red_sandstone", "spruce_planks", "acacia_planks", "light_blue_stained_glass_pane", "acacia", "glowstone", "lantern",
                    "oak_leaves", "flowering_azalea_leaves", "sandstone", "blue_carpet", HIP | GABLE | FLAT),
            t("บ้านโกธิคมืด", "Gothic house", "deepslate_bricks", "cobbled_deepslate", "polished_blackstone", "polished_basalt", "polished_blackstone_brick_stairs",
                    "polished_blackstone_brick_slab", "polished_blackstone_bricks", "dark_oak_planks", "dark_oak_planks", "purple_stained_glass_pane", "dark_oak", "shroomlight",
                    "soul_lantern", "dark_oak_leaves", "dark_oak_leaves", "cobbled_deepslate", "purple_carpet", STEEP | GABLE),
            t("บ้านซากุระ", "Cherry blossom cottage", "cherry_planks", "stone_bricks", "spruce_planks", "cherry_log", "dark_oak_stairs", "dark_oak_slab", "dark_oak_planks",
                    "birch_planks", "cherry_planks", "pink_stained_glass_pane", "cherry", "pearlescent_froglight", "lantern", "cherry_leaves", "flowering_azalea_leaves",
                    "gravel", "pink_carpet", GABLE | HIP | STEEP),
            t("บ้านโมเดิร์นขาวดำ", "Black and white modern house", "white_concrete", "light_gray_concrete", "black_concrete", "black_concrete", "quartz_stairs",
                    "smooth_stone_slab", "smooth_stone", "birch_planks", "white_concrete", "gray_stained_glass_pane", "birch", "sea_lantern", "lantern", "azalea_leaves",
                    "flowering_azalea_leaves", "smooth_stone", "white_carpet", FLAT),
            t("บ้านลอฟท์อิฐ", "Industrial loft", "bricks", "polished_andesite", "waxed_cut_copper", "stripped_dark_oak_log", "waxed_cut_copper_stairs", "waxed_cut_copper_slab",
                    "waxed_cut_copper", "spruce_planks", "dark_oak_planks", "gray_stained_glass_pane", "dark_oak", "ochre_froglight", "lantern", "oak_leaves", "oak_leaves",
                    "gravel", "gray_carpet", GABLE | FLAT),
            t("บ้านริมทะเล", "Ocean villa", "prismarine_bricks", "dark_prismarine", "dark_prismarine", "dark_prismarine", "dark_prismarine_stairs", "dark_prismarine_slab",
                    "dark_prismarine", "birch_planks", "birch_planks", "light_blue_stained_glass_pane", "birch", "sea_lantern", "lantern", "jungle_leaves",
                    "flowering_azalea_leaves", "smooth_sandstone", "cyan_carpet", HIP | FLAT),
            t("บ้านเนเธอร์", "Nether chalet", "crimson_planks", "nether_bricks", "warped_planks", "warped_stem", "nether_brick_stairs", "nether_brick_slab", "nether_bricks",
                    "warped_planks", "crimson_planks", "red_stained_glass_pane", "crimson", "shroomlight", "soul_lantern", "nether_wart_block", "warped_wart_block",
                    "polished_blackstone", "red_carpet", GABLE | STEEP),
            t("บ้านทะเลทราย", "Desert house", "smooth_sandstone", "sandstone", "cut_sandstone", "stripped_acacia_log", "sandstone_stairs", "sandstone_slab", "cut_sandstone",
                    "jungle_planks", "smooth_sandstone", "orange_stained_glass_pane", "jungle", "glowstone", "lantern", "acacia_leaves", "acacia_leaves", "sandstone",
                    "orange_carpet", FLAT | HIP),
            t("บ้านไม้ไผ่ทรอปิคอล", "Tropical bamboo house", "bamboo_planks", "mud_bricks", "bamboo_mosaic", "bamboo_block", "bamboo_mosaic_stairs", "bamboo_mosaic_slab",
                    "bamboo_mosaic", "bamboo_mosaic", "bamboo_planks", "glass_pane", "bamboo", "verdant_froglight", "lantern", "jungle_leaves", "flowering_azalea_leaves",
                    "packed_mud", "lime_carpet", HIP | GABLE),
            t("บ้านหินคันทรี", "Stone manor", "stone_bricks", "mossy_stone_bricks", "polished_andesite", "chiseled_stone_bricks", "spruce_stairs", "spruce_slab",
                    "spruce_planks", "oak_planks", "spruce_planks", "glass_pane", "oak", "glowstone", "lantern", "oak_leaves", "flowering_azalea_leaves", "gravel",
                    "brown_carpet", GABLE | HIP | STEEP),
            t("บ้านป่าโกงกาง", "Swamp mangrove hut", "mud_bricks", "packed_mud", "mangrove_planks", "mangrove_log", "mangrove_stairs", "mangrove_slab", "mangrove_planks",
                    "mangrove_planks", "mangrove_planks", "brown_stained_glass_pane", "mangrove", "ochre_froglight", "lantern", "mangrove_leaves", "azalea_leaves",
                    "packed_mud", "brown_carpet", GABLE | HIP),
            t("บ้านชาเลต์หิมะ", "Snowy chalet", "spruce_planks", "cobblestone", "dark_oak_planks", "spruce_log", "deepslate_brick_stairs", "deepslate_brick_slab",
                    "deepslate_bricks", "dark_oak_planks", "spruce_planks", "glass_pane", "spruce", "glowstone", "lantern", "spruce_leaves", "spruce_leaves", "gravel",
                    "red_carpet", STEEP | GABLE),
            t("บ้านหรูขาวทอง", "Luxury white house", "quartz_bricks", "smooth_quartz", "chiseled_quartz_block", "quartz_pillar", "polished_blackstone_brick_stairs",
                    "polished_blackstone_brick_slab", "polished_blackstone_bricks", "dark_oak_planks", "smooth_quartz", "glass_pane", "dark_oak", "glowstone", "lantern",
                    "birch_leaves", "flowering_azalea_leaves", "smooth_quartz", "yellow_carpet", HIP | FLAT),
            t("บ้านเห็ดเทพนิยาย", "Fairy mushroom house", "mushroom_stem", "mossy_cobblestone", "brown_mushroom_block", "mushroom_stem", "red_mushroom_block",
                    "red_mushroom_block", "red_mushroom_block", "oak_planks", "mushroom_stem", "lime_stained_glass_pane", "oak", "shroomlight", "lantern", "azalea_leaves",
                    "flowering_azalea_leaves", "moss_block", "lime_carpet", HIP),
    };

    public static int themeOf(Opts o) {
        return Math.floorMod(Gen.variantOf(o), THEMES.length);
    }

    public static String name(Opts o, boolean th) {
        Theme t = THEMES[themeOf(o)];
        return th ? t.th : t.en;
    }

    // ------------------------------------------------------------------ never the same look twice in a row
    static final Deque<Integer> RECENT = new ArrayDeque<>();

    /**
     * The variant of a new designer house. `asked` below THEMES.length is a theme the player named (the rest of the
     * design stays random); a bigger number is a design already fixed (kept). Otherwise a theme not used lately.
     */
    public static synchronized int pickVariant(Integer asked, IntUnaryOperator rnd) {
        int n = THEMES.length;
        if (asked != null && asked >= n) return asked;
        int theme;
        if (asked != null && asked >= 0) theme = asked;
        else {
            theme = rnd.applyAsInt(n);
            for (int i = 0; i < 30 && RECENT.contains(theme); i++) theme = rnd.applyAsInt(n);
        }
        RECENT.remove(theme);
        RECENT.addLast(theme);
        while (RECENT.size() > Math.min(8, n - 1)) RECENT.removeFirst();
        return theme + n * (1 + rnd.applyAsInt(200000));
    }

    // ------------------------------------------------------------------ footprint grid
    static final int OFF = 32, N = 96;

    static final class Grid {
        final boolean[][] g = new boolean[N][N];

        boolean in(int x, int z) {
            int a = x + OFF, b = z + OFF;
            return a >= 0 && b >= 0 && a < N && b < N && g[a][b];
        }

        void set(int x, int z) {
            g[x + OFF][z + OFF] = true;
        }

        void rect(int x0, int x1, int z0, int z1) {
            for (int x = x0; x <= x1; x++)
                for (int z = z0; z <= z1; z++) set(x, z);
        }

        boolean free(int x0, int x1, int z0, int z1) {
            for (int x = x0; x <= x1; x++)
                for (int z = z0; z <= z1; z++)
                    if (in(x, z)) return false;
            return true;
        }

        Grid dilate() {
            Grid d = new Grid();
            for (int a = 1; a < N - 1; a++)
                for (int b = 1; b < N - 1; b++)
                    if (g[a][b])
                        for (int i = -1; i <= 1; i++)
                            for (int j = -1; j <= 1; j++) d.g[a + i][b + j] = true;
            return d;
        }

        List<int[]> cells() {
            List<int[]> out = new ArrayList<>();
            for (int a = 0; a < N; a++)
                for (int b = 0; b < N; b++)
                    if (g[a][b]) out.add(new int[] {a - OFF, b - OFF});
            return out;
        }

        /** Some 8-neighbour is outside: a wall cell. */
        boolean edge(int x, int z) {
            for (int i = -1; i <= 1; i++)
                for (int j = -1; j <= 1; j++)
                    if (!in(x + i, z + j)) return true;
            return false;
        }

        int run(int x, int z, int dx, int dz) {
            int n = 0;
            while (in(x, z)) {
                n++;
                x += dx;
                z += dz;
            }
            return n;
        }
    }

    record Rect(int x0, int x1, int z0, int z1) {}

    static final int[][] DIRS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    static final String[] DNAME = {"px", "nx", "pz", "nz"};

    // ------------------------------------------------------------------ the house
    public static Plan generate(Opts o) {
        int v = Gen.variantOf(o);
        Theme T = THEMES[Math.floorMod(v, THEMES.length)];
        Random r = new Random(v * 2654435761L + 977);
        int size = Gen.clamp(o.size == null ? 1 : o.size, 0, 2);
        int F = Gen.clamp(o.floors == null ? 1 + r.nextInt(2) : o.floors, 1, 3);
        int[][] widths = {{7, 9}, {9, 11}, {11, 13, 15}};
        int W = widths[size][r.nextInt(widths[size].length)];
        int D = Math.max(7, W - 2 + r.nextInt(3));
        int c = (W - 1) / 2;
        int H = F <= 2 && r.nextInt(3) == 0 ? 5 : 4;
        int top = F * H;
        Wood wd = new Wood(T.wood);

        // ---------------- roof kind
        List<Integer> kinds = new ArrayList<>();
        for (int b : new int[] {GABLE, HIP, FLAT, STEEP})
            if ((T.roofs & b) != 0) kinds.add(b);
        int roofKind = kinds.get(r.nextInt(kinds.size()));
        boolean flat = roofKind == FLAT;
        int k = roofKind == STEEP ? 2 : 1;
        boolean hip = roofKind == HIP || (roofKind == STEEP && r.nextInt(3) == 0);

        // ---------------- shape
        Grid fp = new Grid();
        fp.rect(0, W - 1, 0, D - 1);
        List<Rect> wings = new ArrayList<>();
        int shape = size == 0 ? (r.nextBoolean() ? 0 : 2) : r.nextInt(5);
        if (!flat && !hip && shape != 0) hip = true; // a gable only fits a plain box
        int ext = r.nextInt(3);
        int ww = c - 2 + ext; // front wing width: it stops three cells beside the door, so the entrance stays open
        int wdp = 3 + r.nextInt(3);
        if ((shape == 1 || shape == 4) && ww >= 4) {
            boolean left = shape == 4 || r.nextBoolean();
            boolean right = shape == 4 || !left;
            if (left) wings.add(new Rect(-ext, c - 3, -wdp, -1));
            if (right) wings.add(new Rect(c + 3, W - 1 + ext, -wdp, -1));
        } else if (shape == 2) {
            int sw = 4 + r.nextInt(3);
            int sd = Math.min(D, 5 + r.nextInt(3));
            if (r.nextBoolean()) wings.add(new Rect(W, W + sw - 1, D - sd, D - 1));
            else wings.add(new Rect(-sw, -1, D - sd, D - 1));
        } else if (shape == 3) {
            int kk = Math.min(c - 2, 2 + r.nextInt(2));
            if (kk >= 1) wings.add(new Rect(c - kk, c + kk, D, D + 2 + r.nextInt(3)));
        }
        for (Rect w : wings) fp.rect(w.x0, w.x1, w.z0, w.z1);

        // ---------------- pillars and windows
        int ps = new int[] {0, 4, 4, 6}[r.nextInt(4)];
        int win = r.nextInt(4); // 0 wide, 1 single, 2 ribbon, 3 tall pairs
        if (T.wall.endsWith("white_concrete")) win = r.nextBoolean() ? 0 : 2;
        boolean plinth = r.nextBoolean();
        int zc = D / 2;
        Ctx ctx = new Ctx();
        // the ladder: in the main block, against the back wall, away from the door
        int lx = W - 2, lz = D - 2;
        for (int x : new int[] {W - 2, 1, W - 3, 2}) {
            if (x != c && !fp.edge(x, D - 2) && fp.edge(x, D - 1) && !fp.in(x, D)) {
                lx = x;
                break;
            }
        }
        final int LX = lx, LZ = lz;
        Set<Long> solid = new LinkedHashSet<>(); // wall cells that must stay solid (behind the ladder)
        solid.add(Gen.key(LX, 0, LZ + 1));

        // cell kinds
        List<int[]> cells = fp.cells();
        for (int f = 0; f < F; f++) {
            int y0 = f * H;
            for (int[] xz : cells) {
                int x = xz[0], z = xz[1];
                boolean e = fp.edge(x, z);
                if (f > 0 && x == LX && z == LZ) continue; // ladder hole
                ctx.put(x, y0, z, e ? (f == 0 ? T.base : T.band) : T.floor, 1);
                if (!e) continue;
                int outs = 0, od = -1;
                for (int d = 0; d < 4; d++)
                    if (!fp.in(x + DIRS[d][0], z + DIRS[d][1])) {
                        outs++;
                        od = d;
                    }
                boolean along = od >= 2; // front/back wall: runs along x
                int pos = along ? x - c : z - zc;
                boolean pillar = outs != 1 || (ps > 0 && Math.floorMod(pos, ps) == ps / 2);
                boolean keep = solid.contains(Gen.key(x, 0, z));
                for (int row = 1; row < H; row++) {
                    int y = y0 + row;
                    if (pillar) {
                        ctx.put(x, y, z, T.pillar, 1, St.axis("y"));
                        continue;
                    }
                    boolean glass = !keep && switch (win) {
                        case 0 -> row <= H - 2;
                        case 1 -> Math.floorMod(pos, ps > 0 ? ps : 4) == 0 && row <= H - 2;
                        case 2 -> row == 2 || (H == 5 && row == 3);
                        default -> Math.floorMod(pos, 2) == 1 && row <= H - 2;
                    };
                    String wall = plinth && f == 0 && row == 1 ? T.base : T.wall;
                    ctx.put(x, y, z, glass ? T.glass : wall, glass ? 3 : 1);
                }
            }
        }
        // ---------------- ceiling / roof
        for (int[] xz : cells) ctx.put(xz[0], top, xz[1], fp.edge(xz[0], xz[1]) ? T.band : T.ceiling, 1);
        int roofTop = top + 1;
        if (flat) {
            for (int[] xz : cells) // a parapet all round, a slab deck inside (over the ceiling lights)
                ctx.put(xz[0], top + 1, xz[1], fp.edge(xz[0], xz[1]) ? T.band : T.roofSlab, 2, fp.edge(xz[0], xz[1]) ? null : St.half("bottom"));
            if (r.nextBoolean()) { // thin overhang all round
                Grid ring = fp.dilate();
                for (int[] xz : ring.cells())
                    if (!fp.in(xz[0], xz[1])) ctx.put(xz[0], top, xz[1], T.roofSlab, 2, St.half("top"));
            }
            if (r.nextBoolean()) // roof garden in the corners
                for (int[] q : new int[][] {{1, 1}, {W - 2, 1}, {1, D - 2}, {W - 2, D - 2}})
                    if (!fp.edge(q[0], q[1])) ctx.put(q[0], top + 1, q[1], T.hedge, 4, St.persistent(), Ex.opt());
        } else {
            Grid R = fp.dilate();
            List<int[]> rc = R.cells();
            int hmax = size == 2 ? 6 : 5;
            boolean alongX = W >= D; // gable ridge along the longer side
            java.util.Map<Long, Integer> hh = new java.util.HashMap<>();
            for (int[] xz : rc) {
                int x = xz[0], z = xz[1];
                int hz = Math.min(R.run(x, z, 0, 1), R.run(x, z, 0, -1));
                int hx = Math.min(R.run(x, z, 1, 0), R.run(x, z, -1, 0));
                int h = (hip ? Math.min(hx, hz) : alongX ? hz : hx) - 1;
                hh.put(Gen.key(x, 0, z), Math.min(h, hmax));
            }
            java.util.function.BiFunction<Integer, Integer, Integer> H2 = (x, z) -> hh.getOrDefault(Gen.key(x, 0, z), -1);
            for (int[] xz : rc) {
                int x = xz[0], z = xz[1];
                int h = H2.apply(x, z);
                int S = top + k * h;
                roofTop = Math.max(roofTop, S + k);
                List<Integer> up = new ArrayList<>();
                for (int d = 0; d < 4; d++)
                    if (H2.apply(x + DIRS[d][0], z + DIRS[d][1]) > h) up.add(d);
                // fill the step down to a lower neighbour (no holes between roof levels)
                int fillFrom = S;
                for (int d = 0; d < 4; d++) {
                    int hn = H2.apply(x + DIRS[d][0], z + DIRS[d][1]);
                    if (hn >= 0 && hn < h) fillFrom = Math.min(fillFrom, top + k * hn + k);
                }
                if (fp.in(x, z) && fp.edge(x, z)) // end walls up to the roof
                    for (int y = top + 1; y < S; y++) ctx.put(x, y, z, T.wall, 2);
                else for (int y = fillFrom; y < S; y++) ctx.put(x, y, z, T.roofFull, 2);
                if (k == 2) ctx.put(x, S, z, T.roofFull, 2);
                int ys = S + k - 1;
                boolean opposite = up.contains(0) && up.contains(1) || up.contains(2) && up.contains(3);
                if (up.isEmpty()) {
                    int dx = 0;
                    for (int i = -1; i <= 1; i += 2)
                        for (int j = -1; j <= 1; j += 2)
                            if (H2.apply(x + i, z + j) > h) dx = i;
                    if (dx != 0) ctx.put(x, ys, z, T.roofStairs, 2, St.fh(dx > 0 ? "px" : "nx", "bottom"));
                    else ctx.put(x, ys, z, T.roofSlab, 2, St.half("bottom"));
                } else if (opposite) ctx.put(x, ys, z, T.roofFull, 2);
                else ctx.put(x, ys, z, T.roofStairs, 2, St.fh(DNAME[up.get(0)], "bottom"));
            }
            // a round window high in each gable end
            if (!hip)
                for (int[] xz : cells) {
                    int x = xz[0], z = xz[1];
                    boolean end = alongX ? (x == 0 || x == W - 1) && z == zc : (z == 0 || z == D - 1) && x == c;
                    if (end && fp.edge(x, z) && top + k * H2.apply(x, z) - 1 >= top + 3) ctx.put(x, top + 2, z, T.glass, 3);
                }
            // chimney against the back wall
            if (Opts.on(o.chimney) || (o.chimney == null && r.nextInt(3) == 0)) {
                for (int x : new int[] {W - 3, 2, W - 4, 3}) {
                    int z = D;
                    while (fp.in(x, z)) z++;
                    if (!R.in(x, z) || x == LX) continue;
                    int cy = top + k * (H2.apply(x, z) + 2) + 1;
                    for (int y = 0; y <= cy; y++) ctx.put(x, y, z, T.base, 2);
                    ctx.put(x, cy + 1, z, M + "campfire", 4, St.f("nz"), Ex.opt());
                    roofTop = Math.max(roofTop, cy + 1);
                    break;
                }
            }
        }

        // ---------------- door, porch or balcony
        Gen.door(ctx, wd, c, 1, 0, "pz");
        ctx.put(c, 3, 0, T.wall, 1);
        if (H == 5) ctx.put(c, 4, 0, T.wall, 1);
        int pw = W >= 11 && r.nextBoolean() ? 3 : 2; // half width
        int pd = 2 + r.nextInt(2);
        boolean porch = (o.porch != null ? o.porch : r.nextInt(3) != 0) && fp.free(c - pw, c + pw, -pd, -1);
        Set<String> reserved0 = Gen.keys(c + ",1", c + ",2");
        Set<String> reserved1 = new LinkedHashSet<>();
        if (porch) {
            for (int x = c - pw; x <= c + pw; x++)
                for (int z = -pd; z <= -1; z++) ctx.put(x, 0, z, wd.slab, 2, St.half("bottom"));
            for (int x : new int[] {c - pw, c + pw})
                for (int y = 1; y < H; y++) ctx.put(x, y, -pd, wd.fence, 2);
            if (F == 1) {
                for (int x = c - pw; x <= c + pw; x++)
                    for (int z = -pd; z <= -1; z++) ctx.put(x, H, z, T.roofSlab, 2, St.half("bottom"));
            } else { // a balcony on top, with a door from the first floor
                for (int x = c - pw; x <= c + pw; x++)
                    for (int z = -pd; z <= -1; z++) {
                        ctx.put(x, H, z, T.band, 2);
                        if (x == c - pw || x == c + pw || z == -pd) ctx.put(x, H + 1, z, wd.fence, 3);
                    }
                Gen.door(ctx, wd, c, H + 1, 0, "pz");
                reserved1.add(c + ",1");
                reserved1.add(c + ",2");
            }
            if (Opts.on(o.light)) {
                ctx.put(c - pw + 1, H - 1, -pd, T.lantern, 5, St.hanging(true), Ex.opt());
                ctx.put(c + pw - 1, H - 1, -pd, T.lantern, 5, St.hanging(true), Ex.opt());
            }
        } else {
            ctx.put(c, 0, -1, wd.stairs, 2, St.fh("pz", "bottom"));
            if (Opts.on(o.light) && fp.free(c - 2, c + 2, -1, -1))
                for (int x : new int[] {c - 2, c + 2}) {
                    ctx.put(x, 0, -1, wd.fence, 2);
                    ctx.put(x, 1, -1, T.lantern, 5, St.hanging(false), Ex.opt().withDep(0, -1, 0));
                }
        }
        // ---------------- garden: hedges along the front, a path to the door
        int gap = porch ? pw + 1 : 3;
        if (r.nextInt(4) != 0)
            for (int[] xz : cells) {
                int x = xz[0], z = xz[1];
                if (fp.in(x, z - 1) || Math.abs(x - c) < gap || ctx.has(x, 0, z - 1)) continue;
                ctx.put(x, 0, z - 1, Math.floorMod(x, 3) == 0 ? T.flower : T.hedge, 4, St.persistent(), Ex.opt());
            }
        int pathFrom = porch ? -pd - 1 : -2;
        int pathW = size >= 1 && r.nextBoolean() ? 1 : 0;
        for (int z = pathFrom; z >= pathFrom - 3; z--)
            for (int x = c - pathW; x <= c + pathW; x++)
                if (!fp.in(x, z)) ctx.put(x, -1, z, T.path, 2, null, Ex.opt());
        if (Opts.on(o.light) && r.nextBoolean())
            for (int x : new int[] {c - pathW - 2, c + pathW + 2})
                if (!fp.in(x, pathFrom - 2) && !ctx.has(x, 0, pathFrom - 2)) {
                    ctx.put(x, 0, pathFrom - 2, wd.fence, 4, null, Ex.opt());
                    ctx.put(x, 1, pathFrom - 2, T.lantern, 5, St.hanging(false), Ex.opt().withDep(0, -1, 0));
                }
        // ---------------- pool beside the house
        if (Opts.on(o.pool)) {
            boolean rightFree = fp.free(W, W + 6, 0, D - 1);
            int x0 = rightFree ? W + 2 : -7, x1 = x0 + 4;
            int z1 = Math.min(D - 1, 6);
            for (int x = x0; x <= x1; x++)
                for (int z = 0; z <= z1; z++) {
                    boolean water = x > x0 && x < x1 && z > 0 && z < z1;
                    if (water) {
                        ctx.put(x, -2, z, T.base, 1, null, Ex.opt().withTag("pool"));
                        ctx.put(x, -1, z, M + "water", 6, null, Ex.opt().withTag("pool").withItem(null));
                    } else ctx.put(x, -1, z, T.base, 1, null, Ex.opt().withTag("pool"));
                }
        }
        // ---------------- ladder
        for (int f = 0; f + 1 < F; f++) {
            ctx.del(LX, (f + 1) * H, LZ);
            for (int y = f * H + 1; y <= (f + 1) * H; y++) ctx.put(LX, y, LZ, M + "ladder", 3, St.f("nz"));
        }
        // ---------------- lights in the ceilings
        if (Opts.on(o.light))
            for (int f = 0; f < F; f++)
                for (int[] xz : cells) {
                    int x = xz[0], z = xz[1];
                    if (fp.edge(x, z) || x == LX && z == LZ || Math.floorMod(x - 1, 3) != 1 || Math.floorMod(z - 1, 3) != 1) continue;
                    ctx.put(x, (f + 1) * H, z, T.light, 4);
                }
        // ---------------- furniture: the main block, then each wing
        if (Opts.on(o.furniture)) {
            for (int f = 0; f < F; f++) {
                Set<String> res = new LinkedHashSet<>(f == 0 ? reserved0 : f == 1 ? reserved1 : Set.of());
                res.add(LX + "," + LZ);
                res.add(LX + "," + (LZ - 1));
                Gen.Roles rr = Gen.rolesFor(F, f);
                Gen.furnishRoom(new Gen.Room(f * H, 1, W - 2, 1, D - 2, res, rr.roles(), W >= 9 ? rr.beds() : Math.min(rr.beds(), 1), T.carpet, wd), ctx);
                for (Rect w : wings) { // inside the wing, one row kept free where it opens into the house
                    int x0 = w.x0 == W ? W + 1 : w.x0 + 1, x1 = w.x1 == -1 ? -2 : w.x1 - 1;
                    int z0 = w.z0 == D ? D + 1 : w.z0 + 1, z1 = w.z1 == -1 ? -2 : w.z1 - 1;
                    if (x1 - x0 < 1 || z1 - z0 < 1) continue;
                    boolean bed = f == F - 1 && (x1 - x0 + 1) * (z1 - z0 + 1) >= 6;
                    Gen.furnishRoom(new Gen.Room(f * H, x0, x1, z0, z1, Gen.keys(), bed ? new String[] {"bedroom"} : new String[] {"storage", "workshop"}, bed ? 1 : 0,
                            T.carpet, wd), ctx);
                }
            }
        }
        Plan p = Gen.finalize(ctx, W, D, Gen.Base.of().door(c).fill(T.base));
        p.maxY = Math.max(p.maxY, roofTop);
        p.front = p.minZ - 1;
        p.clearArea = new Gen.Area(p.minX, p.maxX, p.minZ, p.maxZ);
        return p;
    }
}
