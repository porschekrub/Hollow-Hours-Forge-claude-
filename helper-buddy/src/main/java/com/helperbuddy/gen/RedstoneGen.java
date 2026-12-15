package com.helperbuddy.gen;

import com.helperbuddy.gen.Gen.Base;
import com.helperbuddy.gen.Gen.Ctx;
import com.helperbuddy.gen.Gen.Ex;
import com.helperbuddy.gen.Gen.Opts;
import com.helperbuddy.gen.Gen.Plan;
import com.helperbuddy.gen.Gen.Spawn;
import com.helperbuddy.gen.Gen.St;
import com.helperbuddy.gen.Gen.Stock;

import java.util.ArrayList;
import java.util.List;

import static com.helperbuddy.gen.Gen.M;

/**
 * Redstone builds that just work: an automatic iron door, a self-feeding furnace (hoppers and chests), a lever light floor,
 * an observer sugar cane farm, a super smelter, a note block song player, a pumpkin/melon farm, a cobblestone generator
 * and a slime block flying machine.
 *
 * Local directions: px/nx along the width, pz away from the player (the front, z = 0, faces the player), nz toward the
 * player. Facing rules (Java): a piston or dispenser faces where it pushes, an observer faces what it watches (its
 * signal comes out of its back), a hopper faces where it sends items, and a repeater is built with St.repeater(out, delay)
 * where out is the side its signal leaves from.
 */
public final class RedstoneGen {
    private RedstoneGen() {}

    /** An iron door in a stone wall, with pressure plates on both sides: walk up and it opens. */
    static Plan autoDoor(Opts o) {
        int W = 5, D = 3;
        Ctx ctx = new Ctx();
        String wall = M + "stone_bricks";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) ctx.put(x, 0, z, M + "polished_andesite", 1);
        for (int x = 0; x < W; x++)
            for (int y = 1; y <= 3; y++) {
                if (x == 2 && y <= 2) continue;
                ctx.put(x, y, 1, wall, 1);
            }
        Gen.ironDoor(ctx, 2, 1, 1, "pz");
        ctx.put(2, 1, 0, M + "stone_pressure_plate", 4);
        ctx.put(2, 1, 2, M + "stone_pressure_plate", 4);
        for (int x : new int[] {0, 4}) ctx.put(x, 4, 1, M + "lantern", 4, St.hanging(false));
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone_bricks").door(2));
    }

    /**
     * A furnace fed by hoppers: things to smelt go in the chest on top, fuel in the chest at the side, and what comes
     * out drops into the chest in the floor.
     */
    static Plan smelter(Opts o) {
        int W = 3, D = 3;
        Ctx ctx = new Ctx();
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) if (x != 1 || z != 1) ctx.put(x, 0, z, M + "polished_andesite", 1);
        ctx.put(1, 0, 1, M + "chest", 1, St.f("nz"));
        ctx.put(1, 1, 1, M + "hopper", 2);
        ctx.put(1, 2, 1, M + "furnace", 1, St.f("nz"));
        ctx.put(1, 3, 1, M + "hopper", 2);
        ctx.put(1, 4, 1, M + "chest", 3, St.f("nz"));
        // fuel from the side
        ctx.put(0, 2, 1, M + "hopper", 2, St.f("px"));
        ctx.put(0, 3, 1, M + "chest", 3, St.f("nz"));
        ctx.put(2, 1, 1, M + "lantern", 4, St.hanging(false));
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(1));
    }

    /** Redstone lamps in the floor, switched by a lever on the middle one. */
    static Plan lampFloor(Opts o) {
        int W = 5, D = 5;
        Ctx ctx = new Ctx();
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                boolean lamp = x == 2 && z >= 1 && z <= 3 || z == 2 && x >= 1 && x <= 3;
                ctx.put(x, 0, z, lamp ? M + "redstone_lamp" : M + "polished_andesite", 1);
            }
        ctx.put(2, 1, 2, M + "lever", 4);
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(2));
    }

    // ------------------------------------------------------------------ sugar cane farm
    /** Number of cane columns: said width, or by size (small 5, medium 8, large 12, huge 15). */
    static int caneColumns(Opts o) {
        if (o.w != null) return Gen.clamp(o.w - 2, 3, 15);
        return switch (o.sizeOr(1)) {
            case 0 -> 5;
            case 1 -> 8;
            case 2 -> 12;
            default -> 15;
        };
    }

    /**
     * Automatic sugar cane farm, the "piston + observer pillar" design from the Minecraft Wiki (Tutorials/Sugar cane
     * farming): behind each cane a pillar of block, piston (at the height of the second cane block, pushing it), observer
     * (watching the third block). When a cane grows three tall its observer fires into a line of redstone dust that
     * powers the blocks behind every piston, the pistons break the cane above the first block, and the cane falls on mud,
     * which is low enough for the hoppers under it to pull the items in and send them to a chest at the end.
     *
     * Rows (z): 0 = wall that holds the water, 1 = water, 2 = mud + cane (hoppers under it), 3 = pillar, 4 = dust line.
     */
    static Plan caneFarm(Opts o) {
        int n = caneColumns(o);
        int W = n + 2, D = 5;
        Ctx ctx = new Ctx();
        String floor = M + "stone_bricks", block = M + "stone_bricks";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                if (z == 2 && x >= 1 && x <= n) ctx.put(x, 0, z, M + "hopper", 1, St.f("px")); // the collecting line
                else if (z == 2 && x == W - 1) ctx.put(x, 0, z, M + "chest", 1, St.f("nz")); // the harvest ends up here
                else ctx.put(x, 0, z, floor, 1);
            }
        for (int x = 0; x < W; x++) {
            boolean col = x >= 1 && x <= n;
            ctx.put(x, 1, 0, block, 1); // front wall
            if (col) ctx.put(x, 1, 1, M + "water", 2);
            else ctx.put(x, 1, 1, block, 1);
            // glass keeps the falling cane over the hoppers (not in the water); glass over the chest still lets it open
            for (int y = 2; y <= 4; y++) ctx.put(x, y, 1, M + "glass", 1);
            if (col) ctx.put(x, 1, 2, M + "mud", 1);
            else if (x == 0) ctx.put(x, 1, 2, block, 1);
            if (!col) for (int y = x == 0 ? 2 : 1; y <= 4; y++) ctx.put(x, y, 2, M + "glass", 1);
            if (!col) continue;
            ctx.put(x, 2, 2, M + "sugar_cane", 3);
            ctx.put(x, 1, 3, block, 1);
            ctx.put(x, 2, 3, block, 1);
            ctx.put(x, 3, 3, M + "piston", 4, St.f("nz")); // pushes the second cane block
            ctx.put(x, 4, 3, M + "observer", 4, St.f("nz")); // watches the third block, signal out of its back
            for (int y = 1; y <= 3; y++) ctx.put(x, y, 4, block, 1); // y = 3: powered by the dust, powers the piston
            ctx.put(x, 4, 4, M + "redstone_wire", 5);
        }
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(W - 1));
    }

    // ------------------------------------------------------------------ bamboo farm
    /**
     * Automatic bamboo farm: the sugar cane farm's pillars (piston at the second block, observer watching the third)
     * with bamboo on mud. Bamboo needs no water, and a piston destroys the bamboo it pushes, so when a stalk grows three
     * tall the piston breaks it above its first block, everything above falls as items and the hoppers under the mud
     * send them to the chest. The first block stays and grows again. Rows (z): 0 wall, 1 stone, 2 mud + bamboo
     * (hoppers under it), 3 pillar, 4 dust line.
     */
    static Plan bambooFarm(Opts o) {
        int n = caneColumns(o);
        int W = n + 2, D = 5;
        Ctx ctx = new Ctx();
        String block = M + "stone_bricks";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                if (z == 2 && x >= 1 && x <= n) ctx.put(x, 0, z, M + "hopper", 1, St.f("px"));
                else if (z == 2 && x == W - 1) ctx.put(x, 0, z, M + "chest", 1, St.f("nz"));
                else ctx.put(x, 0, z, block, 1);
            }
        for (int x = 0; x < W; x++) {
            boolean col = x >= 1 && x <= n;
            ctx.put(x, 1, 0, block, 1);
            if (col) ctx.put(x, 1, 1, M + "water", 2); // as in the cane farm: what falls this way floats back over the hoppers
            else ctx.put(x, 1, 1, block, 1);
            for (int y = 2; y <= 5; y++) ctx.put(x, y, 1, M + "glass", 1); // keeps the falling bamboo over the hoppers
            if (col) ctx.put(x, 1, 2, M + "mud", 1);
            else if (x == 0) ctx.put(x, 1, 2, block, 1);
            if (!col) for (int y = x == 0 ? 2 : 1; y <= 5; y++) ctx.put(x, y, 2, M + "glass", 1);
            if (!col) continue;
            ctx.put(x, 2, 2, M + "bamboo", 3);
            ctx.put(x, 1, 3, block, 1);
            ctx.put(x, 2, 3, block, 1);
            ctx.put(x, 3, 3, M + "piston", 4, St.f("nz")); // breaks the second bamboo block
            ctx.put(x, 4, 3, M + "observer", 4, St.f("nz")); // watches the third block, signal out of its back
            ctx.put(x, 5, 3, M + "glass", 4); // nothing falls on the observer
            for (int y = 1; y <= 3; y++) ctx.put(x, y, 4, block, 1);
            ctx.put(x, 4, 4, M + "redstone_wire", 5);
        }
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(W - 1));
    }

    // ------------------------------------------------------------------ cactus farm
    /** Number of cacti: said count (o.w) or by size (small 3, medium 5, large 8, huge 12). */
    static int cacti(Opts o) {
        if (o.w != null) return Gen.clamp(o.w, 2, 14);
        return switch (o.sizeOr(1)) {
            case 0 -> 3;
            case 1 -> 5;
            case 2 -> 8;
            default -> 12;
        };
    }

    /**
     * Cactus farm: cacti on sand every other block (two side by side would break each other), each with the cane farm's
     * pillar one block lower: when a cactus reaches three blocks, the observer sees the third, the piston pushes the
     * second (a pushed cactus breaks) and the third falls. The pieces drop onto hoppers all around the sand and go to the
     * chest at the end; now and then one lands on the spikes and is lost, as in every cactus farm. Rows (z): 0 glass wall,
     * 1 hopper line, 2 sand / hoppers, 3 hoppers under the pillars, 4 dust line.
     */
    static Plan cactusFarm(Opts o) {
        int n = cacti(o);
        int cells = 2 * n + 1, W = cells + 2, D = 5;
        Ctx ctx = new Ctx();
        String block = M + "stone_bricks";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                int c = x - 1;
                boolean cell = c >= 0 && c < cells, cactus = cell && c % 2 == 1;
                if (z == 1 && cell) ctx.put(x, 0, z, M + "hopper", 1, St.f("px"));
                else if (z == 1 && x == W - 1) ctx.put(x, 0, z, M + "chest", 1, St.f("nz"));
                else if (z == 2 && cactus) ctx.put(x, 0, z, M + "sand", 1);
                else if (z == 2 && cell) ctx.put(x, 0, z, M + "hopper", 1, St.f("nz"));
                else if (z == 3 && cell) ctx.put(x, 0, z, M + "hopper", 1, St.f(cactus ? "px" : "nz"));
                else ctx.put(x, 0, z, block, 1);
            }
        for (int x = 0; x < W; x++) {
            int c = x - 1;
            boolean cell = c >= 0 && c < cells, cactus = cell && c % 2 == 1;
            for (int y = 1; y <= 4; y++) ctx.put(x, y, 0, M + "glass", 1);
            if (!cell) {
                for (int y = 1; y <= 4; y++)
                    for (int z = 1; z <= 3; z++) ctx.put(x, y, z, M + "glass", 1); // over the chest too: glass still lets it open
                ctx.put(x, 1, 4, block, 1);
                ctx.put(x, 2, 4, block, 1);
                continue;
            }
            ctx.put(x, 1, 4, block, 1);
            ctx.put(x, 2, 4, block, 1); // powered by the dust, powers the piston
            ctx.put(x, 3, 4, M + "redstone_wire", 5);
            if (!cactus) continue;
            ctx.put(x, 1, 2, M + "cactus", 3);
            ctx.put(x, 2, 3, M + "piston", 4, St.f("nz")); // pushes the second cactus block
            ctx.put(x, 3, 3, M + "observer", 4, St.f("nz")); // watches the third block, signal out of its back
        }
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(W - 1));
    }

    // ------------------------------------------------------------------ super smelter
    /** Number of furnaces: said count (o.w) or by size (small 4, medium 6, large 8, huge 12). */
    static int furnaces(Opts o) {
        if (o.w != null) return Gen.clamp(o.w, 2, 16);
        return switch (o.sizeOr(0)) {
            case 0 -> 4;
            case 1 -> 6;
            case 2 -> 8;
            default -> 12;
        };
    }

    /**
     * Super smelter: a row of furnaces fed by hopper lines (the usual furnace array design). Things to smelt go in the
     * chest on top, they travel along a hopper line and each furnace's hopper pulls its share from the line above it;
     * fuel goes in the chest at the back, which feeds a second line into the furnaces' sides; what is smelted is pulled
     * out from under the furnaces into the chest at the end.
     *
     * z = 1: (y0) output hoppers, (y1) furnaces, (y2) hoppers into the furnace tops, (y3) input line, (y4) input chest.
     * z = 2: (y1) hoppers into the furnace sides, (y2) fuel line, (y3) fuel chest.
     */
    static Plan superSmelter(Opts o) {
        int n = furnaces(o);
        int W = n + 2, D = 3;
        Ctx ctx = new Ctx();
        for (int x = 0; x < W; x++) {
            ctx.put(x, 0, 0, M + "polished_andesite", 1);
            ctx.put(x, 0, 2, M + "polished_andesite", 1);
        }
        ctx.put(0, 0, 1, M + "polished_andesite", 1);
        for (int x = 1; x <= n; x++) {
            boolean last = x == n;
            ctx.put(x, 0, 1, M + "hopper", 1, St.f("px")); // output line, ends in the chest
            ctx.put(x, 1, 1, M + "furnace", 2, St.f("nz"));
            ctx.put(x, 2, 1, M + "hopper", 3, St.f("down")); // into the top: things to smelt
            ctx.put(x, 3, 1, M + "hopper", 4, St.f(last ? "down" : "px")); // input line
            ctx.put(x, 1, 2, M + "hopper", 2, St.f("nz")); // into the side: fuel
            ctx.put(x, 2, 2, M + "hopper", 3, St.f(last ? "down" : "px")); // fuel line
        }
        ctx.put(n + 1, 0, 1, M + "chest", 1, St.f("nz")); // smelted things
        ctx.put(1, 4, 1, M + "chest", 5, St.f("nz")); // put things to smelt here
        ctx.put(1, 3, 2, M + "chest", 5, St.f("nz")); // put fuel here
        ctx.put(0, 1, 1, M + "lantern", 6, St.hanging(false));
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(0));
    }

    // ------------------------------------------------------------------ note block song player
    /** A song: name (th, en), the block under the note blocks (its instrument), and the notes. */
    public record Song(String th, String en, String under, int[][] notes) {}

    // note block pitches: F#3 = 0, G = 1, A = 3, B = 5, C4 = 6, D = 8, E = 10, F = 11, F#4 = 12, G = 13, A = 15, B = 17, C5 = 18
    static final int R = -1; // rest
    static final int C = 6, D_ = 8, E = 10, F = 11, G = 13, A = 15, B = 17, C2 = 18, G0 = 1;

    /** {pitch or R, redstone ticks since the note before (1-4)}; folk songs in the public domain. */
    static int[][] q(int... ps) {
        int[][] out = new int[ps.length][];
        for (int i = 0; i < ps.length; i++) out[i] = new int[] {ps[i], 4};
        return out;
    }

    static int[][] join(int[][]... parts) {
        int len = 0;
        for (int[][] p : parts) len += p.length;
        int[][] out = new int[len][];
        int i = 0;
        for (int[][] p : parts)
            for (int[] e : p) out[i++] = e;
        return out;
    }

    static final int[][] TWINKLE_A = q(C, C, G, G, A, A, G, R, F, F, E, E, D_, D_, C, R);
    static final int[][] TWINKLE_B = q(G, G, F, F, E, E, D_, R, G, G, F, F, E, E, D_, R);
    static final int[][] ODE_1 = q(E, E, F, G, G, F, E, D_, C, C, D_, E, E, D_, D_, R);
    static final int[][] ODE_2 = q(E, E, F, G, G, F, E, D_, C, C, D_, E, D_, C, C, R);
    static final int[][] ODE_3 = {{D_, 4}, {D_, 4}, {E, 4}, {C, 4}, {D_, 4}, {E, 2}, {F, 2}, {E, 4}, {C, 4}, {D_, 4}, {E, 2}, {F, 2}, {E, 4}, {D_, 4},
            {C, 4}, {D_, 4}, {G0, 4}, {R, 4}};
    static final int[][] JINGLE_1 = q(E, E, E, R, E, E, E, R, E, G, C, D_, E, R, R, R, F, F, F, F, F, E, E, E, E, D_, D_, E, D_, R, G, R);
    static final int[][] JINGLE_2 = q(E, E, E, R, E, E, E, R, E, G, C, D_, E, R, R, R, F, F, F, F, F, E, E, E, G, G, F, D_, C, R);

    public static final Song[] SONGS = {
            new Song("ดาวน้อยระยิบ (Twinkle Twinkle)", "Twinkle Twinkle Little Star", M + "dirt", join(TWINKLE_A, TWINKLE_B, TWINKLE_A)),
            new Song("โอดทูจอย (Ode to Joy)", "Ode to Joy", M + "clay", join(ODE_1, ODE_2, ODE_3, ODE_2)),
            new Song("จิงเกิ้ลเบล (Jingle Bells)", "Jingle Bells", M + "packed_ice", join(JINGLE_1, JINGLE_2)),
    };

    /** Words that pick a song, in SONGS order. */
    public static final String[] SONG_WORDS = {
            "(twinkle|ระยิบ|ดาวน้อย|little star)",
            "(ode to joy|โอด ?ทู ?จอย|โอดทูจอย|beethoven|เบโธเฟน|บีโธเฟน)",
            "(jingle|จิงเกิ้?ล|จิงเกิล|คริสต์มาส|คริสมาส|christmas|xmas)",
    };

    public static Song songOf(Opts o) {
        int v = Gen.variantOf(o);
        return SONGS[Math.floorMod(v, SONGS.length)];
    }

    /**
     * Row length of the song player (the path snakes back and forth in rows this long). Odd, so that every corner of the
     * path is a block and never a repeater (a repeater only sends straight ahead).
     */
    static final int ROW = 15;

    /** The cells of the path, in order: rows along z two blocks apart, joined by one cell at each turn. */
    static List<int[]> songPath(int cells) {
        List<int[]> out = new ArrayList<>();
        for (int r = 0; out.size() < cells; r++) {
            for (int i = 0; i < ROW && out.size() < cells; i++) out.add(new int[] {2 * r, r % 2 == 0 ? i : ROW - 1 - i});
            if (out.size() < cells) out.add(new int[] {2 * r + 1, r % 2 == 0 ? ROW - 1 : 0});
        }
        return out;
    }

    static String dirTo(int[] a, int[] b) {
        if (b[0] > a[0]) return "px";
        if (b[0] < a[0]) return "nx";
        return b[1] > a[1] ? "pz" : "nz";
    }

    /**
     * Note block song player: press the button and the song plays by itself. It is one long chain: button on a block,
     * then repeater, note block, repeater, note block ... A repeater that points into a note block powers it (the note
     * plays) and the next repeater reads that powered block, so the signal walks down the chain; each repeater's delay
     * is the time before the next note, and a plain block in place of a note block is a rest. The block under each note
     * block picks the instrument.
     */
    static Plan songPlayer(Opts o) {
        Song song = songOf(o);
        int cells = 1 + 2 * song.notes.length;
        List<int[]> path = songPath(cells);
        Ctx ctx = new Ctx();
        int maxX = 0;
        for (int i = 0; i < path.size(); i++) {
            int[] c = path.get(i);
            maxX = Math.max(maxX, c[0]);
            int x = c[0], z = c[1];
            if (i == 0) {
                ctx.put(x, 0, z, M + "smooth_stone", 1);
                ctx.put(x, 1, z, M + "chiseled_stone_bricks", 2); // start
                ctx.put(x, 2, z, M + "stone_button", 4); // press to play
                continue;
            }
            if (i % 2 == 1) {
                int[] note = song.notes[i / 2];
                ctx.put(x, 0, z, M + "smooth_stone", 1);
                ctx.put(x, 1, z, M + "repeater", 3, St.repeater(dirTo(c, path.get(i + 1)), note[1]));
            } else {
                int[] note = song.notes[i / 2 - 1];
                if (note[0] == R) {
                    ctx.put(x, 0, z, M + "smooth_stone", 1);
                    ctx.put(x, 1, z, M + "smooth_stone", 2);
                } else {
                    ctx.put(x, 0, z, song.under, 1);
                    ctx.put(x, 1, z, M + "note_block", 2, St.note(note[0]));
                }
            }
        }
        int W = maxX + 1;
        return Gen.finalize(ctx, W, ROW, Base.of().fill(M + "stone").door(0));
    }

    // ------------------------------------------------------------------ pumpkin / melon farm
    /** Number of stems: said width (o.w) or by size (small 4, medium 6, large 9, huge 12). */
    static int stems(Opts o) {
        if (o.w != null) return Gen.clamp(o.w, 2, 14);
        return switch (o.sizeOr(0)) {
            case 0 -> 4;
            case 1 -> 6;
            case 2 -> 9;
            default -> 12;
        };
    }

    public static final String[][] FRUITS = {{"ฟักทอง", "Pumpkin", "pumpkin_stem"}, {"แตงโม", "Melon", "melon_stem"}};

    /**
     * Pumpkin or melon farm: a row of stems on farmland, each with one place for its fruit (on mud). An observer above
     * each stem sees it change when a fruit grows, the dust on top powers the pistons above the fruits, a piston breaks
     * the fruit, and the hopper under the mud pulls the drop (mud is lower than a full block) into the chest at the end.
     *
     * z = 0 wall, z = 1 water, z = 2 farmland + stem (observer above), z = 3 mud + fruit (piston above), y = 0 hoppers.
     */
    static Plan fruitFarm(Opts o) {
        int n = stems(o);
        String stem = M + FRUITS[Math.floorMod(Gen.variantOf(o), FRUITS.length)][2];
        int W = n + 2, D = 5;
        Ctx ctx = new Ctx();
        String block = M + "stone_bricks";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                if (z == 3 && x >= 1 && x <= n) ctx.put(x, 0, z, M + "hopper", 1, St.f("px"));
                else if (z == 3 && x == W - 1) ctx.put(x, 0, z, M + "chest", 1, St.f("nz"));
                else ctx.put(x, 0, z, block, 1);
            }
        for (int x = 0; x < W; x++) {
            boolean col = x >= 1 && x <= n;
            ctx.put(x, 1, 0, block, 1);
            ctx.put(x, 1, 4, block, 1);
            if (!col) {
                ctx.put(x, 1, 1, block, 1);
                ctx.put(x, 1, 2, block, 1); // stone under the ends: no fruit grows sideways out of the row
                if (x == 0) ctx.put(x, 1, 3, block, 1); // x = W-1: air above the chest so it opens
                continue;
            }
            ctx.put(x, 1, 1, M + "water", 2); // keeps the farmland wet; nothing grows above water
            ctx.put(x, 1, 2, M + "farmland", 1);
            ctx.put(x, 1, 3, M + "mud", 1);
            ctx.put(x, 2, 2, stem, 3);
            ctx.put(x, 3, 2, M + "observer", 4, St.f("down")); // watches the stem, signal goes up into the dust
            ctx.put(x, 3, 3, M + "piston", 4, St.f("down")); // breaks the fruit below it
            ctx.put(x, 4, 2, M + "redstone_wire", 5);
            ctx.put(x, 4, 3, M + "redstone_wire", 5); // dust on a piston powers it
        }
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(W - 1));
    }

    // ------------------------------------------------------------------ cobblestone generator
    /**
     * Cobblestone generator: lava flows one block onto the cobble spot and meets water that falls into a hole next to
     * it, so the spot turns into cobblestone again every time it is mined. The water never touches the lava source (no
     * obsidian). z = 1 lava, z = 2 the cobble spot, z = 3 the water hole, z = 4 water source.
     */
    static Plan cobbleGen(Opts o) {
        int W = 3, D = 6;
        Ctx ctx = new Ctx();
        String block = M + "cobblestone";
        for (int x = 0; x < W; x++)
            for (int z = 0; z < D; z++) {
                ctx.put(x, 0, z, block, 1);
                if (x != 1 || z == 0 || z == 5) {
                    ctx.put(x, 1, z, block, 1);
                    ctx.put(x, 2, z, block, 1);
                }
            }
        ctx.put(1, 1, 1, block, 1);
        ctx.put(1, 1, 2, block, 1);
        ctx.put(1, 1, 4, block, 1); // (1, 1, 3) stays open: the water falls in there
        ctx.put(1, 3, 1, block, 1); // a lid over the lava
        ctx.put(1, 2, 4, M + "water", 2);
        ctx.put(1, 2, 1, M + "lava", 3); // after the water: it flows to (1, 2, 2) and turns to cobblestone
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(1));
    }

    // ------------------------------------------------------------------ flying machine
    /**
     * Slime block flying machine (Java), the two-way observer engine: two rows side by side, each a sticky piston, two
     * slime blocks and an observer, with a lamp and a second observer on top. Each row's sticky piston faces the other
     * row's slime block. Press a button: its observer lights the lamp, the lamp's observer powers the sticky piston from
     * above, which pushes the other row; that row's observers fire when they land and its piston pulls the first row
     * after it... and so on, until something stops it. Variant 0 starts it from the button at the right (x 7), 1 from
     * the one at the left (x 0): the two fly opposite ways along z.
     *
     * The rows lie along x at z 1 and 2, two blocks above the ground; the buttons stand on stone posts that the machine
     * leaves behind. Observers come last, so nothing they watch changes while it is built.
     */
    static Plan flyingMachine(Opts o) {
        // The well-known six-block engine (two sticky pistons facing apart, a slime block and an observer each),
        // flying towards +z. A seventh observer sits behind it watching a button: one press gives the forward piston
        // a single short pulse, which starts it. That observer touches no slime block, so the machine leaves it behind.
        int W = 6, D = 6, y = 2;
        Ctx ctx = new Ctx();
        boolean left = o.variant != null && Math.floorMod(o.variant, 2) == 1;
        int a = left ? 3 : 2, b = left ? 2 : 3; // row a pulls, row b pushes
        ctx.put(b, 0, 0, M + "stone", 1);
        ctx.put(b, 1, 0, M + "stone", 1);
        ctx.put(b, y, 0, M + "stone_button", 2);
        ctx.put(a, y, 2, M + "slime_block", 3);
        ctx.put(a, y, 3, M + "sticky_piston", 3, St.f("nz"));
        ctx.put(b, y, 2, M + "sticky_piston", 3, St.f("pz"));
        ctx.put(b, y, 3, M + "slime_block", 3);
        // observers last: an observer only fires when what it watches changes after it is there
        ctx.put(a, y, 1, M + "observer", 4, St.f("nz"));
        ctx.put(b, y, 4, M + "observer", 4, St.f("pz"));
        ctx.put(b, y, 1, M + "observer", 4, St.f("nz")); // the starter: watches the button, pulses the forward piston
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(b));
    }

    // ------------------------------------------------------------------ item sorter
    /** Number of sorted kinds: said count (o.w) or by size (small 4, medium 6, large 8, huge 12). */
    static int sortSlots(Opts o) {
        if (o.w != null) return Gen.clamp(o.w, 2, 16);
        return switch (o.sizeOr(0)) {
            case 0 -> 4;
            case 1 -> 6;
            case 2 -> 8;
            default -> 12;
        };
    }

    /** The name on the four placeholder sticks in every filter hopper. */
    public static final String FILLER = "ตัวกั้น / filler";

    /**
     * Item sorter (Java, the usual tileable hopper filter). Things go in the chest on top and travel along a hopper line;
     * under each line hopper a filter hopper pulls only its own kind (four named sticks fill its other slots), and
     * passes it on to a barrel through a hopper that a redstone torch keeps locked. The filter's comparator reads 1
     * while it holds 18 or fewer, and 2 once a 19th comes in: two redstone dust steps let only the 2 reach the repeater,
     * which turns the torch off until an item or two have gone down (the repeater is slow on purpose: one torch blink per
 * item would burn the torch out when things come in at full hopper speed). What no filter takes ends in the chest at the end.
     *
     * A filter with its first slot empty takes the first kind that comes past and keeps it: the sorter learns a new
     * kind in each slot by itself, and the first 18 of each kind stay in their filter. The filter's spout points at its
 * comparator, not down: a locked hopper still takes what is pushed into it, it only stops pulling.
     *
     * Each slice x: z 0 barrel (y1); z 1 torch (y0), hopper into the barrel (y1), filter hopper (y2), line hopper (y3);
     * z 2 comparator (y2) on stone; z 3 repeater (y0) back into the torch's stone, dust (y2); z 4 dust (y1).
     * Side by side the dust rows touch, but a neighbour's 2 only reaches a dust as 1, which never gets to a repeater.
     */
    static Plan itemSorter(Opts o) {
        int n = sortSlots(o);
        int W = n + 1, D = 5;
        Ctx ctx = new Ctx();
        String st = M + "stone";
        List<Stock> stock = new ArrayList<>();
        for (int x = 0; x < n; x++) {
            ctx.put(x, 0, 0, st, 1);
            ctx.put(x, 0, 2, st, 1);
            ctx.put(x, 1, 2, st, 1);
            ctx.put(x, 1, 3, st, 1);
            ctx.put(x, 0, 4, st, 1);
            ctx.put(x, 1, 0, M + "barrel", 2);
            ctx.put(x, 1, 1, M + "hopper", 2, St.f("nz")); // into the barrel
            ctx.put(x, 2, 1, M + "hopper", 3, St.f("pz")); // the filter: its spout points at the comparator, so only the locked hopper under it can take things out
            ctx.put(x, 3, 1, M + "hopper", 4, St.f("px")); // the line
            ctx.put(x, 2, 2, M + "comparator", 3, St.comparator("pz", false));
            ctx.put(x, 0, 3, M + "repeater", 3, St.repeater("nz", 4)); // slow: two items go down each time, so the torch never burns out
            ctx.put(x, 0, 1, M + "redstone_wall_torch", 4, St.f("nz"), Ex.item(M + "redstone_torch"));
            ctx.put(x, 2, 3, M + "redstone_wire", 4);
            ctx.put(x, 1, 4, M + "redstone_wire", 4);
            for (int slot = 1; slot <= 4; slot++) stock.add(new Stock(x, 2, 1, slot, M + "stick", 1, FILLER));
        }
        for (int y = 0; y < 3; y++) ctx.put(n, y, 1, st, 1);
        ctx.put(n, 3, 1, M + "chest", 5, St.f("nz")); // what no filter takes
        ctx.put(0, 4, 1, M + "chest", 5, St.f("nz")); // put things to sort here
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(st).door(n));
        p.stock = stock;
        return p;
    }


    // ------------------------------------------------------------------ farms
    public static final String FARM_ZOMBIE = "ซอมบี้ประจำฟาร์ม / farm zombie";

    /**
     * Iron farm: three villagers on beds in a glass pod see a zombie in a cell across a one-block slot, panic and call
     * iron golems. A golem can only spawn in the kill room next to the pod (everything else is glass, leaves or a bed with
     * no head room), where water pushes it along the floor under lava held up by signs: it burns, and its iron floats
     * onto hoppers that lead into a chest at the front.
     *
     * Kill room: x 1..3, z 1..8, floor y = 3, water y = 4 (sources at z = 1), wall signs y = 5, lava y = 6 at x = 1 and 3
     * (hanging signs between them at x = 2), glass roof y = 7. Pod: x 6..8 (walls 5 and 9), beds z 3..4 at y = 8, glass
     * roof y = 11, the zombie at (7, 9, 7). The villagers sleep 8 blocks above the ground, so no golem spawns outside.
     */
    static Plan ironFarm(Opts o) {
        int W = 10, D = 10;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks", glass = M + "glass";
        // kill room: base, walls and floor
        for (int x = 0; x <= 4; x++)
            for (int z = 0; z <= 9; z++)
                for (int y = 0; y <= 6; y++) {
                    boolean inside = x >= 1 && x <= 3 && z >= 1 && z <= 8;
                    if (inside && y >= 4) continue;
                    if (x == 3 && z == 8 && (y == 1 || y == 2)) continue; // hopper chain
                    if (x == 3 && z == 9 && (y == 1 || y == 2)) continue; // chest, glass over it
                    ctx.put(x, y, z, y == 4 && (x == 0 || x == 4) && z >= 2 && z <= 7 ? glass : stone, 1);
                }
        for (int x = 1; x <= 3; x++) ctx.put(x, 3, 8, M + "hopper", 2, St.f(x < 3 ? "px" : "down"));
        ctx.put(3, 2, 8, M + "hopper", 2);
        ctx.put(3, 1, 8, M + "hopper", 2, St.f("pz"));
        ctx.put(3, 1, 9, M + "chest", 2, St.f("pz"));
        ctx.put(3, 2, 9, glass, 2); // a chest opens under glass
        // roof of the kill room, floor of the pod
        for (int x = 0; x <= 9; x++)
            for (int z = 0; z <= 9; z++)
                if (x <= 4 || z >= 2 && z <= 8) ctx.put(x, 7, z, glass, 2);
        for (int z = 1; z <= 8; z++) {
            ctx.put(1, 5, z, M + "oak_wall_sign", 3, St.f("px"), Ex.item(M + "oak_sign"));
            ctx.put(3, 5, z, M + "oak_wall_sign", 3, St.f("nx"), Ex.item(M + "oak_sign"));
            ctx.put(2, 6, z, M + "oak_hanging_sign", 3);
            ctx.put(1, 6, z, M + "lava", 5);
            ctx.put(3, 6, z, M + "lava", 5);
        }
        for (int x = 1; x <= 3; x++) ctx.put(x, 4, 1, M + "water", 4);
        // pod: three beds in glass, open at head height toward the zombie
        for (int x = 5; x <= 9; x++)
            for (int z = 2; z <= 5; z++)
                for (int y = 8; y <= 11; y++) {
                    boolean in = x >= 6 && x <= 8 && z >= 3 && z <= 4;
                    if (in && y <= 10) continue;
                    if (z == 5 && y == 10 && x >= 6 && x <= 8) continue; // the slot the villagers look through
                    ctx.put(x, y, z, glass, y == 11 ? 4 : 3);
                }
        for (int x = 6; x <= 8; x++) {
            ctx.put(x, 8, 3, M + "red_bed", 3, St.bed("pz", false));
            ctx.put(x, 8, 4, M + "red_bed", 3, St.bed("pz", true));
        }
        // the zombie's cell, under leaves so the sun never burns it (and no golem can spawn on top)
        for (int x = 5; x <= 9; x++)
            for (int z = 6; z <= 8; z++) {
                for (int y = 8; y <= 10; y++) {
                    if (x == 7 && z == 7 && y >= 9) continue; // the zombie stands here
                    if (z == 6 && y == 10 && x >= 6 && x <= 8) continue; // the line of sight
                    ctx.put(x, y, z, stone, 3);
                }
                ctx.put(x, 11, z, M + "oak_leaves", 4);
            }
        List<Spawn> spawns = new ArrayList<>();
        for (int x = 6; x <= 8; x++) spawns.add(new Spawn(x, 8, 3, "villager", null));
        spawns.add(new Spawn(7, 9, 7, "zombie", FARM_ZOMBIE));
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(3));
        p.spawns = spawns;
        return p;
    }

    /**
     * Mob farm (dark room): an 18 x 18 dark platform 21 blocks up. Monsters spawn on four raised pads, walk off into the
     * water channels between them, and the water carries them into the 2 x 2 hole in the middle. They fall 21 blocks onto
     * carpets over hoppers and land with almost no health, for one or two hits through the slit at the bottom (lots of
     * XP); what they drop goes into the chest.
     *
     * Platform: floor y = 21 (x, z 1..18), pads y = 22, channels x 9..10 and z 9..10 with water sources at their ends,
     * roof y = 25, walls at 0 and 19. Shaft x, z 9..10 down to carpets at y = 1 over hoppers at y = 0, chest at (11, 0, 9).
     */
    static Plan mobFarm(Opts o) {
        int W = 20, D = 20, F = 21;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks", cob = M + "cobblestone";
        for (int x = 0; x <= 19; x++)
            for (int z = 0; z <= 19; z++) {
                boolean wall = x == 0 || x == 19 || z == 0 || z == 19;
                boolean hole = x >= 9 && x <= 10 && z >= 9 && z <= 10;
                boolean chan = x >= 9 && x <= 10 || z >= 9 && z <= 10;
                if (!hole) ctx.put(x, F, z, cob, 1);
                if (wall) for (int y = F + 1; y <= F + 3; y++) ctx.put(x, y, z, stone, 2);
                else if (!chan) ctx.put(x, F + 1, z, cob, 2);
                ctx.put(x, F + 4, z, stone, 3);
            }
        for (int i : new int[] {9, 10}) {
            ctx.put(i, F + 1, 1, M + "water", 4);
            ctx.put(i, F + 1, 18, M + "water", 4);
            ctx.put(1, F + 1, i, M + "water", 4);
            ctx.put(18, F + 1, i, M + "water", 4);
        }
        // shaft
        for (int y = 0; y < F; y++)
            for (int x = 8; x <= 11; x++)
                for (int z = 8; z <= 11; z++) {
                    boolean in = x >= 9 && x <= 10 && z >= 9 && z <= 10;
                    if (in) continue;
                    if (x == 11 && (z == 9 || z == 10) && y <= 2) continue; // the slit and the chest
                    ctx.put(x, y, z, stone, 1);
                }
        ctx.put(11, 0, 9, M + "chest", 1, St.f("px"));
        ctx.put(11, 0, 10, stone, 1);
        for (int z = 9; z <= 10; z++) {
            ctx.put(11, 1, z, M + "glass", 2);
            ctx.put(11, 2, z, M + "smooth_stone_slab", 2, St.half("bottom")); // half a block open above it: hit them there
        }
        ctx.put(9, 0, 9, M + "hopper", 2, St.f("px"));
        ctx.put(9, 0, 10, M + "hopper", 2, St.f("px"));
        ctx.put(10, 0, 10, M + "hopper", 2, St.f("nz"));
        ctx.put(10, 0, 9, M + "hopper", 2, St.f("px"));
        for (int x = 9; x <= 10; x++)
            for (int z = 9; z <= 10; z++) ctx.put(x, 1, z, M + "red_carpet", 3);
        return Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(11));
    }

    /** {block id, Thai, English} of the crops a crop farm grows. */
    public static final String[][] CROPS = {{"wheat", "ข้าวสาลี", "wheat"}, {"carrots", "แครอท", "carrots"}, {"potatoes", "มันฝรั่ง", "potatoes"}};

    static int cropWidth(Opts o) {
        return o.w == null ? 9 : Math.max(3, Math.min(15, o.w));
    }

    /**
     * Crop farm with a water harvester: rows of wheat, carrots and potatoes on farmland. Press the button and dispensers
     * pour water over the field: it breaks the crops and carries them onto hoppers that fill a chest. Press again and the
     * dispensers take the water back, ready to plant again.
     *
     * x 1..n (walls 0 and n + 1). z 0 = dispensers (dust on top, button at x 0), z 1 = water that keeps the field wet
     * (the dispensers pour above it), z 2..5 = farmland + crops, z 6 = hoppers into the chest at (n + 1, 0, 6), z 7 = wall.
     * variant: null mixed rows, 0 wheat, 1 carrots, 2 potatoes.
     */
    static Plan cropFarm(Opts o) {
        int n = cropWidth(o), W = n + 2, D = 8;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks";
        for (int x = 0; x <= n + 1; x++) {
            boolean wall = x == 0 || x == n + 1;
            ctx.put(x, 0, 0, stone, 1);
            ctx.put(x, 0, 7, stone, 1);
            ctx.put(x, 1, 7, stone, 1);
            if (wall) {
                for (int z = 1; z <= 5; z++) {
                    ctx.put(x, 0, z, stone, 1);
                    ctx.put(x, 1, z, stone, 1);
                }
                ctx.put(x, 1, 0, stone, 1);
                if (x == 0) {
                    ctx.put(0, 0, 6, stone, 1);
                    ctx.put(0, 1, 6, stone, 1);
                } else {
                    ctx.put(x, 0, 6, M + "chest", 2, St.f("px"));
                    ctx.put(x, 1, 6, M + "glass", 2); // holds the water, the chest still opens
                }
                continue;
            }
            ctx.put(x, 0, 1, M + "water", 3);
            for (int z = 2; z <= 5; z++) {
                ctx.put(x, 0, z, M + "farmland", 1);
                int c = o.variant != null ? Math.max(0, Math.min(2, o.variant)) : (z - 2) % 3;
                ctx.put(x, 1, z, M + CROPS[c][0], 4, null, c == 0 ? Ex.item(M + "wheat_seeds") : null);
            }
            ctx.put(x, 0, 6, M + "hopper", 2, St.f("px"));
            ctx.put(x, 1, 0, M + "dispenser", 2, St.f("pz"));
            ctx.put(x, 2, 0, M + "redstone_wire", 4);
        }
        ctx.put(0, 2, 0, M + "stone_button", 4, St.fh("nz", "floor"));
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(0));
        List<Stock> stock = new ArrayList<>();
        for (int x = 1; x <= n; x++) stock.add(new Stock(x, 1, 0, 0, M + "water_bucket", 1, null));
        p.stock = stock;
        return p;
    }

    /**
     * Chicken cooker: three chickens sit on hoppers in a glass pen and lay eggs; the hoppers send the eggs to a
     * dispenser that throws them into the cooking room. A chick that hatches is small enough to walk under the lava, but
     * once it grows up its head touches the lava: it dies on fire, drops cooked chicken onto the slab floor, and the
     * hoppers under the slabs pull it into the chest at the front.
     *
     * Cooking room: x 1..3, z 1..3, hoppers y = 0 into the chest at (3, 0, 0), bottom slabs y = 1, lava y = 2, glass roof
     * y = 3. Dispenser (2, 1, 4) facing nz, fed from the hopper above it. A comparator behind it (2, 1, 5) reads it: as soon
     * as an egg is in, the signal runs through two repeaters into the stone at (3, 1, 4) next to the dispenser, which
     * throws the egg; empty again, the comparator turns off. Pen: hoppers y = 3 at z = 5, chickens on top, glass to y = 6.
     */
    static Plan chickenCooker(Opts o) {
        int W = 5, D = 9;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks", glass = M + "glass";
        for (int x = 0; x <= 4; x++)
            for (int z = 0; z <= 8; z++) {
                boolean cell = x >= 1 && x <= 3 && z >= 1 && z <= 3;
                boolean wallX = x == 0 || x == 4;
                if (z <= 4) {
                    // y = 0: hoppers under the cooking room, the chest at the front
                    if (cell) {
                        String f = z >= 2 ? "nz" : x < 3 ? "px" : "nz";
                        ctx.put(x, 0, z, M + "hopper", 2, St.f(f));
                    } else if (x == 3 && z == 0) {
                        ctx.put(x, 0, z, M + "chest", 2, St.f("nz"));
                    } else ctx.put(x, 0, z, stone, 1);
                    if (cell) {
                        ctx.put(x, 1, z, M + "smooth_stone_slab", 3, St.half("bottom"));
                        ctx.put(x, 2, z, M + "lava", 6);
                    } else if (z == 4) {
                        if (x != 2) {
                            ctx.put(x, 1, z, stone, 1);
                            ctx.put(x, 2, z, stone, 1);
                        }
                    } else {
                        // glass walls to look in
                        ctx.put(x, 1, z, glass, 2);
                        ctx.put(x, 2, z, wallX || z == 0 ? glass : stone, 2);
                    }
                    if (!(x == 2 && z == 4)) ctx.put(x, 3, z, z == 4 ? stone : glass, 7);
                    continue;
                }
                // behind the room: the redstone at y = 1 under a stone ceiling, the pen above it
                ctx.put(x, 0, z, stone, 1);
                if (wallX || z == 8) ctx.put(x, 1, z, stone, 1);
                ctx.put(x, 2, z, stone, 2);
            }
        ctx.put(1, 1, 5, stone, 1);
        ctx.put(3, 1, 4, stone, 1); // powered by the second repeater, it powers the dispenser
        ctx.put(2, 1, 4, M + "dispenser", 3, St.f("nz"));
        ctx.put(2, 1, 5, M + "comparator", 4, St.comparator("pz", false));
        ctx.put(2, 1, 6, M + "repeater", 4, St.repeater("pz", 1));
        ctx.put(2, 1, 7, M + "redstone_wire", 5);
        ctx.put(3, 1, 7, M + "redstone_wire", 5);
        ctx.put(3, 1, 6, M + "redstone_wire", 5);
        ctx.put(3, 1, 5, M + "repeater", 4, St.repeater("nz", 1));
        ctx.put(1, 1, 6, stone, 1);
        ctx.put(1, 1, 7, stone, 1);
        ctx.put(2, 2, 4, M + "hopper", 4, St.f("down"));
        // the pen: hoppers under the chickens, all into the one above the dispenser
        ctx.put(1, 3, 5, M + "hopper", 4, St.f("px"));
        ctx.put(2, 3, 5, M + "hopper", 4, St.f("nz"));
        ctx.put(3, 3, 5, M + "hopper", 4, St.f("nx"));
        ctx.put(2, 3, 4, M + "hopper", 4, St.f("down"));
        for (int x = 0; x <= 4; x++)
            for (int z = 4; z <= 6; z++) {
                if (x == 0 || x == 4 || z == 6) ctx.put(x, 3, z, stone, 4);
                boolean inside = x >= 1 && x <= 3 && z == 5;
                if (!inside) {
                    ctx.put(x, 4, z, glass, 6);
                    ctx.put(x, 5, z, glass, 6);
                }
                ctx.put(x, 6, z, glass, 7);
            }
        List<Spawn> spawns = new ArrayList<>();
        for (int x = 1; x <= 3; x++) spawns.add(new Spawn(x, 4, 5, "chicken", null));
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(3));
        p.spawns = spawns;
        return p;
    }

    /** Job blocks of a trading hall, in order: each villager takes the one in front of it. */
    public static final String[] JOBS = {"lectern", "composter", "smithing_table", "blast_furnace", "cartography_table", "fletching_table", "smoker", "barrel", "loom", "stonecutter"};

    static int hallCells(Opts o) {
        return o.w == null ? 5 : Math.max(2, Math.min(10, o.w));
    }

    /**
     * Villager trading hall: a row of one-block cells, each with a villager and a job block in front of it (librarian,
     * farmer, armorer, ...). The villager can't get out (the job block and a low lintel are in the way), and you trade
     * with it over the job block from the walkway. Glowstone in the roof keeps monsters away.
     *
     * Cells at x = 1, 3, 5 ... (walls between), z = 0 walkway, z = 1 job block (y = 1) under the lintel (y = 3),
     * z = 2 the villager, z = 3 back wall, roof y = 3.
     */
    static Plan tradingHall(Opts o) {
        int n = hallCells(o), W = 2 * n + 1, D = 4;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks", wood = M + "spruce_planks";
        for (int x = 0; x < W; x++) {
            boolean cellX = x % 2 == 1;
            for (int z = 0; z < D; z++) ctx.put(x, 0, z, z == 0 ? wood : stone, 1);
            ctx.put(x, 1, 3, stone, 1);
            ctx.put(x, 2, 3, stone, 1);
            if (!cellX) for (int z = 1; z <= 2; z++) {
                ctx.put(x, 1, z, stone, 1);
                ctx.put(x, 2, z, stone, 1);
            }
            for (int z = 1; z <= 3; z++) ctx.put(x, 3, z, cellX && z == 2 ? M + "glowstone" : stone, 3);
            if (cellX) {
                String job = M + JOBS[(x / 2) % JOBS.length];
                St st = job.endsWith("composter") || job.endsWith("_table") ? null : St.f("nz");
                ctx.put(x, 1, 1, job, 2, st);
            }
        }
        List<Spawn> spawns = new ArrayList<>();
        for (int i = 0; i < n; i++) spawns.add(new Spawn(2 * i + 1, 1, 2, "villager", null));
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(0));
        p.spawns = spawns;
        return p;
    }

    static int hives(Opts o) {
        return o.w == null ? 3 : Math.max(1, Math.min(6, o.w));
    }

    /**
     * Honey farm: bees fly between the flowers and their hives. An observer on top of each hive sees its honey level
     * change, the dust powers the dispenser next to the hive, and once the hive is full the shears in the dispenser take
     * its honeycomb (no angry bees): it drops out of the front of the hive onto the hoppers that fill the chest.
     *
     * Module i at x0 = 3i + 1: z = 3 dispenser (x0, y 2, faces the hive), beehive (x0 + 1, y 2, faces the flowers),
     * observer above the hive looking down, dust on it and on the stone above the dispenser. z = 2 hoppers (y = 1) into
     * the chest at (3n + 1, 1, 2), z = 0..1 grass and flowers, z = 4 back wall.
     */
    static Plan honeyFarm(Opts o) {
        int n = hives(o), W = 3 * n + 2, D = 5;
        Ctx ctx = new Ctx();
        String stone = M + "stone_bricks";
        String[] flowers = {"dandelion", "poppy", "cornflower", "oxeye_daisy", "allium", "azure_bluet"};
        for (int x = 0; x < W; x++) {
            boolean wall = x == 0 || x == W - 1;
            ctx.put(x, 0, 0, M + "grass_block", 1);
            ctx.put(x, 0, 1, M + "grass_block", 1);
            if (!wall) {
                ctx.put(x, 1, 0, M + flowers[x % flowers.length], 5);
                ctx.put(x, 1, 1, M + flowers[(x + 3) % flowers.length], 5);
            }
            for (int z = 2; z <= 4; z++) ctx.put(x, 0, z, stone, 1);
            for (int y = 1; y <= 3; y++) ctx.put(x, y, 4, stone, 1);
            if (x == 0) for (int y = 1; y <= 3; y++) {
                ctx.put(x, y, 2, stone, 1);
                ctx.put(x, y, 3, stone, 1);
            } else if (x == W - 1) {
                ctx.put(x, 1, 2, M + "chest", 2, St.f("nz"));
                for (int y = 1; y <= 3; y++) ctx.put(x, y, 3, stone, 1);
            } else ctx.put(x, 1, 2, M + "hopper", 2, St.f("px"));
        }
        List<Stock> stock = new ArrayList<>();
        List<Spawn> spawns = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            int x0 = 3 * i + 1;
            for (int x = x0; x <= x0 + 2; x++) ctx.put(x, 1, 3, stone, 1);
            ctx.put(x0, 2, 3, M + "dispenser", 2, St.f("px"));
            ctx.put(x0 + 1, 2, 3, M + "beehive", 2, St.f("nz"));
            ctx.put(x0 + 2, 2, 3, stone, 2);
            ctx.put(x0, 3, 3, stone, 3);
            ctx.put(x0 + 1, 3, 3, M + "observer", 3, St.f("down")); // watches the hive, signal up into the dust
            ctx.put(x0, 4, 3, M + "redstone_wire", 4); // powers the stone under it, which powers the dispenser
            ctx.put(x0 + 1, 4, 3, M + "redstone_wire", 4);
            stock.add(new Stock(x0, 2, 3, 0, M + "shears", 1, null));
            spawns.add(new Spawn(x0, 2, 1, "bee", null));
            spawns.add(new Spawn(x0 + 2, 2, 0, "bee", null));
        }
        Plan p = Gen.finalize(ctx, W, D, Base.of().fill(M + "stone").door(1));
        p.stock = stock;
        p.spawns = spawns;
        return p;
    }

    public static Plan generate(Opts o) {
        return switch (o.type) {
            case "smelter" -> smelter(o);
            case "lamp" -> lampFloor(o);
            case "canefarm" -> caneFarm(o);
            case "supersmelter" -> superSmelter(o);
            case "music" -> songPlayer(o);
            case "fruitfarm" -> fruitFarm(o);
            case "cobblegen" -> cobbleGen(o);
            case "flyingmachine" -> flyingMachine(o);
            case "sorter" -> itemSorter(o);
            case "ironfarm" -> ironFarm(o);
            case "mobfarm" -> mobFarm(o);
            case "cropfarm" -> cropFarm(o);
            case "chickencooker" -> chickenCooker(o);
            case "tradinghall" -> tradingHall(o);
            case "honeyfarm" -> honeyFarm(o);
            case "bamboofarm" -> bambooFarm(o);
            case "cactusfarm" -> cactusFarm(o);
            default -> autoDoor(o);
        };
    }
}
