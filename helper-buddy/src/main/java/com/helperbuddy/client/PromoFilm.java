package com.helperbuddy.client;

import com.helperbuddy.HelperBuddy;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.entity.Mode;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.registry.HBRegistry;
import com.helperbuddy.talk.Talk;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.worldgen.features.TreeFeatures;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * CI promo shoot (-Dhelperbuddy.promo=true together with the client smoke test, portrait window under a virtual display
 * that ffmpeg records): stages the helper's best moments with a moving camera and no HUD. Every shot writes
 * "[promo] start/end NAME at EPOCH_MS" to the log so the recording can be cut afterwards.
 */
final class PromoFilm {
    static final boolean ON = Boolean.getBoolean("helperbuddy.promo");
    /** only these shots (comma list), or all when empty */
    private static final String ONLY = System.getProperty("helperbuddy.promo.only", "").trim();

    private static boolean want(String shot) {
        return ONLY.isEmpty() || java.util.Arrays.asList(ONLY.split(",")).contains(shot);
    }

    private static void add(List<ClientSmoke.Step> steps, String shot, ClientSmoke.Step st) {
        if (want(shot)) steps.add(st);
    }

    private PromoFilm() {}

    /** far from the spawn, where the server test may have left things */
    private static Vec3 base;
    private static Vec3 camSmooth, lookSmooth;
    private static final List<Integer> ids = new ArrayList<>();

    private static void mark(String what, String name) {
        HelperBuddy.LOG.info("[promo] {} {} at {}", what, name, System.currentTimeMillis());
    }

    // ------------------------------------------------------------------ camera (the player, flying, no HUD)

    /** puts the camera's eye at `eye` looking at `at`; cut = no blending from the last position */
    private static void cam(Minecraft mc, Vec3 eye, Vec3 at, boolean cut) {
        LocalPlayer p = mc.player;
        double dx = at.x - eye.x, dy = at.y - eye.y, dz = at.z - eye.z;
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
        float cur = p.getYRot();
        yaw = cur + Mth.wrapDegrees(yaw - cur);
        double fy = eye.y - p.getEyeHeight();
        p.getAbilities().flying = true;
        p.setDeltaMovement(Vec3.ZERO);
        p.setPos(eye.x, fy, eye.z);
        p.setYRot(yaw);
        p.setXRot(pitch);
        p.setYHeadRot(yaw);
        p.yBodyRot = yaw;
        if (cut) {
            p.xo = p.xOld = eye.x;
            p.yo = p.yOld = fy;
            p.zo = p.zOld = eye.z;
            p.yRotO = yaw;
            p.xRotO = pitch;
            p.yHeadRotO = yaw;
            p.yBodyRotO = yaw;
        }
    }

    /** eases the camera towards the wanted eye / target (k = how much of the way per tick) */
    private static void ease(Minecraft mc, Vec3 eye, Vec3 at, double k) {
        boolean cut = camSmooth == null;
        camSmooth = cut ? eye : camSmooth.lerp(eye, k);
        lookSmooth = cut ? at : lookSmooth.lerp(at, k);
        cam(mc, camSmooth, lookSmooth, cut);
    }

    private static void resetEase() {
        camSmooth = null;
        lookSmooth = null;
    }

    private static Vec3 orbit(Vec3 c, double deg, double r, double up) {
        double a = Math.toRadians(deg);
        return c.add(Math.cos(a) * r, up, Math.sin(a) * r);
    }

    // ------------------------------------------------------------------ the set

    private static void clearAll(ServerPlayer sp) {
        for (Entity en : sp.serverLevel().getAllEntities())
            if (en instanceof HelperEntity || en instanceof Monster || en instanceof net.minecraft.world.entity.item.ItemEntity) en.discard();
    }

    private static HelperEntity spawn(ServerPlayer sp, Vec3 at, Vec3 face, int skin) {
        HelperEntity h = HBRegistry.HELPER.get().create(sp.serverLevel());
        if (h == null) return null;
        float yaw = (float) Math.toDegrees(Math.atan2(-(face.x - at.x), face.z - at.z));
        h.moveTo(at.x, at.y, at.z, yaw, 0);
        h.setYHeadRot(yaw);
        h.setYBodyRot(yaw);
        HelperEntity.initNew(h, sp);
        h.setSkin(skin);
        h.setMode(Mode.STAY);
        h.setTool(new ItemStack(Items.IRON_AXE));
        sp.serverLevel().addFreshEntity(h);
        synchronized (ids) {
            ids.add(h.getId());
        }
        return h;
    }

    private static void tree(ServerLevel l, BlockPos at, ResourceKey<ConfiguredFeature<?, ?>> key) {
        l.registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE).getHolder(key)
                .ifPresent(f -> f.value().place(l, l.getChunkSource().getGenerator(), l.random, at));
    }

    /** trees, grass and flowers round c, nothing inside the box (x0..x1, z0..z1) relative to c */
    private static void decorate(ServerLevel l, Vec3 c, int r, int x0, int x1, int z0, int z1, long seed, int trees) {
        RandomSource rnd = RandomSource.create(seed);
        int gy = Mth.floor(c.y);
        Block[] flowers = {Blocks.DANDELION, Blocks.POPPY, Blocks.CORNFLOWER, Blocks.OXEYE_DAISY, Blocks.AZURE_BLUET};
        for (int i = 0; i < r * r * 1.4; i++) {
            int x = rnd.nextInt(2 * r + 1) - r, z = rnd.nextInt(2 * r + 1) - r;
            if (x >= x0 && x <= x1 && z >= z0 && z <= z1) continue;
            BlockPos p = BlockPos.containing(c.x + x, gy, c.z + z);
            if (!l.getBlockState(p).isAir() || !l.getBlockState(p.below()).is(Blocks.GRASS_BLOCK)) continue;
            BlockState s = rnd.nextInt(5) == 0 ? flowers[rnd.nextInt(flowers.length)].defaultBlockState() : Blocks.GRASS.defaultBlockState();
            l.setBlock(p, s, 2);
        }
        List<ResourceKey<ConfiguredFeature<?, ?>>> kinds = List.of(TreeFeatures.OAK, TreeFeatures.BIRCH, TreeFeatures.FANCY_OAK, TreeFeatures.OAK);
        int placed = 0;
        for (int i = 0; i < trees * 12 && placed < trees; i++) {
            int x = rnd.nextInt(2 * r + 1) - r, z = rnd.nextInt(2 * r + 1) - r;
            if (x >= x0 - 3 && x <= x1 + 3 && z >= z0 - 3 && z <= z1 + 3) continue;
            BlockPos p = BlockPos.containing(c.x + x, gy, c.z + z);
            l.setBlock(p, Blocks.AIR.defaultBlockState(), 2);
            tree(l, p, kinds.get(rnd.nextInt(kinds.size())));
            placed++;
        }
    }

    private static void world(ServerPlayer sp, long time) {
        ServerLevel l = sp.serverLevel();
        l.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, sp.server);
        l.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, sp.server);
        l.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, sp.server);
        l.setWeatherParameters(6000, 0, false, false);
        l.setDayTime(time);
        sp.setGameMode(GameType.CREATIVE);
        HBConfig.HOUSE_COOLDOWN.set(0);
        HBConfig.BUSY_COOLDOWN.set(0);
    }

    private static List<HelperEntity> clientHelpers(Minecraft mc) {
        List<HelperEntity> out = new ArrayList<>();
        if (mc.level == null) return out;
        for (Entity e : mc.level.entitiesForRendering()) if (e instanceof HelperEntity h) out.add(h);
        return out;
    }

    /** the middle of what has been built in the box (relative to spot), and its size; null before anything is built */
    private static double[] builtBox(Minecraft mc, Vec3 spot) {
        int gy = Mth.floor(spot.y);
        double sx = 0, sy = 0, sz = 0;
        int n = 0, minX = 999, maxX = -999, maxY = -999, minZ = 999, maxZ = -999;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = -28; x <= 28; x++)
            for (int z = -6; z <= 40; z++)
                for (int y = -1; y <= 30; y++) {
                    m.set(Mth.floor(spot.x) + x, gy + y, Mth.floor(spot.z) + z);
                    BlockState s = mc.level.getBlockState(m);
                    if (s.isAir() || s.canBeReplaced() || s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.DIRT) || s.is(Blocks.BEDROCK)) continue;
                    sx += x;
                    sy += y;
                    sz += z;
                    n++;
                    minX = Math.min(minX, x);
                    maxX = Math.max(maxX, x);
                    minZ = Math.min(minZ, z);
                    maxZ = Math.max(maxZ, z);
                    maxY = Math.max(maxY, y);
                }
        if (n < 8) return null;
        return new double[] {spot.x + (minX + maxX) / 2.0 + 0.5, gy + Math.max(2, maxY / 2.0), spot.z + (minZ + maxZ) / 2.0 + 0.5,
                Math.max(maxX - minX, maxZ - minZ), maxY, n};
    }

    // ------------------------------------------------------------------ the shots

    static void film(Minecraft mc, List<ClientSmoke.Step> steps) {
        Vec3 o = mc.player.position();
        base = new Vec3(Math.floor(o.x) + 320.5, o.y, Math.floor(o.z) + 0.5);
        HelperBuddy.LOG.info("[promo] base {}", base);
        // setup
        steps.add(t -> {
            if (t == 0) {
                mc.options.hideGui = true;
                mc.options.gamma().set(1.0);
                mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
                ClientSmoke.server(sp -> {
                    world(sp, 1000);
                    clearAll(sp);
                    sp.teleportTo(sp.serverLevel(), base.x, base.y + 2, base.z, 0f, 0f);
                    sp.getAbilities().flying = true;
                    sp.onUpdateAbilities();
                });
            }
            return t >= 60;
        });

        // the builds: a house, a hotel and a statue, each filmed from a slow orbit that follows what is built
        String[][] builds = {{"standard", "house"}, {"church", "church"}, {"barn", "barn"}};
        for (int bi = 0; bi < builds.length; bi++) {
            final String[] b = builds[bi];
            final int fbi = bi;
            final Vec3 spot = base.add(-90 * (bi + 1), 0, 0);
            final int[] doneAt = {-1};
            final double[] box = {spot.x, spot.y + 3, spot.z + 14, 12, 6, 0};
            final double startAng = bi == 1 ? 215 : 235;
            add(steps, "build_" + b[1], t -> {
                if (t == 0) {
                    resetEase();
                    ClientSmoke.server(sp -> {
                        world(sp, fbi == 1 ? 1500 : 2500);
                        clearAll(sp);
                        sp.teleportTo(sp.serverLevel(), spot.x, spot.y, spot.z, 0f, 10f);
                        decorate(sp.serverLevel(), spot.add(0, 0, 18), 40, -30, 30, -26, 24, 11 + 7L * fbi, 22);
                    });
                }
                if (t < 58) cam(mc, spot.add(0, 1.62, 0), spot.add(0, 1.62, 10), true);
                if (t == 50) ClientSmoke.server(sp -> {
                    HBConfig.HOUSE_COOLDOWN.set(0);
                    HBConfig.BUSY_COOLDOWN.set(0);
                    sp.teleportTo(sp.serverLevel(), spot.x, spot.y, spot.z, 0f, 10f);
                    HelperEntity h = spawn(sp, spot.add(1.5, 0, -1), spot.add(0, 0, 10), 3 + fbi);
                    Gen.Opts op = new Gen.Opts();
                    op.type = b[0];
                    op.speed = 3;
                    op.floors = null;
                    Talk.buildFromMenu(sp, h, op);
                });
                if (t < 58) return false;
                if (t == 60) mark("start", "build_" + b[1]);
                if (t >= 60 && t % 10 == 0) {
                    double[] bb = builtBox(mc, spot);
                    if (bb != null) System.arraycopy(bb, 0, box, 0, 6);
                }
                Vec3 c = new Vec3(box[0], box[1], box[2]);
                double r = Math.max(15, box[3] * 1.25 + 6);
                double ang = startAng + (t - 58) * 0.12;
                ease(mc, orbit(c, ang, r, Math.max(6, r * 0.42)), c, t < 60 ? 1 : 0.04);
                if (t >= 60 && t % 40 == 0 && doneAt[0] < 0) {
                    final int now = t;
                    ClientSmoke.server(sp -> {
                        for (Entity en : sp.serverLevel().getAllEntities())
                            if (en instanceof HelperEntity h && !h.brain().build().active() && doneAt[0] < 0) {
                                doneAt[0] = now;
                                h.act("cheer");
                            }
                    });
                }
                if (doneAt[0] > 0 && t == doneAt[0] + 1) {
                    mark("built", "build_" + b[1]);
                    HelperBuddy.LOG.info("[promo] {} box {} {} {} size {} height {} blocks {}", b[1], box[0], box[1], box[2], box[3], box[4], box[5]);
                }
                boolean end = (doneAt[0] > 0 && t >= doneAt[0] + 120) || t >= 1500;
                if (end) mark("end", "build_" + b[1]);
                return end;
            });
        }

        // hello: close up, it waves, jumps, flips and plays peekaboo
        final Vec3 meadow = base;
        add(steps, "hello", t -> {
            Vec3 hp = meadow.add(0, 0, 3);
            if (t == 0) {
                resetEase();
                ClientSmoke.server(sp -> {
                    world(sp, 1000);
                    // the low camera puts the player's feet in the ground; as a spectator (no collision) the
                    // server no longer pulls it back every tick, which made the close-up jump back and forth
                    sp.setGameMode(GameType.SPECTATOR);
                    clearAll(sp);
                    sp.teleportTo(sp.serverLevel(), meadow.x, meadow.y, meadow.z, 0f, 0f);
                    decorate(sp.serverLevel(), meadow, 36, -6, 6, -8, 8, 5, 26);
                });
            }
            if (t == 40) ClientSmoke.server(sp -> spawn(sp, hp, meadow, 0));
            Vec3 eye = meadow.add(0.15, 1.05, 0.9 + Math.min(1, t / 200.0) * 0.35);
            cam(mc, eye, hp.add(0, 0.75, 0), t < 2);
            if (t == 70) mark("start", "hello");
            String[] seq = {"wave", "hello_jump", "cheer_flip", "spin", "salute_quick"};
            int i = (t - 80) / 40;
            if (t >= 80 && (t - 80) % 40 == 0 && i < seq.length) {
                final String a = seq[i];
                ClientSmoke.server(sp -> {
                    for (Entity en : sp.serverLevel().getAllEntities())
                        if (en instanceof HelperEntity h) {
                            if (a.equals("wave")) h.act("wave");
                            else h.actExact(a);
                        }
                });
            }
            if (t == 80 + 40 * seq.length) for (HelperEntity h : clientHelpers(mc)) h.triggerAnim("fidget", "peekaboo");
            boolean end = t >= 80 + 40 * seq.length + 50;
            if (end) mark("end", "hello");
            return end;
        });

        // chopping: told in Thai to chop wood; the camera follows it to the trees
        final Vec3 grove = base.add(0, 0, -90);
        add(steps, "chop", t -> {
            if (t == 0) {
                resetEase();
                ClientSmoke.server(sp -> {
                    world(sp, 1000);
                    clearAll(sp);
                    ServerLevel l = sp.serverLevel();
                    sp.teleportTo(l, grove.x - 4, grove.y + 2, grove.z - 4, 0f, 0f);
                    decorate(l, grove, 30, -5, 5, -6, 4, 41, 10);
                    tree(l, BlockPos.containing(grove.x + 2, grove.y, grove.z + 5), TreeFeatures.OAK);
                    tree(l, BlockPos.containing(grove.x - 3, grove.y, grove.z + 6), TreeFeatures.BIRCH);
                    tree(l, BlockPos.containing(grove.x + 5, grove.y, grove.z + 9), TreeFeatures.OAK);
                    tree(l, BlockPos.containing(grove.x - 1, grove.y, grove.z + 10), TreeFeatures.OAK);
                });
            }
            if (t == 30) ClientSmoke.server(sp -> spawn(sp, grove, grove.add(-4, 0, -4), 1));
            List<HelperEntity> hs = clientHelpers(mc);
            Vec3 hp = hs.isEmpty() ? grove : hs.get(0).position();
            double a = 225 + t * 0.05;
            Vec3 want = orbit(hp, a, 4.2, 2.3);
            ease(mc, want, hp.add(0, 0.9, 0), t < 3 ? 1 : 0.06);
            if (t == 60) {
                mark("start", "chop");
                ClientSmoke.server(sp -> {
                    for (Entity en : sp.serverLevel().getAllEntities())
                        if (en instanceof HelperEntity h) Talk.handle(sp, h, "ตัดไม้");
                });
            }
            if (t == 100) ClientSmoke.server(sp -> {
                for (Entity en : sp.serverLevel().getAllEntities())
                    if (en instanceof HelperEntity h) {
                        HelperBuddy.LOG.info("[promo] chop mode after the order: {}", h.mode());
                        if (h.mode() != Mode.CHOP) h.setMode(Mode.CHOP);
                    }
            });
            if (t > 60 && t % 40 == 0) ClientSmoke.server(sp -> {
                int logs = 0;
                for (Entity en : sp.serverLevel().getAllEntities())
                    if (en instanceof net.minecraft.world.entity.item.ItemEntity it && it.getItem().is(net.minecraft.tags.ItemTags.LOGS)) logs += it.getItem().getCount();
                HelperBuddy.LOG.info("[promo] chop logs on the ground {} at {}", logs, System.currentTimeMillis());
            });
            boolean end = t >= 1000;
            if (end) mark("end", "chop");
            return end;
        });

        // fighting: husks come, it fights them off with a sword
        final Vec3 arena = base.add(0, 0, 90);
        add(steps, "fight", t -> {
            Vec3 cam = arena.add(-3.2, 1.5, -1.2);
            if (t == 0) {
                resetEase();
                ClientSmoke.server(sp -> {
                    world(sp, 12400);
                    sp.server.setDifficulty(net.minecraft.world.Difficulty.NORMAL, true);
                    clearAll(sp);
                    sp.teleportTo(sp.serverLevel(), cam.x, cam.y - 1.62, cam.z, 0f, 0f);
                    decorate(sp.serverLevel(), arena.add(0, 0, 8), 34, -10, 10, -8, 14, 23, 18);
                });
            }
            if (t == 40) ClientSmoke.server(sp -> {
                HelperEntity h = spawn(sp, arena.add(0, 0, 2), arena.add(0, 0, 10), 6);
                if (h != null) {
                    h.setTool(new ItemStack(Items.DIAMOND_SWORD));
                    h.setMode(Mode.GUARD);
                }
            });
            List<HelperEntity> hs = clientHelpers(mc);
            Vec3 hp = hs.isEmpty() ? arena.add(0, 0, 3) : hs.get(0).position();
            ease(mc, cam, hp.add(0, 0.8, 1.5), t < 3 ? 1 : 0.08);
            if (t == 70) {
                mark("start", "fight");
                ClientSmoke.server(sp -> {
                    ServerLevel l = sp.serverLevel();
                    for (int i = 0; i < 4; i++) {
                        Vec3 p = arena.add(-3 + i * 2.2, 0, 9 + (i % 2) * 1.5);
                        var z = EntityType.HUSK.create(l);
                        if (z == null) continue;
                        z.moveTo(p.x, p.y, p.z, 180f, 0);
                        z.finalizeSpawn(l, l.getCurrentDifficultyAt(BlockPos.containing(p)), MobSpawnType.COMMAND, null, null);
                        z.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
                        z.setBaby(false);
                        l.addFreshEntity(z);
                    }
                });
            }
            if (t > 90 && t % 20 == 0) ClientSmoke.server(sp -> {
                int alive = 0;
                for (Entity en : sp.serverLevel().getAllEntities()) if (en instanceof Monster m && m.isAlive()) alive++;
                HelperBuddy.LOG.info("[promo] fight monsters left {} at {}", alive, System.currentTimeMillis());
            });
            boolean end = t >= 700;
            if (end) mark("end", "fight");
            return end;
        });

        // all the outfits in a row, the camera glides past them as they wave
        final Vec3 row = base.add(90, 0, 0);
        final int n = HelperEntity.SKINS;
        add(steps, "skins", t -> {
            double len = (n - 1) * 1.25;
            if (t == 0) {
                resetEase();
                ClientSmoke.server(sp -> {
                    world(sp, 1000);
                    sp.setGameMode(GameType.SPECTATOR); // low camera: see the close-up shot
                    clearAll(sp);
                    sp.teleportTo(sp.serverLevel(), row.x, row.y + 1, row.z - 3, 0f, 0f);
                    decorate(sp.serverLevel(), row.add(len / 2, 0, 4), 34, -16, (int) len + 16, -6, 6, 31, 20);
                });
            }
            if (t == 40) ClientSmoke.server(sp -> {
                for (int i = 0; i < n; i++) spawn(sp, row.add(i * 1.25, 0, 0), row.add(i * 1.25, 0, -6), i);
            });
            double u = Mth.clamp((t - 60) / 260.0, 0, 1);
            u = u * u * (3 - 2 * u);
            double x = -1.5 + u * (len + 3);
            cam(mc, row.add(x, 1.25, -2.6), row.add(x + 1.6, 0.85, 0), t < 2);
            if (t == 60) mark("start", "skins");
            if (t >= 60 && t % 8 == 0) {
                final int k = (t - 60) / 8;
                if (k < n) ClientSmoke.server(sp -> {
                    for (Entity en : sp.serverLevel().getAllEntities())
                        if (en instanceof HelperEntity h && Math.abs(h.getX() - (row.x + k * 1.25)) < 0.3) h.act(k % 3 == 0 ? "cheer" : "wave");
                });
            }
            boolean end = t >= 340;
            if (end) mark("end", "skins");
            return end;
        });

        // the squad: three helpers run after the camera across the meadow
        add(steps, "squad", t -> {
            Vec3 start = meadow.add(0, 0, -6);
            if (t == 0) {
                resetEase();
                ClientSmoke.server(sp -> {
                    world(sp, 1000);
                    clearAll(sp);
                    sp.teleportTo(sp.serverLevel(), start.x, start.y + 1, start.z, 180f, 0f);
                });
            }
            if (t == 30) ClientSmoke.server(sp -> {
                int[] skins = {0, 7, 10};
                for (int i = 0; i < 3; i++) {
                    HelperEntity h = spawn(sp, start.add(-1.6 + i * 1.6, 0, -3 - (i == 1 ? 0 : 1)), start, skins[i]);
                    if (h != null) h.setMode(Mode.FOLLOW);
                }
            });
            double back = t < 60 ? 0 : (t - 60) * 0.21;
            Vec3 eye = start.add(0.3, 1.7, back);
            cam(mc, eye, eye.add(0, -0.6, -6), t < 2);
            if (t == 60) mark("start", "squad");
            boolean end = t >= 300;
            if (end) mark("end", "squad");
            return end;
        });
        steps.add(t -> {
            mark("end", "all");
            return true;
        });
    }
}
