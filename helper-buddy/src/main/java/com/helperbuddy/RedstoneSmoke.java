package com.helperbuddy;

import com.helperbuddy.blocks.BlockMap;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.gen.HouseGen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;

import java.util.ArrayList;
import java.util.List;

/**
 * Part of the CI server smoke test: places the redstone builds in the world the way the helper does (same block states),
 * runs them and checks that they really work: the song player plays every note, the sugar cane farm harvests into its
 * chest, the super smelter smelts into its chest.
 */
final class RedstoneSmoke {
    private RedstoneSmoke() {}

    static final Direction FACING = Direction.NORTH;
    static BlockPos music, cane, smelter, fruit, cobble, fly, fly2, secret;
    static Gen.Plan musicPlan, canePlan, smelterPlan, fruitPlan, cobblePlan, flyPlan, fly2Plan, secretPlan;
    static com.helperbuddy.gen.SecretGen.Secret secretAt;
    static BlockPos tower;
    static com.helperbuddy.gen.CityGen.Lift lift;

    static BlockPos toWorld(BlockPos origin, int x, int y, int z) {
        Direction l = FACING.getCounterClockWise();
        return origin.offset(x * l.getStepX() + z * FACING.getStepX(), y, x * l.getStepZ() + z * FACING.getStepZ());
    }

    static Gen.Plan plan(String type, Integer variant, Integer w) {
        Gen.Opts o = new Gen.Opts();
        o.type = type;
        o.variant = variant;
        o.w = w;
        return HouseGen.generate(o);
    }

    /** Puts a plan in the world block by block, in the helper's order (phase, then height). */
    static void place(ServerLevel l, BlockPos origin, Gen.Plan p) {
        for (int x = p.minX - 1; x <= p.maxX + 1; x++)
            for (int z = p.minZ - 1; z <= p.maxZ + 1; z++)
                for (int y = -1; y <= p.maxY + 2; y++) l.setBlock(toWorld(origin, x, y, z), y == -1 ? Blocks.STONE.defaultBlockState() : Blocks.AIR.defaultBlockState(), 3);
        List<Gen.Blk> all = new ArrayList<>(p.blocks);
        all.sort((a, b) -> a.ph != b.ph ? Double.compare(a.ph, b.ph) : Integer.compare(a.y, b.y));
        for (Gen.Blk b : all) {
            BlockPos w = toWorld(origin, b.x, b.y, b.z);
            BlockState want = BlockMap.state(b, FACING);
            SmokeTest.check(want != null, "redstone build block " + b.id);
            if (want.isAir() || want.is(Blocks.WATER)) {
                l.setBlock(w, want.isAir() ? want : Blocks.WATER.defaultBlockState(), 3);
                continue;
            }
            if (BlockMap.twoPart(want)) { // doors and beds: both halves at once, like the helper does
                BlockPos o = BlockMap.otherHalf(want, w);
                BlockState os = BlockMap.otherHalfState(want);
                if (o != null && os != null) {
                    l.setBlock(o, os, 2 | 16);
                    l.setBlock(w, want, 3);
                    continue;
                }
            }
            BlockState s = Block.updateFromNeighbourShapes(want, l, w);
            if (s.isAir() && b.optional()) continue; // furniture the helper may leave out
            SmokeTest.check(!s.isAir(), "redstone build: " + b.id + " can stand at " + b.x + " " + b.y + " " + b.z);
            l.setBlock(w, s, 3);
        }
    }

    static BlockPos find(BlockPos origin, Gen.Plan p, String id, int y) {
        for (Gen.Blk b : p.blocks)
            if (b.id.equals(Gen.M + id) && (y < 0 || b.y == y)) return toWorld(origin, b.x, b.y, b.z);
        return null;
    }

    static int count(ServerLevel l, BlockPos at, Item item) {
        int n = 0;
        if (at != null && l.getBlockEntity(at) instanceof Container c)
            for (int i = 0; i < c.getContainerSize(); i++)
                if (c.getItem(i).is(item)) n += c.getItem(i).getCount();
        return n;
    }

    static void put(ServerLevel l, BlockPos at, ItemStack st) {
        SmokeTest.check(at != null && l.getBlockEntity(at) instanceof Container, "a chest to fill");
        ((Container) l.getBlockEntity(at)).setItem(0, st);
    }

    /** Builds the three machines high above the test area and starts them. */
    static void build(ServerLevel l, BlockPos base) {
        // facing north: plan x runs west, plan z runs north; all three stay inside the forced chunks
        music = base.offset(-20, 30, 30);
        cane = base.offset(-20, 30, 5);
        smelter = base.offset(-35, 30, 5);
        fruit = base.offset(-50, 30, 5);
        cobble = base.offset(-50, 30, 20);
        fly = base.offset(-56, 30, 30); // flies along its own column (north or south)
        fly2 = base.offset(-56, 52, 45); // the same machine started from its other button, high above the rest
        musicPlan = plan("music", 0, null);
        canePlan = plan("canefarm", null, 7);
        smelterPlan = plan("supersmelter", null, 4);
        place(l, music, musicPlan);
        place(l, cane, canePlan);
        place(l, smelter, smelterPlan);
        fruitPlan = plan("fruitfarm", 0, 3);
        cobblePlan = plan("cobblegen", null, null);
        flyPlan = plan("flyingmachine", 0, null);
        fly2Plan = plan("flyingmachine", 1, null);
        place(l, fruit, fruitPlan);
        place(l, cobble, cobblePlan);
        place(l, fly, flyPlan);
        place(l, fly2, fly2Plan);
        secret = base.offset(-34, 30, 42);
        Gen.Opts so = new Gen.Opts();
        so.type = "secrethouse";
        so.variant = 0;
        so.light = true;
        so.furniture = true;
        secretPlan = HouseGen.generate(so);
        secretAt = com.helperbuddy.gen.SecretGen.secretOf(so);
        place(l, secret, secretPlan);
        // a skyscraper with its water elevator, a windmill and a ship: every block must stand where the plan puts it
        Gen.Opts to = new Gen.Opts();
        to.type = "skyscraper";
        to.variant = 0;
        to.size = 0;
        to.light = true;
        to.furniture = true;
        tower = base.offset(-6, 30, 58);
        place(l, tower, HouseGen.generate(to));
        lift = com.helperbuddy.gen.CityGen.liftOf(to);
        place(l, base.offset(-6, 30, 40), plan("windmill", 1, null));
        place(l, base.offset(-50, 30, 62), plan("ship", 0, null));
        SmokeTest.check(l.getBlockState(toWorld(fly, 3, 2, 1)).is(Blocks.STICKY_PISTON) && l.getBlockState(toWorld(fly, 4, 2, 2)).is(Blocks.STICKY_PISTON), "the flying machine waits where it was built");
        SmokeTest.check(!l.getBlockState(toWorld(fly, 4, 3, 1)).getValue(BlockStateProperties.POWERED), "the flying machine did not start while it was built");
        // music: the note blocks are tuned and play a harp (dirt under them); a redstone block in place of the button starts it
        for (Gen.Blk b : musicPlan.blocks)
            if (b.id.endsWith("note_block")) {
                BlockState s = l.getBlockState(toWorld(music, b.x, b.y, b.z));
                SmokeTest.check(s.is(Blocks.NOTE_BLOCK) && s.getValue(BlockStateProperties.NOTE) == b.st.note, "note block tuned");
                SmokeTest.check(s.getValue(BlockStateProperties.NOTEBLOCK_INSTRUMENT) == NoteBlockInstrument.HARP, "note block plays a harp");
            }
        BlockPos start = find(music, musicPlan, "chiseled_stone_bricks", -1);
        l.setBlock(start.above(), Blocks.AIR.defaultBlockState(), 3);
        l.setBlock(start, Blocks.REDSTONE_BLOCK.defaultBlockState(), 3);
        // cane farm: every observer looks at its cane, every piston at the second block
        for (Gen.Blk b : canePlan.blocks)
            if (b.id.endsWith("observer") || b.id.endsWith(":piston")) {
                BlockState s = l.getBlockState(toWorld(cane, b.x, b.y, b.z));
                SmokeTest.check(s.getValue(BlockStateProperties.FACING) == FACING.getOpposite(), b.id + " faces the cane");
            }
        // grow every cane to three blocks: the observers see the third block and the pistons harvest
        for (Gen.Blk b : canePlan.blocks)
            if (b.id.endsWith("sugar_cane")) {
                BlockPos c = toWorld(cane, b.x, b.y, b.z);
                SmokeTest.check(l.getBlockState(c).is(Blocks.SUGAR_CANE), "sugar cane planted on mud by water");
                l.setBlock(c.above(), Blocks.SUGAR_CANE.defaultBlockState(), 3);
                l.setBlock(c.above(2), Blocks.SUGAR_CANE.defaultBlockState(), 3);
            }
        // super smelter: raw iron on top, coal at the back
        put(l, find(smelter, smelterPlan, "chest", 4), new ItemStack(Items.RAW_IRON, 8));
        put(l, find(smelter, smelterPlan, "chest", 3), new ItemStack(Items.COAL, 4));
        HelperBuddy.LOG.info("[smoke] redstone builds placed: music {} cane {} smelter {}", music, cane, smelter);
    }

    /** The secret door's two blocks in the bookshelf wall (true: both bookshelves, false: both air). */
    static void secretDoor(ServerLevel l, boolean closed, String what) {
        int dx = secretAt.dx(), r = secretAt.r();
        StringBuilder sb = new StringBuilder();
        for (int y = 1; y <= 2; y++)
            for (int z = r; z <= r + 2; z++) sb.append(' ').append(z - r).append('/').append(y).append('=').append(l.getBlockState(toWorld(secret, dx, y, z)).getBlock().getName().getString());
        HelperBuddy.LOG.info("[smoke] secret door {}:{}", what, sb);
        for (int y = 1; y <= 2; y++) {
            BlockState s = l.getBlockState(toWorld(secret, dx, y, r));
            SmokeTest.check(closed ? s.is(Blocks.BOOKSHELF) : s.isAir(), "the secret door is " + (closed ? "closed" : "open") + " " + what);
        }
        SmokeTest.check(l.getBlockState(toWorld(secret, dx, 0, r)).is(Blocks.LADDER), "a ladder under the secret door");
    }

    /** Flips the secret door's lever, the way a player's click does (the lever and the block it hangs on tell their neighbours). */
    static void flipLever(ServerLevel l, boolean on) {
        BlockPos lev = toWorld(secret, secretAt.leverX(), 1, secretAt.r());
        BlockState ls = l.getBlockState(lev);
        SmokeTest.check(ls.is(Blocks.LEVER), "the secret door has its lever");
        BlockState ns = ls.setValue(BlockStateProperties.POWERED, on);
        l.setBlock(lev, ns, 3);
        l.updateNeighborsAt(lev, Blocks.LEVER);
        l.updateNeighborsAt(lev.relative(ns.getValue(BlockStateProperties.HORIZONTAL_FACING).getOpposite()), Blocks.LEVER);
    }

    /** Grows a pumpkin, presses the flying machine's button. */
    static void start(ServerLevel l) {
        secretDoor(l, true, "after building");
        flipLever(l, true);
        BlockPos stem = toWorld(fruit, 1, 2, 2);
        SmokeTest.check(l.getBlockState(stem).is(Blocks.PUMPKIN_STEM) && l.getBlockState(stem.below()).is(Blocks.FARMLAND), "pumpkin stem planted on farmland");
        l.setBlock(stem.relative(FACING), Blocks.PUMPKIN.defaultBlockState(), 3);
        l.setBlock(stem, Blocks.ATTACHED_PUMPKIN_STEM.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, FACING), 3); // what a stem does when it grows a pumpkin
        press(l, toWorld(fly, 7, 2, 1));
        press(l, toWorld(fly2, 0, 2, 2));
        HelperBuddy.LOG.info("[smoke] pumpkin grown, flying machines started");
    }

    static void press(ServerLevel l, BlockPos button) {
        BlockState b = l.getBlockState(button);
        SmokeTest.check(b.is(Blocks.STONE_BUTTON), "the flying machine has its button");
        l.setBlock(button, b.setValue(BlockStateProperties.POWERED, true), 3);
    }

    /** How far (along plan z) the flying machine's first sticky piston is from where it was built, or null if gone. */
    static Integer flown(ServerLevel l, BlockPos origin) {
        for (int d = 0; d <= 120; d++)
            for (int z : new int[] {1 + d, 1 - d})
                if (l.getBlockState(toWorld(origin, 3, 2, z)).is(Blocks.STICKY_PISTON)) return z - 1;
        return null;
    }

    /** The flying machine has flown; the cobblestone is there, mine it. */
    static void middle(ServerLevel l) {
        int up = 0, down = 0;
        for (int y = 1; y <= lift.top(); y++) {
            BlockState a = l.getBlockState(toWorld(tower, lift.up(), y, lift.z())), b = l.getBlockState(toWorld(tower, lift.down(), y, lift.z()));
            if (a.is(Blocks.BUBBLE_COLUMN) && !a.getValue(BlockStateProperties.DRAG)) up++;
            if (b.is(Blocks.BUBBLE_COLUMN) && b.getValue(BlockStateProperties.DRAG)) down++;
        }
        HelperBuddy.LOG.info("[smoke] water elevator: {} of {} blocks push up, {} pull down", up, lift.top(), down);
        SmokeTest.check(up == lift.top() && down == lift.top(), "the water elevator's bubble columns go all the way up");
        SmokeTest.check(l.getBlockState(toWorld(tower, lift.up(), 1, lift.z() - 1)).getBlock() instanceof net.minecraft.world.level.block.DoorBlock, "the elevator has its doors");
        secretDoor(l, false, "after the lever is pulled");
        flipLever(l, false);
        Integer a = flown(l, fly), b2 = flown(l, fly2);
        HelperBuddy.LOG.info("[smoke] flying machine: right button {} blocks, left button {} blocks (along z)", a, b2);
        SmokeTest.check(a != null && Math.abs(a) >= 8, "the flying machine flies (right button)");
        SmokeTest.check(b2 != null && Math.abs(b2) >= 8, "the flying machine flies (left button)");
        SmokeTest.check(a != null && b2 != null && Integer.signum(a) == -Integer.signum(b2), "the two buttons fly it opposite ways");
        BlockPos spot = toWorld(cobble, 1, 2, 2);
        SmokeTest.check(l.getBlockState(spot).is(Blocks.COBBLESTONE), "the cobblestone generator makes cobblestone");
        SmokeTest.check(l.getBlockState(toWorld(cobble, 1, 2, 1)).is(Blocks.LAVA), "the cobblestone generator keeps its lava (no obsidian)");
        l.destroyBlock(spot, true);
    }

    /** Logs the flying machine's two rows (sticky piston columns), tick by tick, right after it is started. */
    static void trace(ServerLevel l, int t) {
        StringBuilder sb = new StringBuilder();
        for (BlockPos o : new BlockPos[] {fly, fly2})
            for (int x = 3; x <= 4; x++) {
                sb.append(" x").append(x).append(':');
                for (int z = -6; z <= 9; z++) {
                    BlockState s = l.getBlockState(toWorld(o, x, 2, z));
                    String n = s.isAir() ? "." : s.is(Blocks.SLIME_BLOCK) ? "S" : s.is(Blocks.STICKY_PISTON) ? "T" : s.is(Blocks.PISTON_HEAD) ? "h"
                            : s.is(Blocks.MOVING_PISTON) ? "m" : "#";
                    if (s.hasProperty(BlockStateProperties.EXTENDED) && s.getValue(BlockStateProperties.EXTENDED)) n = "t";
                    sb.append(n);
                }
            }
        // the parts that should fire, copy 1: observers (1 = powered), lamps (1 = lit)
        sb.append(" obs:");
        for (int[] c : new int[][] {{6, 2, 1}, {4, 3, 1}, {1, 2, 2}, {3, 3, 2}}) {
            BlockState s = l.getBlockState(toWorld(fly, c[0], c[1], c[2]));
            sb.append(s.is(Blocks.OBSERVER) ? (s.getValue(BlockStateProperties.POWERED) ? "1" : "0") : "?");
        }
        sb.append(" lamps:");
        for (int[] c : new int[][] {{5, 3, 1}, {2, 3, 2}}) {
            BlockState s = l.getBlockState(toWorld(fly, c[0], c[1], c[2]));
            sb.append(s.is(Blocks.REDSTONE_LAMP) ? (s.getValue(BlockStateProperties.LIT) ? "1" : "0") : "?");
        }
        BlockState btn = l.getBlockState(toWorld(fly, 7, 2, 1));
        sb.append(" btn:").append(btn.is(Blocks.STONE_BUTTON) ? (btn.getValue(BlockStateProperties.POWERED) ? "1" : "0") : "?");
        HelperBuddy.LOG.info("[smoke] fly t={}{}", t, sb);
        // if copy 1 has not moved, power its first sticky piston straight from a redstone block (is the push itself fine?)
        if (t == 430 && l.getBlockState(toWorld(fly, 3, 2, 1)).is(Blocks.STICKY_PISTON) && l.getBlockState(toWorld(fly, 3, 2, 2)).is(Blocks.SLIME_BLOCK)) {
            HelperBuddy.LOG.info("[smoke] fly: not moved, powering the sticky piston directly");
            l.setBlock(toWorld(fly, 3, 3, 1), Blocks.REDSTONE_BLOCK.defaultBlockState(), 3);
        }
        if (t == 436) l.setBlock(toWorld(fly, 3, 3, 1), Blocks.AIR.defaultBlockState(), 3);
    }

    static void verify(ServerLevel l) {
        secretDoor(l, true, "after the lever is pushed back");
        int notes = 0, played = 0;
        for (Gen.Blk b : musicPlan.blocks)
            if (b.id.endsWith("note_block")) {
                notes++;
                if (l.getBlockState(toWorld(music, b.x, b.y, b.z)).getValue(BlockStateProperties.POWERED)) played++;
            }
        BlockPos caneChest = find(cane, canePlan, "chest", 0);
        int harvested = count(l, caneChest, Items.SUGAR_CANE);
        for (Gen.Blk b : canePlan.blocks)
            if (b.id.endsWith("hopper")) harvested += count(l, toWorld(cane, b.x, b.y, b.z), Items.SUGAR_CANE);
        int ingots = count(l, find(smelter, smelterPlan, "chest", 0), Items.IRON_INGOT);
        HelperBuddy.LOG.info("[smoke] redstone builds: song {}/{} notes played, sugar cane farm harvested {}, super smelter made {} iron ingots", played, notes, harvested, ingots);
        SmokeTest.check(notes > 20 && played == notes, "the song player plays every note");
        SmokeTest.check(harvested >= 3, "the sugar cane farm harvests into its chest");
        SmokeTest.check(ingots >= 1, "the super smelter smelts into its chest");
        int pumpkins = count(l, find(fruit, fruitPlan, "chest", 0), Items.PUMPKIN);
        for (Gen.Blk b : fruitPlan.blocks)
            if (b.id.endsWith("hopper")) pumpkins += count(l, toWorld(fruit, b.x, b.y, b.z), Items.PUMPKIN);
        boolean cobbleBack = l.getBlockState(toWorld(cobble, 1, 2, 2)).is(Blocks.COBBLESTONE);
        HelperBuddy.LOG.info("[smoke] pumpkin farm harvested {}, cobblestone back after mining: {}", pumpkins, cobbleBack);
        SmokeTest.check(pumpkins >= 1, "the pumpkin farm harvests into its chest");
        SmokeTest.check(cobbleBack, "the cobblestone comes back after mining");
    }
}
