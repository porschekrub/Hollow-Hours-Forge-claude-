package com.fellvein;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.ToolActions;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;

/** Finds the tree above a cut log, takes it out of the world and hands it to a {@link FallingTreeEntity}. */
public final class TreeFeller {
    static final int RADIUS = 10;       // how far sideways a tree may reach from the cut
    static final int LEAF_REACH = 6;    // leaves this far (through other leaves) from our logs
    static final int MAX_LEAVES = 1500;

    public static boolean tryFell(ServerLevel level, ServerPlayer p, BlockPos origin, BlockState cut) {
        if (!Config.TREES.get() || !cut.is(BlockTags.LOGS)) return false;
        ItemStack tool = p.getMainHandItem();
        if (!tool.canPerformAction(ToolActions.AXE_DIG)) return false;
        if (!Config.active(Config.TREE_MODE.get(), p)) return false;

        // 1. the logs: everything of the same wood touching the cut (corners count), not below the cut
        String wood = family(cut.getBlock());
        LinkedHashSet<BlockPos> logs = new LinkedHashSet<>();
        ArrayDeque<BlockPos> queue = new ArrayDeque<>();
        logs.add(origin);
        queue.add(origin);
        int maxLogs = Config.TREE_MAX_LOGS.get();
        search:
        while (!queue.isEmpty()) {
            BlockPos c = queue.poll();
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                    for (int dz = -1; dz <= 1; dz++) {
                        if (dx == 0 && dy == 0 && dz == 0) continue;
                        BlockPos n = c.offset(dx, dy, dz);
                        if (n.getY() < origin.getY() || Math.abs(n.getX() - origin.getX()) > RADIUS
                                || Math.abs(n.getZ() - origin.getZ()) > RADIUS || logs.contains(n)) continue;
                        BlockState s = level.getBlockState(n);
                        if (s.is(BlockTags.LOGS) && wood.equals(family(s.getBlock()))) {
                            logs.add(n.immutable());
                            queue.add(n.immutable());
                            if (logs.size() >= maxLogs) break search;
                        }
                    }
        }
        if (logs.size() < 2) return false;

        // 2. the leaves that belong to these logs (a leaf closer to another tree's log is that tree's)
        LinkedHashSet<BlockPos> leaves = new LinkedHashSet<>();
        Map<BlockPos, Integer> depth = new HashMap<>();
        ArrayDeque<BlockPos> lq = new ArrayDeque<>();
        for (BlockPos log : logs)
            for (Direction d : Direction.values()) {
                BlockPos n = log.relative(d);
                if (!depth.containsKey(n) && !logs.contains(n) && ownLeaf(level.getBlockState(n), 1)) {
                    depth.put(n, 1);
                    leaves.add(n);
                    lq.add(n);
                }
            }
        while (!lq.isEmpty() && leaves.size() < MAX_LEAVES) {
            BlockPos c = lq.poll();
            int dep = depth.get(c) + 1;
            if (dep > LEAF_REACH) continue;
            for (Direction d : Direction.values()) {
                BlockPos n = c.relative(d);
                if (depth.containsKey(n) || logs.contains(n) || n.getY() < origin.getY()) continue;
                if (ownLeaf(level.getBlockState(n), dep)) {
                    depth.put(n, dep);
                    leaves.add(n);
                    lq.add(n);
                }
            }
        }
        if (Config.TREE_NEED_LEAVES.get() && leaves.size() < 4) return false; // a log house or a pile of logs

        // 3. things growing on the trunk fall with it
        List<BlockPos> attached = new ArrayList<>();
        for (BlockPos log : logs)
            for (Direction d : Direction.Plane.HORIZONTAL) {
                BlockPos n = log.relative(d);
                BlockState s = level.getBlockState(n);
                if ((s.is(Blocks.VINE) || s.is(Blocks.COCOA)) && !attached.contains(n)) attached.add(n);
            }

        int extra = logs.size() - 1; // the cut log itself is broken (and paid for) by the game
        if (tool.isDamageableItem() && Config.TREE_PROTECT_TOOL.get()
                && tool.getMaxDamage() - tool.getDamageValue() <= extra + 1) {
            p.displayClientMessage(Component.translatable("fellvein.msg.axe_low"), true);
            return false;
        }

        // 4. take it all out of the world
        ItemStack toolCopy = tool.copy();
        List<BlockPos> positions = new ArrayList<>();
        List<BlockState> states = new ArrayList<>();
        int top = origin.getY();
        for (BlockPos log : logs) {
            if (log.equals(origin)) continue;
            positions.add(log);
            states.add(level.getBlockState(log));
            top = Math.max(top, log.getY());
        }
        if (Config.TREE_TAKE_LEAVES.get()) {
            for (BlockPos l : leaves) { positions.add(l); states.add(level.getBlockState(l)); }
            for (BlockPos a : attached) { positions.add(a); states.add(level.getBlockState(a)); }
        }
        for (BlockPos pos : positions)
            level.setBlock(pos, level.getFluidState(pos).createLegacyBlock(), Block.UPDATE_CLIENTS);

        if (extra > 0 && tool.isDamageableItem())
            tool.hurtAndBreak(extra, p, pl -> pl.broadcastBreakEvent(EquipmentSlot.MAINHAND));
        p.causeFoodExhaustion(0.005f * extra);
        p.awardStat(Stats.BLOCK_MINED.get(cut.getBlock()), extra);

        // 5. it falls away from the player
        Direction fall = p.getDirection();
        if (Config.TREE_ANIMATION.get()) {
            // The game sends block changes to players at the end of the tick, but a new entity straight away, so
            // players would see the falling tree while the cut log (and the tree) still stood. Tell them now.
            List<BlockPos> gone = new ArrayList<>(positions);
            gone.add(origin);
            sendNow(level, gone, origin);
            int along = 0; // the trunk's far edge on the ground, in the direction it falls
            for (BlockPos log : logs)
                if (log.getY() == origin.getY())
                    along = Math.max(along, (log.getX() - origin.getX()) * fall.getStepX() + (log.getZ() - origin.getZ()) * fall.getStepZ());
            // the hinge starts at the top of the cut: the tree drops into the gap the cut log left, then tips over
            Vec3 pivot = new Vec3(origin.getX() + 0.5 + fall.getStepX() * (along + 0.5), origin.getY() + 1,
                    origin.getZ() + 0.5 + fall.getStepZ() * (along + 0.5));
            FallingTreeEntity.spawn(level, origin, pivot, fall, positions, states, toolCopy, p, top - origin.getY());
        } else {
            for (int i = 0; i < positions.size(); i++)
                FallingTreeEntity.dropBlock(level, states.get(i), positions.get(i), positions.get(i), p, toolCopy);
        }
        return true;
    }

    /** Sends the new (empty) state of these blocks to everyone who can see them, before the falling tree appears. */
    static void sendNow(ServerLevel level, List<BlockPos> gone, BlockPos cut) {
        Map<ChunkPos, List<ServerPlayer>> watchers = new HashMap<>();
        for (BlockPos pos : gone) {
            List<ServerPlayer> players = watchers.computeIfAbsent(new ChunkPos(pos),
                    c -> level.getChunkSource().chunkMap.getPlayers(c, false));
            if (players.isEmpty()) continue;
            // the cut log is still in the world while the break event runs: send what it is about to become
            BlockState now = pos.equals(cut) ? level.getFluidState(pos).createLegacyBlock() : level.getBlockState(pos);
            ClientboundBlockUpdatePacket packet = new ClientboundBlockUpdatePacket(pos, now);
            for (ServerPlayer sp : players) sp.connection.send(packet);
        }
    }

    /** A natural leaf (or nether "leaf") that is no closer to some other log than it is to ours. */
    static boolean ownLeaf(BlockState s, int ourDistance) {
        if (s.is(BlockTags.WART_BLOCKS) || s.is(Blocks.SHROOMLIGHT)) return true;
        if (!s.is(BlockTags.LEAVES)) return false;
        if (s.hasProperty(LeavesBlock.PERSISTENT) && s.getValue(LeavesBlock.PERSISTENT)) return false;
        return !s.hasProperty(LeavesBlock.DISTANCE) || s.getValue(LeavesBlock.DISTANCE) >= ourDistance;
    }

    /** "oak_log", "oak_wood" and "stripped_oak_log" are all oak. */
    static String family(Block b) {
        var key = ForgeRegistries.BLOCKS.getKey(b);
        String path = key == null ? "" : key.getPath();
        if (path.startsWith("stripped_")) path = path.substring(9);
        for (String end : new String[]{"_log", "_wood", "_stem", "_hyphae"})
            if (path.endsWith(end)) return (key.getNamespace() + ":" + path.substring(0, path.length() - end.length()));
        return key == null ? "" : key.toString();
    }

    private TreeFeller() {}
}
