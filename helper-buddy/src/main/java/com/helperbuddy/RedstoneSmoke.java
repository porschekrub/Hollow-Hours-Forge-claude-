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
    static BlockPos music, cane, smelter, fruit, cobble, fly, fly2, secret, sorter, iron, mobs, crops, cooker, hall, honey;
    static Gen.Plan musicPlan, canePlan, smelterPlan, fruitPlan, cobblePlan, flyPlan, fly2Plan, secretPlan, sorterPlan, ironPlan, mobPlan, cropPlan, cookerPlan, hallPlan, honeyPlan;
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
            BlockState s = want.getBlock() instanceof net.minecraft.world.level.block.ObserverBlock ? want : Block.updateFromNeighbourShapes(want, l, w);
            if (s.isAir() && b.optional()) continue; // furniture the helper may leave out
            SmokeTest.check(!s.isAir(), "redstone build: " + b.id + " can stand at " + b.x + " " + b.y + " " + b.z);
            l.setBlock(w, s, 3);
        }
        if (p.stock != null) com.helperbuddy.brain.BuildJob.stock(l, p, c -> toWorld(origin, c[0], c[1], c[2]));
        if (p.spawns != null) com.helperbuddy.brain.BuildJob.spawn(l, p, c -> toWorld(origin, c[0], c[1], c[2]));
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
        SmokeTest.check(l.getBlockState(toWorld(fly, 3, 2, 2)).is(Blocks.STICKY_PISTON) && l.getBlockState(toWorld(fly, 2, 2, 3)).is(Blocks.STICKY_PISTON), "the flying machine waits where it was built");
        SmokeTest.check(!l.getBlockState(toWorld(fly, 3, 2, 1)).getValue(BlockStateProperties.POWERED), "the flying machine did not start while it was built");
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
        // item sorter with three slots: 30 cobblestone, then 30 dirt; the first two filters learn them
        sorter = base.offset(-22, 44, 48);
        sorterPlan = plan("sorter", null, 3);
        place(l, sorter, sorterPlan);
        BlockPos in = find(sorter, sorterPlan, "chest", 4);
        put(l, in, new ItemStack(Items.COBBLESTONE, 30));
        ((Container) l.getBlockEntity(in)).setItem(1, new ItemStack(Items.DIRT, 30));
        for (int x = 0; x < 3; x++) {
            BlockPos f = toWorld(sorter, x, 2, 1);
            SmokeTest.check(l.getBlockEntity(f) instanceof Container c && c.getItem(0).isEmpty() && c.getItem(4).is(Items.STICK) && c.getItem(4).hasCustomHoverName(),
                    "the item sorter's filters hold their named sticks");
            SmokeTest.check(l.getBlockState(toWorld(sorter, x, 0, 1)).is(Blocks.REDSTONE_WALL_TORCH) && l.getBlockState(toWorld(sorter, x, 1, 1)).getValue(BlockStateProperties.ENABLED) == false,
                    "the item sorter's torches lock the hoppers under the filters");
        }
        // the three farms, high above everything else
        iron = base.offset(-10, 70, 20);
        mobs = base.offset(-25, 70, 40);
        crops = base.offset(-50, 70, 40);
        ironPlan = plan("ironfarm", null, null);
        mobPlan = plan("mobfarm", null, null);
        cropPlan = plan("cropfarm", null, null);
        place(l, iron, ironPlan);
        place(l, mobs, mobPlan);
        place(l, crops, cropPlan);
        // the test world is peaceful, which removes every monster: swap the farm's zombie for one that stays
        for (var z : l.getEntitiesOfClass(net.minecraft.world.entity.monster.Zombie.class, box(iron, -2, -2, -2, 12, 14, 12))) {
            BlockPos at = z.blockPosition();
            z.discard();
            stayingZombie(l, at, com.helperbuddy.brain.BuildJob.FARM_TAG);
        }
        for (int z = 1; z <= 8; z++) {
            SmokeTest.check(l.getBlockState(toWorld(iron, 1, 6, z)).is(Blocks.LAVA) && l.getBlockState(toWorld(iron, 3, 6, z)).is(Blocks.LAVA), "the iron farm's lava stays on its signs");
            SmokeTest.check(l.getBlockState(toWorld(iron, 2, 6, z)).getBlock() instanceof net.minecraft.world.level.block.CeilingHangingSignBlock, "the iron farm's hanging signs hold the lava apart");
        }
        SmokeTest.check(farmFolk(l, net.minecraft.world.entity.npc.Villager.class) == 3 && farmFolk(l, net.minecraft.world.entity.monster.Zombie.class) == 1, "the iron farm has its three villagers and its zombie");
        for (Gen.Blk b : cropPlan.blocks)
            if (l.getBlockState(toWorld(crops, b.x, b.y, b.z)).getBlock() instanceof net.minecraft.world.level.block.CropBlock cb) {
                BlockPos c = toWorld(crops, b.x, b.y, b.z);
                SmokeTest.check(l.getBlockState(c.below()).is(Blocks.FARMLAND), "crops planted on farmland");
                l.setBlock(c, cb.getStateForAge(cb.getMaxAge()), 2); // grown
            }
        for (int x = 1; x <= 9; x++)
            SmokeTest.check(l.getBlockEntity(toWorld(crops, x, 1, 0)) instanceof Container c && c.getItem(0).is(Items.WATER_BUCKET), "the crop farm's dispensers hold water");
        buildBatchB(l, base);
        buildBatchC(l, base);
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
        press(l, toWorld(fly, 3, 2, 0));
        press(l, toWorld(fly2, 2, 2, 0));
        HelperBuddy.LOG.info("[smoke] pumpkin grown, flying machines started");
        startFarms(l);
    }

    static void press(ServerLevel l, BlockPos button) {
        BlockState b = l.getBlockState(button);
        SmokeTest.check(b.is(Blocks.STONE_BUTTON), "the flying machine has its button");
        l.setBlock(button, b.setValue(BlockStateProperties.POWERED, true), 3);
    }

    /** How far (along plan z) the flying machine's forward sticky piston is from where it was built, or null if gone. */
    static Integer flown(ServerLevel l, BlockPos origin, int x) {
        for (int d = 0; d <= 120; d++)
            for (int z : new int[] {2 + d, 2 - d})
                if (l.getBlockState(toWorld(origin, x, 2, z)).is(Blocks.STICKY_PISTON)) return z - 2;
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
        Integer a = flown(l, fly, 3), b2 = flown(l, fly2, 2);
        HelperBuddy.LOG.info("[smoke] flying machine: {} blocks, mirrored copy {} blocks (along z)", a, b2);
        SmokeTest.check(a != null && a >= 8, "the flying machine flies forward");
        SmokeTest.check(b2 != null && b2 >= 8, "the mirrored flying machine flies forward");
        BlockPos spot = toWorld(cobble, 1, 2, 2);
        SmokeTest.check(l.getBlockState(spot).is(Blocks.COBBLESTONE), "the cobblestone generator makes cobblestone");
        SmokeTest.check(l.getBlockState(toWorld(cobble, 1, 2, 1)).is(Blocks.LAVA), "the cobblestone generator keeps its lava (no obsidian)");
        l.destroyBlock(spot, true);
        middleFarms(l);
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
        // item sorter: each kind in its own barrel (or on its way there), nothing of the other kind
        Item[] kinds = {Items.COBBLESTONE, Items.DIRT};
        StringBuilder sb = new StringBuilder();
        boolean[] learned = new boolean[2], sorted = new boolean[2];
        for (int x = 0; x < 2; x++) {
            Item mine = kinds[x], other = kinds[1 - x];
            BlockPos barrel = toWorld(sorter, x, 1, 0), under = toWorld(sorter, x, 1, 1), filter = toWorld(sorter, x, 2, 1);
            int got = count(l, barrel, mine) + count(l, under, mine), wrong = count(l, barrel, other) + count(l, under, other);
            Container fc = (Container) l.getBlockEntity(filter);
            sb.append(" slot ").append(x).append(": filter ").append(fc.getItem(0)).append(", sorted ").append(got).append(", wrong ").append(wrong)
                    .append(", torch lit ").append(l.getBlockState(toWorld(sorter, x, 0, 1)).getOptionalValue(BlockStateProperties.LIT).orElse(null))
                    .append(", repeater on ").append(l.getBlockState(toWorld(sorter, x, 0, 3)).getOptionalValue(BlockStateProperties.POWERED).orElse(null))
                    .append(", dust ").append(l.getBlockState(toWorld(sorter, x, 2, 3)).getOptionalValue(BlockStateProperties.POWER).orElse(-1))
                    .append("/").append(l.getBlockState(toWorld(sorter, x, 1, 4)).getOptionalValue(BlockStateProperties.POWER).orElse(-1));
            learned[x] = fc.getItem(0).is(mine);
            sorted[x] = got >= 5 && wrong == 0;
        }
        sb.append(", end chest ").append(count(l, toWorld(sorter, 3, 3, 1), Items.COBBLESTONE)).append(" cobble ").append(count(l, toWorld(sorter, 3, 3, 1), Items.DIRT)).append(" dirt");
        HelperBuddy.LOG.info("[smoke] item sorter:{}", sb);
        for (int x = 0; x < 2; x++) {
            SmokeTest.check(learned[x], "the item sorter's filter " + x + " learned its kind");
            SmokeTest.check(sorted[x], "the item sorter sorts kind " + x + " into its barrel");
        }
        verifyFarms(l);
    }

    /** The creatures the iron farm brought, of one kind, around the farm. */
    static int farmFolk(ServerLevel l, Class<? extends net.minecraft.world.entity.Mob> kind) {
        return l.getEntitiesOfClass(kind, box(iron, -2, -2, -2, 12, 14, 12), e -> e.getTags().contains(com.helperbuddy.brain.BuildJob.FARM_TAG) && e.isAlive()).size();
    }

    /** World box around plan cells x0..x1, y0..y1, z0..z1 of a build. */
    static net.minecraft.world.phys.AABB box(BlockPos origin, int x0, int y0, int z0, int x1, int y1, int z1) {
        BlockPos a = toWorld(origin, x0, y0, z0), b = toWorld(origin, x1, y1, z1);
        return new net.minecraft.world.phys.AABB(Math.min(a.getX(), b.getX()), Math.min(a.getY(), b.getY()), Math.min(a.getZ(), b.getZ()),
                Math.max(a.getX(), b.getX()) + 1, Math.max(a.getY(), b.getY()) + 1, Math.max(a.getZ(), b.getZ()) + 1);
    }

    /** Presses (or lets go of) the crop farm's button. */
    static void cropButton(ServerLevel l, boolean on) {
        BlockPos b = toWorld(crops, 0, 2, 0);
        BlockState s = l.getBlockState(b);
        SmokeTest.check(s.is(Blocks.STONE_BUTTON), "the crop farm has its button");
        l.setBlock(b, s.setValue(BlockStateProperties.POWERED, on), 3);
        l.updateNeighborsAt(b, s.getBlock());
        l.updateNeighborsAt(b.below(), s.getBlock());
    }

    /** A golem in the iron farm's kill room, a zombie in the mob farm's water, and the crop farm's button. */
    static void startFarms(ServerLevel l) {
        BlockPos g = toWorld(iron, 2, 4, 3);
        var golem = net.minecraft.world.entity.EntityType.IRON_GOLEM.create(l);
        golem.moveTo(g.getX() + 0.5, g.getY(), g.getZ() + 0.5, 0f, 0f);
        golem.setPersistenceRequired();
        l.addFreshEntity(golem);
        BlockPos z = toWorld(mobs, 9, 22, 2);
        stayingZombie(l, z, "smoke_mobfarm");
        cropButton(l, true);
        startBatchB(l);
        HelperBuddy.LOG.info("[smoke] farms started: golem {}, zombie {}, crop farm water on", g, z);
    }

    /** A zombie that a peaceful world keeps (the smoke test runs on peaceful). */
    static void stayingZombie(ServerLevel l, BlockPos at, String tag) {
        var zombie = new net.minecraft.world.entity.monster.Zombie(net.minecraft.world.entity.EntityType.ZOMBIE, l) {
            @Override
            protected boolean shouldDespawnInPeaceful() {
                return false;
            }
        };
        zombie.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0f, 0f);
        zombie.setBaby(false);
        zombie.setPersistenceRequired();
        zombie.addTag(tag);
        l.addFreshEntity(zombie);
    }

    static List<net.minecraft.world.entity.monster.Zombie> fallen(ServerLevel l) {
        return l.getEntitiesOfClass(net.minecraft.world.entity.monster.Zombie.class, box(mobs, 9, 1, 9, 10, 3, 10), e -> e.getTags().contains("smoke_mobfarm"));
    }

    static void middleFarms(ServerLevel l) {
        var villagers = l.getEntitiesOfClass(net.minecraft.world.entity.npc.Villager.class, box(iron, -2, -2, -2, 12, 14, 12), e -> e.getTags().contains(com.helperbuddy.brain.BuildJob.FARM_TAG));
        var zs = l.getEntitiesOfClass(net.minecraft.world.entity.monster.Zombie.class, box(iron, -2, -2, -2, 12, 14, 12), e -> e.getTags().contains(com.helperbuddy.brain.BuildJob.FARM_TAG));
        int sees = 0;
        for (var v : villagers) if (!zs.isEmpty() && v.hasLineOfSight(zs.get(0))) sees++;
        int golems = l.getEntitiesOfClass(net.minecraft.world.entity.animal.IronGolem.class, box(iron, 0, 0, 0, 4, 8, 9)).size();
        StringBuilder sb = new StringBuilder();
        for (var z : l.getEntitiesOfClass(net.minecraft.world.entity.monster.Zombie.class, box(mobs, -1, -1, -1, 20, 26, 20), e -> e.getTags().contains("smoke_mobfarm")))
            sb.append(String.format(" at %.1f %.1f %.1f health %.1f", z.getX(), z.getY(), z.getZ(), z.getHealth()));
        HelperBuddy.LOG.info("[smoke] iron farm: {} villagers, {} zombie, {} villagers see the zombie, {} golems in the kill room; mob farm zombie:{}", villagers.size(), zs.size(), sees, golems, sb);
        SmokeTest.check(villagers.size() == 3 && zs.size() == 1, "the iron farm keeps its villagers and its zombie");
        SmokeTest.check(sees >= 1, "the iron farm's villagers can see the zombie");
        // second press: the dispensers take their water back
        cropButton(l, false);
        cropButton(l, true);
        middleBatchB(l);
    }

    static void verifyFarms(ServerLevel l) {
        verifyBatchB(l);
        verifyBatchC(l);
        int ironGot = count(l, toWorld(iron, 3, 1, 9), Items.IRON_INGOT);
        for (Gen.Blk b : ironPlan.blocks)
            if (b.id.endsWith("hopper")) ironGot += count(l, toWorld(iron, b.x, b.y, b.z), Items.IRON_INGOT);
        int golems = l.getEntitiesOfClass(net.minecraft.world.entity.animal.IronGolem.class, box(iron, 0, 0, 0, 4, 8, 9)).size();
        var down = fallen(l);
        String zinfo = down.isEmpty() ? "none" : String.format("health %.1f of %.1f", down.get(0).getHealth(), down.get(0).getMaxHealth());
        int harvested = 0, inChest = 0;
        Item[] crop = {Items.WHEAT, Items.CARROT, Items.POTATO};
        for (Item it : crop) {
            inChest += count(l, toWorld(crops, 10, 0, 6), it);
            harvested += count(l, toWorld(crops, 10, 0, 6), it);
            for (int x = 1; x <= 9; x++) harvested += count(l, toWorld(crops, x, 0, 6), it);
        }
        int wet = 0, still = 0, grown = 0;
        for (int x = 1; x <= 9; x++) {
            if (!l.getFluidState(toWorld(crops, x, 1, 1)).isEmpty()) wet++;
            if (l.getBlockState(toWorld(crops, x, 0, 1)).is(Blocks.WATER)) still++;
            for (int z = 2; z <= 5; z++) if (l.getBlockState(toWorld(crops, x, 1, z)).getBlock() instanceof net.minecraft.world.level.block.CropBlock) grown++;
        }
        HelperBuddy.LOG.info("[smoke] iron farm: {} iron in its hoppers and chest, {} golems left; mob farm zombie at the bottom: {}; crop farm: {} harvested ({} in the chest), {} crops left, water above the dispensers {}, field water {}/9",
                ironGot, golems, zinfo, harvested, inChest, grown, wet, still);
        SmokeTest.check(ironGot >= 3, "the iron farm kills its golem and collects the iron");
        SmokeTest.check(!down.isEmpty() && down.get(0).isAlive() && down.get(0).getHealth() <= 3, "the mob farm drops monsters to the bottom with almost no health");
        SmokeTest.check(harvested >= 20 && grown == 0, "the crop farm's water harvests every crop into the hoppers and chest");
        SmokeTest.check(wet == 0 && still == 9, "the crop farm's dispensers take their water back and the field stays wet");
    }

    // ------------------------------------------------------------------ chicken cooker, trading hall, honey farm
    static final String CHICK = "smoke_chick", COOKED = "smoke_cooked";

    static void buildBatchB(ServerLevel l, BlockPos base) {
        cooker = base.offset(-10, 100, 20);
        hall = base.offset(-25, 100, 40);
        honey = base.offset(-50, 100, 40);
        cookerPlan = plan("chickencooker", null, null);
        hallPlan = plan("tradinghall", null, null);
        honeyPlan = plan("honeyfarm", null, null);
        place(l, cooker, cookerPlan);
        place(l, hall, hallPlan);
        place(l, honey, honeyPlan);
        for (int x = 1; x <= 3; x++)
            for (int z = 1; z <= 3; z++) {
                SmokeTest.check(l.getBlockState(toWorld(cooker, x, 2, z)).is(Blocks.LAVA), "the chicken cooker's lava stays over the slabs");
                SmokeTest.check(l.getBlockState(toWorld(cooker, x, 1, z)).getBlock() instanceof net.minecraft.world.level.block.SlabBlock, "the chicken cooker has its slab floor");
            }
        SmokeTest.check(penChickens(l) == 3, "the chicken cooker's pen has its three chickens");
        SmokeTest.check(hallVillagers(l) == 5, "the trading hall has a villager in every cell");
        for (int i = 0; i < 3; i++)
            SmokeTest.check(l.getBlockEntity(toWorld(honey, 3 * i + 1, 2, 3)) instanceof Container c && c.getItem(0).is(Items.SHEARS), "the honey farm's dispensers hold shears");
    }

    static int penChickens(ServerLevel l) {
        return l.getEntitiesOfClass(net.minecraft.world.entity.animal.Chicken.class, box(cooker, 1, 4, 5, 3, 5, 5), e -> e.getTags().contains(com.helperbuddy.brain.BuildJob.FARM_TAG) && e.isAlive()).size();
    }

    static int hallVillagers(ServerLevel l) {
        int in = 0;
        for (int i = 0; i < 5; i++)
            if (!l.getEntitiesOfClass(net.minecraft.world.entity.npc.Villager.class, box(hall, 2 * i + 1, 1, 2, 2 * i + 1, 2, 2), e -> e.isAlive()).isEmpty()) in++;
        return in;
    }

    static net.minecraft.world.entity.animal.Chicken chicken(ServerLevel l, int x, int z, boolean baby, String tag) {
        BlockPos at = toWorld(cooker, x, 1, z);
        var c = net.minecraft.world.entity.EntityType.CHICKEN.create(l);
        c.moveTo(at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5, 0f, 0f); // on the slab
        if (baby) c.setAge(-24000);
        c.setPersistenceRequired();
        c.addTag(tag);
        l.addFreshEntity(c);
        return c;
    }

    /** Grown chickens into the cooking room, a chick that must live, an egg for the pen's hoppers, full hives. */
    static void startBatchB(ServerLevel l) {
        chicken(l, 1, 1, false, COOKED);
        chicken(l, 3, 1, false, COOKED);
        chicken(l, 1, 3, false, COOKED);
        chicken(l, 2, 2, true, CHICK);
        put(l, toWorld(cooker, 1, 3, 5), new ItemStack(Items.EGG, 1));
        HelperBuddy.LOG.info("[smoke] chicken cooker at the start:{}", cookerInfo(l));
        for (int i = 0; i < 3; i++) {
            BlockPos hive = toWorld(honey, 3 * i + 2, 2, 3);
            BlockState s = l.getBlockState(hive);
            SmokeTest.check(s.getBlock() instanceof net.minecraft.world.level.block.BeehiveBlock, "the honey farm has its hives");
            l.setBlock(hive, s.setValue(BlockStateProperties.LEVEL_HONEY, 5), 3); // what the bees do over a day
        }
    }

    /** Eggs: everything that holds one between the pen and the cooking room. */
    static int eggsOnTheWay(ServerLevel l) {
        int[][] at = {{1, 3, 5}, {2, 3, 5}, {3, 3, 5}, {2, 3, 4}, {2, 2, 4}, {2, 1, 4}};
        int n = 0;
        for (int[] a : at) n += count(l, toWorld(cooker, a[0], a[1], a[2]), Items.EGG);
        return n;
    }

    /** What is in the cooker: chickens, loose items and the contents of its hoppers and chest. */
    static String cookerInfo(ServerLevel l) {
        StringBuilder sb = new StringBuilder();
        for (var c : l.getEntitiesOfClass(net.minecraft.world.entity.animal.Chicken.class, box(cooker, -3, -3, -3, 7, 9, 11)))
            sb.append(String.format(" chicken%s%s at %.2f %.2f %.2f hp %.1f fire %s;", c.getTags().contains(COOKED) ? "(cook)" : "", c.isBaby() ? "(baby)" : "", c.getX(), c.getY(), c.getZ(), c.getHealth(), c.isOnFire()));
        for (var it : l.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, box(cooker, -3, -3, -3, 7, 9, 11)))
            sb.append(String.format(" item %s at %.2f %.2f %.2f;", it.getItem(), it.getX(), it.getY(), it.getZ()));
        for (Gen.Blk b : cookerPlan.blocks)
            if ((b.id.endsWith("hopper") || b.id.endsWith("chest")) && l.getBlockEntity(toWorld(cooker, b.x, b.y, b.z)) instanceof Container c && !c.isEmpty()) {
                sb.append(" ").append(b.id.substring(10)).append(" ").append(b.x).append('/').append(b.y).append('/').append(b.z).append(':');
                for (int i = 0; i < c.getContainerSize(); i++) if (!c.getItem(i).isEmpty()) sb.append(' ').append(c.getItem(i));
                sb.append(';');
            }
        return sb.toString();
    }

    static void middleBatchB(ServerLevel l) {
        HelperBuddy.LOG.info("[smoke] chicken cooker at the middle:{}", cookerInfo(l));
        int eggs = eggsOnTheWay(l);
        HelperBuddy.LOG.info("[smoke] chicken cooker: {} eggs still on the way to the dispenser, comparator {}", eggs,
                l.getBlockState(toWorld(cooker, 2, 1, 5)).getOptionalValue(BlockStateProperties.POWERED).orElse(null));
        SmokeTest.check(eggs == 0, "the chicken cooker's hoppers bring the egg to the dispenser, which throws it");
        // a second egg straight into the dispenser: it has to go too
        BlockPos d = toWorld(cooker, 2, 1, 4);
        put(l, d, new ItemStack(Items.EGG, 1));
        l.getBlockEntity(d).setChanged();
    }

    // ------------------------------------------------------------------ bamboo farm, cactus farm
    static BlockPos bamboo, cactus;
    static Gen.Plan bambooPlan, cactusPlan;

    static void buildBatchC(ServerLevel l, BlockPos base) {
        bamboo = base.offset(-10, 120, 5);
        cactus = base.offset(-30, 120, 5);
        bambooPlan = plan("bamboofarm", null, 7);
        cactusPlan = plan("cactusfarm", null, 5);
        place(l, bamboo, bambooPlan);
        place(l, cactus, cactusPlan);
        for (Gen.Blk b : bambooPlan.blocks)
            if (b.id.endsWith("observer") || b.id.endsWith(":piston"))
                SmokeTest.check(l.getBlockState(toWorld(bamboo, b.x, b.y, b.z)).getValue(BlockStateProperties.FACING) == FACING.getOpposite(), b.id + " faces the bamboo");
        for (Gen.Blk b : cactusPlan.blocks)
            if (b.id.endsWith("observer") || b.id.endsWith(":piston"))
                SmokeTest.check(l.getBlockState(toWorld(cactus, b.x, b.y, b.z)).getValue(BlockStateProperties.FACING) == FACING.getOpposite(), b.id + " faces the cactus");
        int stalks = 0, cacti = 0;
        for (Gen.Blk b : bambooPlan.blocks)
            if (b.id.endsWith(":bamboo")) {
                BlockPos c = toWorld(bamboo, b.x, b.y, b.z);
                SmokeTest.check(l.getBlockState(c).is(Blocks.BAMBOO) && l.getBlockState(c.below()).is(Blocks.MUD), "bamboo planted on mud");
                stalks++;
            }
        for (Gen.Blk b : cactusPlan.blocks)
            if (b.id.endsWith(":cactus")) {
                BlockPos c = toWorld(cactus, b.x, b.y, b.z);
                SmokeTest.check(l.getBlockState(c).is(Blocks.CACTUS) && l.getBlockState(c.below()).is(Blocks.SAND), "cactus planted on sand");
                cacti++;
            }
        HelperBuddy.LOG.info("[smoke] bamboo farm placed with {} stalks, cactus farm with {} cacti", stalks, cacti);
        SmokeTest.check(stalks == 5 && cacti == 5, "the bamboo and cactus farms have the asked number of plants");
    }

    /** Grows the plants the way the game does: bone meal on the bamboo, random growth ticks on the cacti. */
    static void tickBatchC(ServerLevel l, int t) {
        if (t % 20 != 0 || bamboo == null) return;
        for (Gen.Blk b : bambooPlan.blocks)
            if (b.id.endsWith(":bamboo")) {
                BlockPos c = toWorld(bamboo, b.x, b.y, b.z);
                BlockState s = l.getBlockState(c);
                if (s.getBlock() instanceof net.minecraft.world.level.block.BambooStalkBlock bb && bb.isValidBonemealTarget(l, c, s, false))
                    bb.performBonemeal(l, l.random, c, s);
            }
        for (Gen.Blk b : cactusPlan.blocks)
            if (b.id.endsWith(":cactus")) {
                BlockPos c = toWorld(cactus, b.x, b.y, b.z);
                while (l.getBlockState(c.above()).is(Blocks.CACTUS)) c = c.above(); // the game ticks every block; the top one grows
                BlockState s = l.getBlockState(c);
                if (s.is(Blocks.CACTUS)) s.setValue(BlockStateProperties.AGE_15, 15).randomTick(l, c, l.random);
            }
    }

    static void verifyBatchC(ServerLevel l) {
        int got = count(l, find(bamboo, bambooPlan, "chest", 0), Items.BAMBOO), base = 0, tall = 0;
        for (Gen.Blk b : bambooPlan.blocks) {
            if (b.id.endsWith("hopper")) got += count(l, toWorld(bamboo, b.x, b.y, b.z), Items.BAMBOO);
            if (b.id.endsWith(":bamboo")) {
                BlockPos c = toWorld(bamboo, b.x, b.y, b.z);
                if (l.getBlockState(c).is(Blocks.BAMBOO)) base++;
                if (l.getBlockState(c.above(3)).is(Blocks.BAMBOO)) tall++;
            }
        }
        int spines = count(l, find(cactus, cactusPlan, "chest", 0), Items.CACTUS), stand = 0, grown = 0;
        for (Gen.Blk b : cactusPlan.blocks) {
            if (b.id.endsWith("hopper")) spines += count(l, toWorld(cactus, b.x, b.y, b.z), Items.CACTUS);
            if (b.id.endsWith(":cactus")) {
                BlockPos c = toWorld(cactus, b.x, b.y, b.z);
                if (l.getBlockState(c).is(Blocks.CACTUS)) stand++;
                if (l.getBlockState(c.above(2)).is(Blocks.CACTUS)) grown++;
            }
        }
        int loose = l.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, box(cactus, -1, -1, -1, 13, 4, 5)).size();
        HelperBuddy.LOG.info("[smoke] bamboo farm: {} bamboo collected, {} of 5 stalks still rooted, {} grown past the piston; cactus farm: {} cactus collected, {} of 5 cacti standing, {} three tall, {} items lying around",
                got, base, tall, spines, stand, grown, loose);
        SmokeTest.check(got >= 3 && base == 5 && tall == 0, "the bamboo farm cuts its bamboo into the chest and keeps the roots");
        SmokeTest.check(spines >= 3 && stand == 5 && grown == 0, "the cactus farm breaks off what grows into the chest and keeps the cacti");
    }

    static void verifyBatchB(ServerLevel l) {
        int cooked = count(l, toWorld(cooker, 3, 0, 0), Items.COOKED_CHICKEN), raw = count(l, toWorld(cooker, 3, 0, 0), Items.CHICKEN), feathers = count(l, toWorld(cooker, 3, 0, 0), Items.FEATHER);
        for (int x = 1; x <= 3; x++)
            for (int z = 1; z <= 3; z++) {
                cooked += count(l, toWorld(cooker, x, 0, z), Items.COOKED_CHICKEN);
                raw += count(l, toWorld(cooker, x, 0, z), Items.CHICKEN);
                feathers += count(l, toWorld(cooker, x, 0, z), Items.FEATHER);
            }
        var room = box(cooker, 1, 1, 1, 3, 2, 3);
        int grown = l.getEntitiesOfClass(net.minecraft.world.entity.animal.Chicken.class, room, e -> e.getTags().contains(COOKED) && e.isAlive()).size();
        var chick = l.getEntitiesOfClass(net.minecraft.world.entity.animal.Chicken.class, room, e -> e.getTags().contains(CHICK) && e.isAlive());
        int eggs = eggsOnTheWay(l);
        StringBuilder jobs = new StringBuilder();
        for (var v : l.getEntitiesOfClass(net.minecraft.world.entity.npc.Villager.class, box(hall, 0, 0, 0, 10, 3, 3)))
            jobs.append(' ').append(net.minecraft.core.registries.BuiltInRegistries.VILLAGER_PROFESSION.getKey(v.getVillagerData().getProfession()).getPath());
        int comb = count(l, toWorld(honey, 10, 1, 2), Items.HONEYCOMB), full = 0;
        for (int x = 1; x <= 9; x++) comb += count(l, toWorld(honey, x, 1, 2), Items.HONEYCOMB);
        for (int i = 0; i < 3; i++) if (l.getBlockState(toWorld(honey, 3 * i + 2, 2, 3)).getValue(BlockStateProperties.LEVEL_HONEY) > 0) full++;
        HelperBuddy.LOG.info("[smoke] chicken cooker: {} cooked and {} raw chicken collected, {} grown chickens left in the room, chick alive {}, {} eggs on the way, pen {} chickens; trading hall: {} of 5 villagers in their cells, jobs:{}; honey farm: {} honeycomb, {} hives still full",
                cooked, raw, grown, !chick.isEmpty(), eggs, penChickens(l), hallVillagers(l), jobs, comb, full);
        HelperBuddy.LOG.info("[smoke] chicken cooker at the end:{}", cookerInfo(l));
        // a hopper takes one item at a time and what it leaves rises into the lava: each chicken gives at least its first drop
        // (a feather if it has one, else the cooked chicken), never raw chicken
        SmokeTest.check(cooked + feathers >= 3 && raw == 0 && grown == 0, "the chicken cooker kills grown chickens on fire and collects their drops");
        SmokeTest.check(chick.size() == 1, "the chicken cooker's chick walks under the lava and lives");
        SmokeTest.check(eggs == 0, "the chicken cooker's dispenser throws every egg it gets");
        SmokeTest.check(penChickens(l) == 3, "the chicken cooker's pen keeps its chickens");
        SmokeTest.check(hallVillagers(l) == 5, "the trading hall keeps a villager in every cell");
        SmokeTest.check(full == 0 && comb >= 9, "the honey farm's shears take the honeycomb of every full hive into the hoppers and chest");
    }
}
