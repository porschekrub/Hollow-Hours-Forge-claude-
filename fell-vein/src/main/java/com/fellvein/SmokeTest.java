package com.fellvein;

import com.mojang.authlib.GameProfile;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.loading.FMLEnvironment;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * CI only (-Dfellvein.smoketest / -Dfellvein.clientsmoke): grows a test tree, a log "house" and an ore vein next to
 * spawn, has a test player chop and mine them, and checks the results. The client run also takes screenshots.
 */
public final class SmokeTest {
    static final boolean SERVER = Boolean.getBoolean("fellvein.smoketest");
    static final boolean CLIENT = Boolean.getBoolean("fellvein.clientsmoke");
    static final boolean ENABLED = SERVER || CLIENT;
    static final UUID TEST_ID = UUID.fromString("5e11e1a0-0000-4000-8000-00000000f311");

    private static MinecraftServer server;
    private static int t = -1;          // ticks since the test started
    private static FakePlayer tester;
    private static BlockPos base, house, ore;
    private static final List<BlockPos> veinBlocks = new ArrayList<>();
    private static final List<String> fails = new ArrayList<>();
    private static int axeDamage, pickDamage;
    static volatile long fellGameTime = -1, veinGameTime = -1;
    static volatile String result;      // null while running

    static boolean isTestPlayer(ServerPlayer p) {
        return p.getUUID().equals(TEST_ID);
    }

    @SubscribeEvent
    public static void started(ServerStartedEvent e) {
        server = e.getServer();
        FellVein.LOG.info("FELLVEIN smoke test armed");
    }

    @SubscribeEvent
    public static void serverTick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || server == null || result != null) return;
        if (t < 0) {
            // the client run waits for the player to be in the world
            if (CLIENT && server.getPlayerList().getPlayers().isEmpty()) return;
            t = 0;
        }
        t++;
        try {
            ServerLevel level = server.overworld();
            int w = CLIENT ? 160 : 0; // the client needs a moment to draw the world around the player
            if (t == 40) setup(level);
            if (t == 80 + w) fell(level);
            if (t == 160 + w) checkTree(level);
            if (t == 180 + w) mine(level);
            if (t == 260 + w) checkVein(level);
            if (t == 270 + w) finish();
        } catch (Throwable ex) {
            FellVein.LOG.error("FELLVEIN SMOKE FAIL: exception", ex);
            fails.add("exception " + ex);
            finish();
        }
    }

    private static void setup(ServerLevel level) {
        BlockPos spawn = level.getSharedSpawnPos();
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, spawn.getX() + 4, spawn.getZ() + 4);
        base = new BlockPos(spawn.getX() + 4, y, spawn.getZ() + 4);
        // clear the test area (also left-overs of an earlier run)
        for (BlockPos p : BlockPos.betweenClosed(base.offset(-14, 0, -8), base.offset(22, 14, 8)))
            level.setBlock(p, Blocks.AIR.defaultBlockState(), 2);
        for (ItemEntity it : level.getEntitiesOfClass(ItemEntity.class, new AABB(base).inflate(40))) it.discard();

        // a tree: 7 oak logs and a crown of natural leaves
        for (int i = 0; i < 7; i++) level.setBlock(base.above(i), Blocks.OAK_LOG.defaultBlockState(), 3);
        for (int dy = 4; dy <= 7; dy++) {
            int r = dy >= 6 ? 1 : 2;
            for (int dx = -r; dx <= r; dx++)
                for (int dz = -r; dz <= r; dz++) {
                    BlockPos p = base.offset(dx, dy, dz);
                    if (!level.getBlockState(p).isAir()) continue;
                    int dist = Math.max(1, Math.min(7, Math.abs(dx) + Math.abs(dz) + (dy == 7 ? 1 : 0)));
                    level.setBlock(p, Blocks.OAK_LEAVES.defaultBlockState().setValue(LeavesBlock.DISTANCE, dist), 2);
                }
        }
        // a "log house" wall: logs with no leaves must not be felled
        house = base.offset(0, 0, 8);
        for (int i = 0; i < 4; i++) level.setBlock(house.above(i), Blocks.SPRUCE_LOG.defaultBlockState(), 3);
        // a vein: 5x3x5 of iron ore (75, more than the old 64 cap) with one deepslate iron ore (same vein)
        // and a coal ore touching (not the same)
        ore = base.offset(-10, 0, 1);
        veinBlocks.clear();
        for (int dx = 0; dx < 5; dx++)
            for (int dy = 0; dy < 3; dy++)
                for (int dz = 0; dz < 5; dz++) {
                    BlockPos p = ore.offset(dx, dy, dz);
                    level.setBlock(p, Blocks.IRON_ORE.defaultBlockState(), 3);
                    veinBlocks.add(p);
                }
        level.setBlock(ore.offset(5, 0, 0), Blocks.DEEPSLATE_IRON_ORE.defaultBlockState(), 3);
        veinBlocks.add(ore.offset(5, 0, 0));
        level.setBlock(ore.offset(-1, 0, 0), Blocks.COAL_ORE.defaultBlockState(), 3);

        tester = FakePlayerFactory.get(level, new GameProfile(TEST_ID, "[FellVeinTest]"));
        tester.moveTo(base.getX() - 3 + 0.5, base.getY(), base.getZ() + 0.5, -90f, 0f); // facing east: the tree falls east

        if (CLIENT) {
            ServerPlayer real = server.getPlayerList().getPlayers().get(0);
            real.setGameMode(net.minecraft.world.level.GameType.SPECTATOR);
            real.teleportTo(level, base.getX() + 1.5, base.getY() + 5, base.getZ() - 15.5, 0f, 14f); // looking south at the tree
        }
        FellVein.LOG.info("FELLVEIN smoke: tree at {}, house at {}, vein at {}", base, house, ore);
    }

    private static void fell(ServerLevel level) {
        tester.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.DIAMOND_AXE));
        if (!tester.gameMode.destroyBlock(base)) fails.add("tree: the cut log did not break");
        fellGameTime = level.getGameTime();
        for (int i = 1; i < 7; i++)
            if (!level.getBlockState(base.above(i)).isAir()) fails.add("tree: log " + i + " still standing");
        int trees = level.getEntitiesOfClass(FallingTreeEntity.class, new AABB(base).inflate(20)).size();
        if (trees != 1) fails.add("tree: expected 1 falling tree, found " + trees);
        axeDamage = tester.getMainHandItem().getDamageValue();
        if (axeDamage != 7) fails.add("tree: axe damage " + axeDamage + ", expected 7");
        // the log house
        tester.moveTo(house.getX() - 3 + 0.5, house.getY(), house.getZ() + 0.5, -90f, 0f);
        tester.gameMode.destroyBlock(house);
        if (!level.getBlockState(house.above()).is(Blocks.SPRUCE_LOG)) fails.add("house: logs without leaves were felled");
        FellVein.LOG.info("FELLVEIN smoke: felled, axe damage {}", axeDamage);
    }

    private static void checkTree(ServerLevel level) {
        int trees = level.getEntitiesOfClass(FallingTreeEntity.class, new AABB(base).inflate(20)).size();
        if (trees != 0) fails.add("tree: falling tree still there after it should have landed");
        int logs = 0, saplings = 0, east = 0;
        for (ItemEntity it : level.getEntitiesOfClass(ItemEntity.class, new AABB(base).inflate(14))) {
            ItemStack s = it.getItem();
            if (s.is(Items.OAK_LOG)) {
                logs += s.getCount();
                if (it.getX() > base.getX() + 2) east += s.getCount();
            }
            if (s.is(Items.OAK_SAPLING) || s.is(Items.STICK) || s.is(Items.APPLE)) saplings += s.getCount();
        }
        if (logs != 7) fails.add("tree: expected 7 oak logs on the ground, found " + logs);
        if (east < 4) fails.add("tree: the logs should lie east of the stump, only " + east + " do");
        FellVein.LOG.info("FELLVEIN smoke: tree landed, {} logs ({} east of the stump), {} leaf drops", logs, east, saplings);
    }

    private static void mine(ServerLevel level) {
        tester.moveTo(ore.getX() - 3 + 0.5, ore.getY(), ore.getZ() + 0.5, -90f, 0f);
        tester.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.DIAMOND_PICKAXE));
        if (!tester.gameMode.destroyBlock(ore)) fails.add("vein: the first ore did not break");
        veinGameTime = level.getGameTime();
    }

    private static void checkVein(ServerLevel level) {
        for (BlockPos p : veinBlocks)
            if (!level.getBlockState(p).isAir()) fails.add("vein: ore left at " + p);
        if (!level.getBlockState(ore.offset(-1, 0, 0)).is(Blocks.COAL_ORE)) fails.add("vein: the coal ore next to the iron was mined");
        int raw = 0, far = 0;
        for (ItemEntity it : level.getEntitiesOfClass(ItemEntity.class, new AABB(ore).inflate(8))) {
            if (it.getItem().is(Items.RAW_IRON)) {
                raw += it.getItem().getCount();
                if (it.distanceToSqr(ore.getX() + 0.5, ore.getY() + 0.5, ore.getZ() + 0.5) > 4) far++;
            }
        }
        pickDamage = tester.getMainHandItem().getDamageValue();
        if (raw != veinBlocks.size()) fails.add("vein: expected " + veinBlocks.size() + " raw iron, found " + raw);
        if (far > 0) fails.add("vein: " + far + " drops were not brought to the first ore");
        if (pickDamage != veinBlocks.size()) fails.add("vein: pickaxe damage " + pickDamage + ", expected " + veinBlocks.size());
        FellVein.LOG.info("FELLVEIN smoke: vein mined, {} raw iron, pickaxe damage {}", raw, pickDamage);
    }

    private static void finish() {
        result = fails.isEmpty() ? "OK" : String.join("; ", fails);
        if (fails.isEmpty()) FellVein.LOG.info("FELLVEIN SMOKE OK");
        else FellVein.LOG.error("FELLVEIN SMOKE FAIL: {}", result);
        if (SERVER && FMLEnvironment.dist.isDedicatedServer()) server.halt(false);
    }

    // ------------------------------------------------------------------ client: screenshots of the fall

    private static int shots;
    private static long doneAt = -1, seenAt = -1;
    private static volatile String clientFail;

    @SubscribeEvent
    public static void clientTick(TickEvent.ClientTickEvent e) {
        if (!CLIENT || e.phase != TickEvent.Phase.END || !FMLEnvironment.dist.isClient()) return;
        Client.tick();
    }

    /** Kept in its own class so the dedicated server never loads client classes. */
    static final class Client {
        static void tick() {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null) return;
            long now = mc.level.getGameTime();
            if (fellGameTime > 0 && seenAt < 0 && base != null) {
                var seen = mc.level.getEntitiesOfClass(FallingTreeEntity.class, new AABB(base).inflate(20));
                if (!seen.isEmpty()) {
                    seenAt = now;
                    // the cut log falls with the tree: no log left standing in the world, and it is in the falling tree
                    if (!mc.level.getBlockState(base).isAir())
                        clientFail = "client: the cut log was still standing when the tree started to fall";
                    FallingTreeEntity tree = seen.get(0);
                    boolean hasCut = false;
                    for (int i = 0; i < tree.blockCount(); i++)
                        if (tree.blockState(i).is(Blocks.OAK_LOG) && tree.blockOffset(i).y() < 0.5f) hasCut = true;
                    if (!hasCut) clientFail = "client: the cut log is missing from the falling tree";
                    FellVein.LOG.info("FELLVEIN client sees the falling tree, cut log {}", mc.level.getBlockState(base));
                }
            }
            if (seenAt > 0) {
                long[] at = {1, 4, 8, 12, 17, 30};
                for (int i = 0; i < at.length; i++)
                    if (shots == i && now >= seenAt + at[i]) { shot(mc, "tree_" + at[i]); shots++; }
            }
            if (veinGameTime > 0 && shots == 6 && now >= veinGameTime + 3) { shot(mc, "vein_3"); shots++; }
            if (result != null && doneAt < 0) doneAt = now;
            if (doneAt > 0 && now >= doneAt + 20) {
                String r = clientFail != null ? clientFail : seenAt < 0 ? "client: never saw the falling tree" : result;
                if ("OK".equals(r)) FellVein.LOG.info("FELLVEIN CLIENT SMOKE OK");
                else FellVein.LOG.error("FELLVEIN CLIENT SMOKE FAIL: {}", r);
                doneAt = Long.MAX_VALUE;
                mc.stop();
            }
        }

        static void shot(Minecraft mc, String name) {
            Screenshot.grab(mc.gameDirectory, "fellvein_" + name + ".png", mc.getMainRenderTarget(), msg -> {});
            FellVein.LOG.info("FELLVEIN screenshot {}", name);
        }
    }

    private SmokeTest() {}
}
