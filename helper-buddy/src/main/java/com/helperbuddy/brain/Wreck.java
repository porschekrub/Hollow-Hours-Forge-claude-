package com.helperbuddy.brain;

import com.helperbuddy.HelperBuddy;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.talk.Say;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;

/**
 * Planting trees, tearing down a building, and breaking blocks (some of one kind, the one the player looks at, or every
 * block in an area). Runs as a one-off task.
 */
public final class Wreck {
    private Wreck() {}

    /** The largest building it tears down / area it clears in one go. */
    public static final int MAX_BLOCKS = 6000;

    /** Where each helper's last finished build stands (min and max corner), so "tear down the house you built" works. */
    static final Map<UUID, long[]> LAST_BUILT = new HashMap<>();

    public static void built(HelperEntity h, BlockPos min, BlockPos max) {
        LAST_BUILT.put(h.getUUID(), new long[] {min.asLong(), max.asLong()});
    }

    // ------------------------------------------------------------------ specs
    /** n saplings (null: 5), of one kind ("minecraft:birch_sapling") or any. */
    public static CompoundTag plant(@Nullable String sapling, @Nullable Integer n) {
        CompoundTag t = Tasks.spec("plant");
        if (sapling != null) t.putString("item", sapling);
        t.putInt("n", Math.max(1, Math.min(64, n == null ? 5 : n)));
        return t;
    }

    /** Tears down a building: the one the player looks at, else the helper's own last build, else the nearest. */
    public static CompoundTag wreck(@Nullable ServerPlayer p, boolean last) {
        CompoundTag t = Tasks.spec("wreck");
        if (last) t.putBoolean("last", true);
        BlockPos seed = p == null ? null : looked(p);
        if (seed != null) t.putLong("seed", seed.asLong());
        t.putBoolean("long", true);
        return t;
    }

    /** Breaks blocks: n of one kind nearby, every block between two corners, or the one the player looks at. */
    public static CompoundTag breakBlocks(@Nullable ServerPlayer p, @Nullable String block, @Nullable Integer n, @Nullable int[] area) {
        CompoundTag t = Tasks.spec("breakblocks");
        if (block != null) t.putString("block", block);
        if (n != null) t.putInt("n", Math.max(1, Math.min(MAX_BLOCKS, n)));
        if (area != null && area.length >= 6) {
            t.putLong("from", new BlockPos(area[0], area[1], area[2]).asLong());
            t.putLong("to", new BlockPos(area[3], area[4], area[5]).asLong());
        } else if (block == null && p != null) {
            BlockPos seed = looked(p);
            if (seed != null) t.putLong("seed", seed.asLong());
        }
        t.putBoolean("long", true);
        return t;
    }

    /** The block the player looks at (up to 64 blocks away), or null. */
    @Nullable
    public static BlockPos looked(ServerPlayer p) {
        Vec3 eye = p.getEyePosition();
        Vec3 end = eye.add(p.getViewVector(1f).scale(64));
        BlockHitResult r = p.level().clip(new ClipContext(eye, end, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        return r.getType() == HitResult.Type.BLOCK ? r.getBlockPos().immutable() : null;
    }

    // ------------------------------------------------------------------ what counts as built
    /** A block somebody placed (not the ground, stone, ores, plants, water or trees that grew there). */
    public static boolean built(Level l, BlockPos p, BlockState s) {
        if (s.isAir() || !s.getFluidState().isEmpty() && !s.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED)) return false;
        if (s.is(Blocks.BEDROCK)) return false;
        if (s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(BlockTags.BASE_STONE_NETHER) || s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL)
                || s.is(Blocks.CLAY) || s.is(Blocks.SNOW) || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.ICE) || s.is(Blocks.END_STONE) || s.is(Blocks.SOUL_SAND)
                || s.is(Blocks.SOUL_SOIL) || s.is(BlockTags.NYLIUM) || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE) || s.is(BlockTags.TERRACOTTA)
                || s.is(Blocks.CALCITE) || s.is(Blocks.SMOOTH_BASALT) || s.is(Blocks.MAGMA_BLOCK))
            return false;
        if (Jobs.isOre(s)) return false;
        if (Jobs.isLog(s) && Trees.isNaturalTreeLog(l, p)) return false;
        if (Jobs.isLeaf(s) && Jobs.naturalLeaf(s)) return false;
        if (s.is(BlockTags.REPLACEABLE) || s.is(BlockTags.FLOWERS) || s.is(BlockTags.SAPLINGS) || s.is(BlockTags.CROPS)) return false;
        return true;
    }

    // ------------------------------------------------------------------ planting trees
    static Predicate<ItemStack> saplings(Tasks t) {
        String id = t.spec.getString("item");
        if (!id.isEmpty()) {
            Item it = BuiltInRegistries.ITEM.get(HelperBuddy.rl(id));
            return st -> st.is(it);
        }
        return st -> st.is(ItemTags.SAPLINGS) && st.getItem() instanceof BlockItem;
    }

    static void plant(Tasks t) {
        HelperEntity h = t.h;
        Level l = h.level();
        int want = t.spec.getInt("n");
        if (t.count >= want) {
            Say.owner(h, "ปลูกต้นไม้เสร็จแล้ว " + t.count + " ต้น!", "Planted " + t.count + " trees!");
            h.addXp(3);
            t.done(true);
            return;
        }
        Predicate<ItemStack> sap = saplings(t);
        if (Bag.count(h, sap) <= 0) {
            if (t.count > 0) Say.owner(h, "ปลูกไป " + t.count + " ต้น ต้นกล้าหมดแล้ว", "Planted " + t.count + " trees, I'm out of saplings now");
            else Say.owner(h, "ผมไม่มีต้นกล้าเลย ใส่§eต้นกล้า§rในกระเป๋าผมก่อนนะ หรือสั่ง \"§eหาต้นกล้า 5 อัน§r\" ก่อน",
                    "I have no saplings. Put some §esaplings§r in my bag, or say \"§eget 5 minecraft:oak_sapling§r\" first");
            t.done(true);
            return;
        }
        if (t.phase == 0) {
            t.phase = 1;
            BlockPos c = t.at == null ? h.blockPosition() : t.at;
            for (int dx = -14; dx <= 14; dx += 4)
                for (int dz = -14; dz <= 14; dz += 4)
                    for (int dy = 4; dy >= -4; dy--) {
                        BlockPos p = c.offset(dx, dy, dz);
                        if (!treeSpot(l, p)) continue;
                        t.todo.add(p.immutable());
                        break;
                    }
            t.todo.sort(java.util.Comparator.comparingDouble(p -> p.distSqr(c)));
        }
        while (!t.todo.isEmpty() && !treeSpot(l, t.todo.get(0))) t.todo.remove(0);
        if (t.todo.isEmpty()) {
            Say.owner(h, t.count > 0 ? "ปลูกไป " + t.count + " ต้น แถวนี้ไม่มีที่ว่างเหลือแล้ว" : "แถวนี้ไม่มีดินว่างให้ปลูกต้นไม้เลย ไปที่โล่งๆ ที่เป็นหญ้าแล้วสั่งใหม่นะ",
                    t.count > 0 ? "Planted " + t.count + " trees, there's no more room around here" : "There's no free grass or dirt around here for trees. Take me to an open grassy spot and ask again");
            t.done(true);
            return;
        }
        BlockPos p = t.todo.get(0);
        Reach.St r = t.reach.tick(p, 4.5, true);
        if (r == Reach.St.FAIL) {
            t.todo.remove(0);
            return;
        }
        if (r != Reach.St.READY) return;
        t.todo.remove(0);
        for (int i = 0; i < h.bag.getContainerSize(); i++) {
            ItemStack st = h.bag.getItem(i);
            if (!sap.test(st) || !(st.getItem() instanceof BlockItem bi)) continue;
            BlockState bs = bi.getBlock().defaultBlockState();
            if (!bs.canSurvive(l, p)) continue;
            l.setBlock(p, bs, 3);
            st.shrink(1);
            h.swing(InteractionHand.MAIN_HAND);
            l.playSound(null, p, SoundEvents.GRASS_PLACE, SoundSource.BLOCKS, 0.8f, 1f);
            t.count++;
            // bone meal makes it grow at once
            if (t.spec.getBoolean("grow") && Bag.take(h, net.minecraft.world.item.Items.BONE_MEAL, 1) > 0 && l instanceof net.minecraft.server.level.ServerLevel sl
                    && l.getBlockState(p).getBlock() instanceof net.minecraft.world.level.block.SaplingBlock sb)
                for (int k = 0; k < 6 && l.getBlockState(p).getBlock() == sb; k++) sb.advanceTree(sl, p, l.getBlockState(p), sl.random);
            return;
        }
    }

    /** Room for a tree: grass or dirt below, air above it for 5 blocks, no tree or sapling right next to it. */
    static boolean treeSpot(Level l, BlockPos p) {
        if (!l.getBlockState(p.below()).is(BlockTags.DIRT) || !l.getBlockState(p).isAir() && !l.getBlockState(p).is(BlockTags.REPLACEABLE)) return false;
        for (int y = 0; y < 5; y++) if (!l.getBlockState(p.above(y)).isAir() && !(y == 0 && l.getBlockState(p).is(BlockTags.REPLACEABLE))) return false;
        for (int dx = -1; dx <= 1; dx++)
            for (int dz = -1; dz <= 1; dz++) {
                BlockState s = l.getBlockState(p.offset(dx, 0, dz));
                if (Jobs.isLog(s) || s.is(BlockTags.SAPLINGS)) return false;
            }
        return true;
    }

    // ------------------------------------------------------------------ tearing down a building
    static void wreck(Tasks t) {
        HelperEntity h = t.h;
        Level l = h.level();
        if (t.phase == 0) {
            t.phase = 1;
            t.todo.clear();
            long[] box = LAST_BUILT.get(h.getUUID());
            if (t.spec.getBoolean("last") && box != null) {
                BlockPos a = BlockPos.of(box[0]), b = BlockPos.of(box[1]);
                for (BlockPos p : BlockPos.betweenClosed(a, b)) {
                    BlockState s = l.getBlockState(p);
                    if (built(l, p, s) && Breaker.breakable(h, p, s)) t.todo.add(p.immutable());
                    if (t.todo.size() >= MAX_BLOCKS) break;
                }
            } else {
                BlockPos seed = t.spec.contains("seed") ? BlockPos.of(t.spec.getLong("seed")) : null;
                if (seed == null || !built(l, seed, l.getBlockState(seed))) seed = nearestBuilt(l, t.at == null ? h.blockPosition() : t.at, 12);
                if (seed != null) flood(t, seed);
            }
            t.todo.sort((a, b) -> a.getY() != b.getY() ? Integer.compare(b.getY(), a.getY()) : Double.compare(a.distSqr(h.blockPosition()), b.distSqr(h.blockPosition())));
            t.spec.putInt("total", t.todo.size());
            if (t.todo.isEmpty()) {
                Say.owner(h, "ไม่เจอสิ่งก่อสร้างให้รื้อครับ มองไปที่บ้านหรือสิ่งก่อสร้างที่จะให้รื้อแล้วสั่งใหม่นะ", "I can't find a building to tear down. Look at the building you mean and ask again");
                t.done(true);
                return;
            }
            Say.owner(h, "เริ่มรื้อแล้วนะ ทั้งหมด " + t.todo.size() + " บล็อก (ของในหีบผมไม่แตะนะ)", "Tearing it down: " + t.todo.size() + " blocks (I leave chests and their things alone)");
        }
        breakSome(t, 3);
        if (t.todo.isEmpty()) {
            Say.owner(h, "รื้อเสร็จแล้ว! พังไป " + t.count + " บล็อก ของที่ได้อยู่ในกระเป๋าผมนะ", "Torn down! " + t.count + " blocks, what came off is in my bag");
            LAST_BUILT.remove(h.getUUID());
            h.addXp(5);
            t.done(true);
        }
    }

    /** Every built block joined to `seed` (also corners and edges), up to MAX_BLOCKS and 48 blocks away. */
    static void flood(Tasks t, BlockPos seed) {
        Level l = t.h.level();
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> q = new ArrayDeque<>();
        q.add(seed);
        seen.add(seed);
        while (!q.isEmpty() && t.todo.size() < MAX_BLOCKS) {
            BlockPos p = q.poll();
            BlockState s = l.getBlockState(p);
            if (Breaker.breakable(t.h, p, s)) t.todo.add(p);
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                    for (int dz = -1; dz <= 1; dz++) {
                        BlockPos n = p.offset(dx, dy, dz);
                        if (Math.abs(n.getX() - seed.getX()) > 48 || Math.abs(n.getY() - seed.getY()) > 48 || Math.abs(n.getZ() - seed.getZ()) > 48 || !seen.add(n)) continue;
                        if (built(l, n, l.getBlockState(n))) q.add(n);
                    }
        }
    }

    @Nullable
    static BlockPos nearestBuilt(Level l, BlockPos c, int r) {
        BlockPos best = null;
        double bd = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-r, -3, -r), c.offset(r, 6, r))) {
            BlockState s = l.getBlockState(p);
            if (!built(l, p, s)) continue;
            double d = p.distSqr(c);
            if (d < bd) {
                bd = d;
                best = p.immutable();
            }
        }
        return best;
    }

    /** Breaks up to `budget` blocks from the list, walking close to them. */
    static void breakSome(Tasks t, int budget) {
        HelperEntity h = t.h;
        Level l = h.level();
        while (budget > 0 && !t.todo.isEmpty()) {
            BlockPos p = t.todo.get(0);
            BlockState s = l.getBlockState(p);
            if (s.isAir() || !Breaker.breakable(h, p, s)) {
                t.todo.remove(0);
                continue;
            }
            if (h.position().distanceToSqr(Vec3.atCenterOf(p)) > 6.5 * 6.5) {
                h.brain().mover().moveTo(p, 1.1, 4.5);
                // stuck far away: break it from here anyway after a while
                int stuck = t.spec.getInt("stuck") + 1;
                t.spec.putInt("stuck", stuck);
                if (stuck % 200 != 0) return;
            }
            t.todo.remove(0);
            if (Breaker.harvest(h, p, s, true)) {
                t.count++;
                budget--;
                h.setWorking(true);
                if (t.count % 3 == 0) h.swing(InteractionHand.MAIN_HAND);
            }
        }
    }

    // ------------------------------------------------------------------ breaking blocks
    static void breakBlocks(Tasks t) {
        HelperEntity h = t.h;
        Level l = h.level();
        if (t.phase == 0) {
            t.phase = 1;
            t.todo.clear();
            if (t.spec.contains("from")) {
                BlockPos a = BlockPos.of(t.spec.getLong("from")), b = BlockPos.of(t.spec.getLong("to"));
                List<BlockPos> all = new ArrayList<>();
                for (BlockPos p : BlockPos.betweenClosed(a, b)) {
                    BlockState s = l.getBlockState(p);
                    if (!s.isAir() && s.getFluidState().isEmpty() && Breaker.breakable(h, p, s)) all.add(p.immutable());
                    if (all.size() >= MAX_BLOCKS) break;
                }
                all.sort((x, y) -> Integer.compare(y.getY(), x.getY()));
                t.todo.addAll(all);
            } else if (t.spec.contains("block")) {
                Block want0 = BuiltInRegistries.BLOCK.get(HelperBuddy.rl(t.spec.getString("block")));
                // "break stone" names the item: the stone in the ground drops cobblestone, the grass block dirt
                Predicate<BlockState> want = want0 == Blocks.COBBLESTONE ? s -> s.is(Blocks.COBBLESTONE) || s.is(Blocks.STONE)
                        : want0 == Blocks.DIRT ? s -> s.is(Blocks.DIRT) || s.is(Blocks.GRASS_BLOCK) : s -> s.is(want0);
                int n = t.spec.contains("n") ? t.spec.getInt("n") : 10;
                BlockPos c = t.at == null ? h.blockPosition() : t.at;
                List<BlockPos> all = new ArrayList<>();
                for (BlockPos p : BlockPos.betweenClosed(c.offset(-16, -8, -16), c.offset(16, 8, 16))) {
                    BlockState s = l.getBlockState(p);
                    if (want.test(s) && Breaker.breakable(h, p, s)) all.add(p.immutable());
                }
                all.sort(java.util.Comparator.comparingDouble(p -> p.distSqr(c)));
                t.todo.addAll(all.subList(0, Math.min(n, all.size())));
            } else if (t.spec.contains("seed")) {
                t.todo.add(BlockPos.of(t.spec.getLong("seed")));
            }
            t.spec.putInt("total", t.todo.size());
            if (t.todo.isEmpty()) {
                Say.owner(h, "แถวนี้ไม่มีบล็อกแบบนั้นให้ทุบเลยครับ (มองไปที่บล็อกแล้วสั่ง \"ทุบบล็อกนี้\" ก็ได้)", "There's no block like that to break around here (or look at one and say \"break this block\")");
                t.done(true);
                return;
            }
        }
        breakSome(t, 2);
        if (t.todo.isEmpty()) {
            Say.owner(h, "ทุบเสร็จแล้ว " + t.count + " บล็อก!", "Done, broke " + t.count + " blocks!");
            t.done(true);
        }
    }
}
