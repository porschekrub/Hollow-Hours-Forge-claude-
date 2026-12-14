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
    static BlockPos music, cane, smelter;
    static Gen.Plan musicPlan, canePlan, smelterPlan;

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
            BlockState s = Block.updateFromNeighbourShapes(want, l, w);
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
        musicPlan = plan("music", 0, null);
        canePlan = plan("canefarm", null, 7);
        smelterPlan = plan("supersmelter", null, 4);
        place(l, music, musicPlan);
        place(l, cane, canePlan);
        place(l, smelter, smelterPlan);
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

    static void verify(ServerLevel l) {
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
    }
}
