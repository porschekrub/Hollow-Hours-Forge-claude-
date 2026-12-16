package com.fellvein;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.Tags;
import net.minecraftforge.common.ToolActions;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

/** Mines the rest of an ore vein, a few blocks a tick, nearest first, as if the player broke each one. */
public final class VeinMiner {
    /** True while we break a vein block ourselves, so that break doesn't start another vein. */
    public static final ThreadLocal<Boolean> BUSY = ThreadLocal.withInitial(() -> false);

    private static final List<Job> JOBS = new ArrayList<>();

    private static final class Job {
        final ServerLevel level;
        final ServerPlayer player;
        final Item tool;
        final Block block;
        final Set<TagKey<Block>> oreTags;
        final List<BlockPos> todo;
        final Vec3 collect;
        int next;

        Job(ServerLevel level, ServerPlayer player, Item tool, Block block, Set<TagKey<Block>> oreTags, List<BlockPos> todo, BlockPos origin) {
            this.level = level;
            this.player = player;
            this.tool = tool;
            this.block = block;
            this.oreTags = oreTags;
            this.todo = todo;
            this.collect = Vec3.atCenterOf(origin);
        }

        boolean matches(BlockState s) {
            return VeinMiner.matches(s, block, oreTags);
        }
    }

    public static boolean tryStart(ServerLevel level, ServerPlayer p, BlockPos origin, BlockState state) {
        if (!Config.VEINS.get() || !Config.active(Config.VEIN_MODE.get(), p)) return false;
        boolean ore = state.is(Tags.Blocks.ORES);
        if (!ore && !isExtra(state)) return false;
        ItemStack tool = p.getMainHandItem();
        if (ore && !tool.canPerformAction(ToolActions.PICKAXE_DIG)) return false;
        if (!p.hasCorrectToolForDrops(state)) return false; // no "mining" an ore you couldn't harvest
        for (Job j : JOBS) if (j.player == p && j.todo.contains(origin)) return false;

        Block block = state.getBlock();
        Set<TagKey<Block>> oreTags = state.getTags()
                .filter(t -> t.location().getNamespace().equals("forge") && t.location().getPath().startsWith("ores/"))
                .collect(Collectors.toSet());
        int max = Config.VEIN_MAX_BLOCKS.get(); // 0 = no limit
        LinkedHashSet<BlockPos> found = new LinkedHashSet<>();
        ArrayDeque<BlockPos> queue = new ArrayDeque<>();
        found.add(origin);
        queue.add(origin);
        search:
        while (!queue.isEmpty()) {
            BlockPos c = queue.poll();
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                    for (int dz = -1; dz <= 1; dz++) {
                        BlockPos n = c.offset(dx, dy, dz);
                        if (found.contains(n) || !level.isLoaded(n)) continue;
                        if (matches(level.getBlockState(n), block, oreTags)) {
                            found.add(n.immutable());
                            queue.add(n.immutable());
                            if (max > 0 && found.size() >= max) break search;
                        }
                    }
        }
        found.remove(origin);
        if (found.isEmpty()) return false;
        JOBS.add(new Job(level, p, tool.getItem(), block, oreTags, new ArrayList<>(found), origin));
        return true;
    }

    static boolean matches(BlockState s, Block block, Set<TagKey<Block>> oreTags) {
        if (s.is(block)) return true;
        for (TagKey<Block> t : oreTags) if (s.is(t)) return true; // iron ore and deepslate iron ore are one vein
        return false;
    }

    static boolean isExtra(BlockState s) {
        ResourceLocation id = ForgeRegistries.BLOCKS.getKey(s.getBlock());
        return id != null && Config.VEIN_EXTRA_BLOCKS.get().contains(id.toString());
    }

    static void tick() {
        if (JOBS.isEmpty()) return;
        int perTick = Config.VEIN_BLOCKS_PER_TICK.get();
        for (Iterator<Job> it = JOBS.iterator(); it.hasNext(); ) {
            Job j = it.next();
            if (!step(j, perTick)) it.remove();
        }
    }

    /** Breaks the next few blocks; false when the job is over. */
    private static boolean step(Job j, int count) {
        ServerPlayer p = j.player;
        if (p.isRemoved() || p.hasDisconnected() || p.level() != j.level) return false;
        int done = 0;
        while (done < count && j.next < j.todo.size()) {
            ItemStack tool = p.getMainHandItem();
            if (tool.getItem() != j.tool) return false; // switched tools: stop
            if (tool.isDamageableItem() && Config.VEIN_PROTECT_TOOL.get() && tool.getMaxDamage() - tool.getDamageValue() <= 1) {
                p.displayClientMessage(Component.translatable("fellvein.msg.pickaxe_low"), true);
                return false;
            }
            BlockPos pos = j.todo.get(j.next++);
            if (!j.level.isLoaded(pos)) continue;
            BlockState s = j.level.getBlockState(pos);
            if (!j.matches(s) || p.distanceToSqr(Vec3.atCenterOf(pos)) > 96 * 96) continue;
            j.level.levelEvent(2001, pos, Block.getId(s)); // the crack and the bits, for everyone (the miner too)
            boolean broke;
            BUSY.set(true);
            try {
                broke = p.gameMode.destroyBlock(pos);
            } finally {
                BUSY.set(false);
            }
            if (broke && Config.VEIN_DROPS_TOGETHER.get()) {
                AABB box = new AABB(pos).inflate(0.6);
                for (ItemEntity item : j.level.getEntitiesOfClass(ItemEntity.class, box)) {
                    item.setPos(j.collect.x, j.collect.y - 0.25, j.collect.z);
                    item.setDeltaMovement(Vec3.ZERO);
                }
                for (ExperienceOrb orb : j.level.getEntitiesOfClass(ExperienceOrb.class, box)) {
                    orb.setPos(j.collect.x, j.collect.y - 0.25, j.collect.z);
                }
            }
            done++;
        }
        return j.next < j.todo.size();
    }

    static void clear() {
        JOBS.clear();
    }

    static boolean busy() {
        return !JOBS.isEmpty();
    }

    private VeinMiner() {}
}
