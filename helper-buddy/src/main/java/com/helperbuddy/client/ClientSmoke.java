package com.helperbuddy.client;

import com.helperbuddy.net.Menus;
import com.helperbuddy.HelperBuddy;
import com.helperbuddy.brain.Bag;
import com.helperbuddy.client.screen.HelperScreen;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.entity.Mode;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.net.HBNet;
import com.helperbuddy.registry.HBRegistry;
import com.helperbuddy.talk.Talk;
import com.helperbuddy.talk.AiBridge;
import com.helperbuddy.talk.AiDesign;
import com.helperbuddy.config.HBConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.function.Consumer;

/**
 * CI only (-Dhelperbuddy.clientsmoke=true, quick play into the world "smoke" under a virtual display): shows the
 * helper in every skin and pose, opens every screen, lets it build and talk, and takes screenshots of each.
 */
@Mod.EventBusSubscriber(modid = HelperBuddy.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class ClientSmoke {
    private static final boolean ON = Boolean.getBoolean("helperbuddy.clientsmoke");

    private ClientSmoke() {}

    interface Step {
        boolean tick(int t);
    }

    private static final List<Step> STEPS = new ArrayList<>();
    private static int stepIndex = -1, stepTick, waitTicks, shotNo, inWorldTicks;
    private static boolean built, done, menuOpened;
    private static final boolean MENU_LOAD = Boolean.getBoolean("helperbuddy.menuload");
    private static Vec3 origin = Vec3.ZERO;
    private static Vec3 lookAt;

    @SubscribeEvent
    public static void onTick(TickEvent.ClientTickEvent e) {
        if (!ON || done || e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        try {
            mc.options.pauseOnLostFocus = false;
            if (mc.player == null || mc.level == null) {
                waitTicks++;
                // CI on a real install: the world is opened from the title screen, like a player would
                if (MENU_LOAD && !menuOpened && mc.screen instanceof net.minecraft.client.gui.screens.TitleScreen && waitTicks > 40) {
                    menuOpened = true;
                    //#if MC>=12100
                    //$$ mc.createWorldOpenFlows().openWorld("smoke", () -> {});
                    //#else
                    mc.createWorldOpenFlows().loadLevel(mc.screen, "smoke");
                    //#endif
                }
                //#if MC>=12100
            //$$ if (waitTicks == 900) mc.createWorldOpenFlows().openWorld("smoke", () -> {});
            //#else
            if (waitTicks == 900) mc.createWorldOpenFlows().loadLevel(mc.screen, "smoke");
            //#endif
                if (waitTicks > 2400) fail("never got into the world");
                return;
            }
            inWorldTicks++;
            if (inWorldTicks < 100) return;
            if (!built) build(mc);
            if (lookAt != null && mc.player.isAlive()) face(mc, lookAt);
            if (stepIndex >= STEPS.size()) return;
            if (STEPS.get(stepIndex).tick(stepTick++)) {
                stepIndex++;
                stepTick = 0;
                if (stepIndex >= STEPS.size()) {
                    HelperBuddy.LOG.info("[client smoke] took {} screenshots", shotNo);
                    HelperBuddy.LOG.info("CLIENT SMOKE OK");
                    STEPS.add(t -> {
                        if (t == 40) {
                            done = true;
                            mc.stop();
                        }
                        return false;
                    });
                }
            }
        } catch (Throwable ex) {
            HelperBuddy.LOG.error("[client smoke] step {} failed", stepIndex, ex);
            stepIndex++;
            stepTick = 0;
        }
    }

    private static void fail(String why) {
        HelperBuddy.LOG.error("[client smoke] FAILED: {} (com.helperbuddy)", why);
        done = true;
        Minecraft.getInstance().stop();
    }

    private static void shot(String name) {
        Minecraft mc = Minecraft.getInstance();
        Screenshot.grab(mc.gameDirectory, String.format("%03d_%s.png", ++shotNo, name), mc.getMainRenderTarget(), c -> {});
    }

    static void server(Consumer<ServerPlayer> action) {
        Minecraft mc = Minecraft.getInstance();
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null || mc.player == null) return;
        UUID id = mc.player.getUUID();
        server.execute(() -> {
            ServerPlayer sp = server.getPlayerList().getPlayer(id);
            if (sp == null) return;
            try {
                action.accept(sp);
            } catch (Throwable ex) {
                HelperBuddy.LOG.error("[client smoke] server action failed", ex);
            }
        });
    }

    private static void face(Minecraft mc, Vec3 target) {
        Vec3 eye = mc.player.getEyePosition();
        double dx = target.x - eye.x, dy = target.y - eye.y, dz = target.z - eye.z;
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
        mc.player.setYRot(yaw);
        mc.player.setXRot(pitch);
        mc.player.yRotO = yaw;
        mc.player.xRotO = pitch;
        mc.player.setYHeadRot(yaw);
        mc.player.yBodyRot = yaw;
    }

    static HelperEntity helper;

    private static void clearHelpers(ServerPlayer sp) {
        for (Entity en : sp.serverLevel().getAllEntities()) if (en instanceof HelperEntity) en.discard();
    }

    private static HelperEntity spawn(ServerPlayer sp, Vec3 at, int skin) {
        HelperEntity h = HBRegistry.HELPER.get().create(sp.serverLevel());
        if (h == null) return null;
        float yaw = (float) Math.toDegrees(Math.atan2(-(origin.x - at.x), origin.z - at.z));
        h.moveTo(at.x, at.y, at.z, yaw, 0);
        h.setYHeadRot(yaw);
        h.setYBodyRot(yaw);
        HelperEntity.initNew(h, sp);
        h.setSkin(skin);
        h.setMode(Mode.STAY);
        h.setTool(new ItemStack(Items.IRON_PICKAXE));
        sp.serverLevel().addFreshEntity(h);
        return h;
    }

    private static void pin(ServerPlayer sp) {
        sp.teleportTo(origin.x, origin.y, origin.z);
        sp.setDeltaMovement(Vec3.ZERO);
    }

    private static void build(Minecraft mc) {
        built = true;
        stepIndex = 0;
        origin = mc.player.position();
        HelperBuddy.LOG.info("[client smoke] in the world at {}", origin);
        if (PromoFilm.ON) {
            PromoFilm.film(mc, STEPS);
            return;
        }
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                ServerLevel l = sp.serverLevel();
                l.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, sp.server);
                l.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, sp.server);
                l.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, sp.server);
                l.setDayTime(6000);
                sp.setGameMode(GameType.CREATIVE);
                clearHelpers(sp);
                pin(sp);
                helper = spawn(sp, origin.add(0, 0, 3), 0);
            });
            if (t == 20) lookAt = origin.add(0, 1.2, 3);
            if (t == 40) shot("helper_front");
            return t >= 44;
        });
        // every skin in a row
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                pin(sp);
                for (int i = 0; i < HelperEntity.SKINS; i++) spawn(sp, origin.add((i % 6 - 2.5) * 1.3, 0, 4 + (i / 6) * 1.6), i);
            });
            if (t == 5) lookAt = origin.add(0, 1.0, 5);
            if (t == 30) shot("skins");
            return t >= 34;
        });
        // poses
        String[] poses = {"sit", "ko", "work", "wave", "cheer", "walk"};
        for (String pose : poses) {
            STEPS.add(t -> {
                if (t == 0) server(sp -> {
                    clearHelpers(sp);
                    pin(sp);
                    helper = spawn(sp, origin.add(0, 0, 2.6), 1);
                });
                if (t == 5) {
                    lookAt = origin.add(0, 1.0, 2.6);
                    server(sp -> {
                        HelperEntity h = first(sp);
                        if (h == null) return;
                        switch (pose) {
                            case "sit" -> h.setSitting(true);
                            case "ko" -> h.knockOut();
                            case "work" -> h.setWorking(true);
                            case "walk" -> h.setMode(Mode.FOLLOW);
                            default -> {
                            }
                        }
                    });
                }
                if (t == 12 && (pose.equals("wave") || pose.equals("cheer"))) server(sp -> {
                    HelperEntity h = first(sp);
                    if (h != null) h.act(pose);
                });
                if (t == 30) shot("pose_" + pose);
                return t >= 34;
            });
        }
        // every action variant (played by the server) and every fidget (played here) runs once, with a few screenshots
        final String[] acts = com.helperbuddy.entity.AnimSet.actionAnims().toArray(new String[0]);
        final String[] fid = com.helperbuddy.entity.AnimSet.FIDGETS;
        final int total = acts.length + fid.length;
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                pin(sp);
                helper = spawn(sp, origin.add(0, 0, 2.6), 2);
            });
            if (t == 5) lookAt = origin.add(0, 1.0, 2.6);
            int i = (t - 10) / 12;
            if (t >= 10 && i < total && (t - 10) % 12 == 0) {
                if (i < acts.length) {
                    String a = acts[i];
                    server(sp -> {
                        HelperEntity h = first(sp);
                        if (h != null) h.actExact(a);
                    });
                } else {
                    if (helper != null && mc.level != null && mc.level.getEntity(helper.getId()) instanceof HelperEntity c) c.triggerAnim("fidget", fid[i - acts.length]);
                }
            }
            if (t >= 10 && i < total && (t - 10) % 12 == 6 && i % 10 == 0) shot("anim_" + (i < acts.length ? acts[i] : fid[i - acts.length]));
            if (t == 10 + 12 * total) HelperBuddy.LOG.info("[client smoke] played {} action and {} fidget animations", acts.length, fid.length);
            return t >= 10 + 12 * total + 4;
        });
        // screens
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                pin(sp);
                helper = spawn(sp, origin.add(0, 0, 3), 2);
                Bag.add(helper, new ItemStack(Items.OAK_LOG, 32));
            });
            if (t == 10) server(sp -> {
                HelperEntity h = first(sp);
                if (h != null) Menus.openMenu(sp, h);
            });
            if (t == 30) shot("menu_main");
            return t >= 32;
        });
        for (String tab : new String[] {"jobs", "build", "settings", "talk", "ai", "voice", "ollama"}) {
            STEPS.add(t -> {
                if (t == 0 && mc.screen instanceof HelperScreen hs) mc.setScreen(new HelperScreen(hs.data(), tab));
                if (t == 12) shot("menu_" + tab);
                return t >= 14;
            });
        }
        STEPS.add(t -> {
            if (t == 0) {
                mc.setScreen(null);
                server(Menus::openBook);
            }
            if (t == 20) shot("command_book");
            if (t == 22) mc.setScreen(null);
            return t >= 24;
        });
        // Mods -> Helper Buddy -> Config: the settings screen opens and shows the house cooldown
        STEPS.add(t -> {
            if (t == 0) {
                //#if FORGE && MC<12100
                boolean cfg = net.minecraftforge.fml.ModList.get().getModContainerById(HelperBuddy.MODID)
                        .flatMap(c -> c.getCustomExtension(net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory.class)).isPresent();
                HelperBuddy.LOG.info("[client smoke] Mods list config button: {}", cfg);
                if (!cfg) {
                    fail("no config screen for the Mods list");
                    return true;
                }
                //#endif
                mc.setScreen(new SettingsScreen(null));
            }
            if (t == 10) {
                boolean found = false;
                if (mc.screen instanceof SettingsScreen ss)
                    for (var c : ss.children())
                        if (c instanceof net.minecraft.client.gui.components.AbstractWidget w && (w.getMessage().getString().contains("House cooldown") || w.getMessage().getString().contains("คูลดาวน์สร้างบ้าน"))) found = true;
                HelperBuddy.LOG.info("[client smoke] settings screen has the house cooldown: {}", found);
                if (!found) {
                    fail("the settings screen has no house cooldown");
                    return true;
                }
                shot("settings_screen");
            }
            if (t == 12) mc.setScreen(new AiSettingsScreen(null));
            if (t == 22) {
                boolean found = false;
                if (mc.screen instanceof AiSettingsScreen as)
                    for (var c : as.children())
                        if (c instanceof net.minecraft.client.gui.components.AbstractWidget w && (w.getMessage().getString().contains("AI designs") || w.getMessage().getString().contains("AI ออกแบบ"))) found = true;
                HelperBuddy.LOG.info("[client smoke] AI settings screen has the AI designs switch: {}", found);
                if (!found) {
                    fail("the AI settings screen has no AI designs switch");
                    return true;
                }
                shot("ai_settings_screen");
            }
            if (t == 24) mc.setScreen(null);
            return t >= 26;
        });
        // dying keeps the command book: it comes back on respawn
        final int[] deadAt = {-1};
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                sp.getInventory().clearContent();
                sp.getInventory().add(new ItemStack(HBRegistry.COMMAND_BOOK.get()));
                sp.getInventory().add(new ItemStack(Items.BREAD, 3));
            });
            if (t == 5) server(sp -> sp.hurt(sp.damageSources().genericKill(), Float.MAX_VALUE));
            boolean dead = mc.player == null || !mc.player.isAlive() || mc.screen instanceof net.minecraft.client.gui.screens.DeathScreen;
            if (dead && deadAt[0] < 0) deadAt[0] = t;
            if (deadAt[0] >= 0 && t == deadAt[0] + 20 && mc.player != null) {
                mc.player.respawn();
                mc.setScreen(null);
            }
            if (deadAt[0] >= 0 && t == deadAt[0] + 40) server(sp -> {
                boolean book = sp.getInventory().items.stream().anyMatch(it -> it.is(HBRegistry.COMMAND_BOOK.get()));
                HelperBuddy.LOG.info("[client smoke] command book after dying: {}", book);
                if (!book) HelperBuddy.LOG.error("[client smoke] the command book was lost on death (com.helperbuddy)");
                pin(sp);
            });
            if (t > 300) {
                HelperBuddy.LOG.error("[client smoke] the death test never finished (com.helperbuddy)");
                return true;
            }
            return deadAt[0] >= 0 && t >= deadAt[0] + 42;
        });
        // talking: an order chain and a question (the chat shows the answers)
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null) return;
                Talk.handle(sp, h, "ตัดไม้ 5 ท่อน แล้วเอามาให้");
                Talk.handle(sp, h, "where are diamonds?");
            });
            if (t == 10) mc.setScreen(new net.minecraft.client.gui.screens.ChatScreen(""));
            if (t == 30) shot("talk_chat");
            if (t == 32) mc.setScreen(null);
            return t >= 34;
        });
        // the cheeky helper: where is the village, remembering, what's around, 64 meat, two helpers chatting, leading the way
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null) return;
                h.setPersona("sassy");
                Talk.handle(sp, h, "หมู่บ้านอยู่ไหน");
                Talk.handle(sp, h, "จำไว้ว่าฉันชอบสีชมพู");
                Talk.handle(sp, h, "จำอะไรได้บ้าง");
                Talk.handle(sp, h, "หาเนื้อมา 64 อัน");
                HelperEntity h2 = spawn(sp, origin.add(1.5, 0, 3), 1);
                if (h2 != null) com.helperbuddy.talk.Banter.start(sp, h, h2);
            });
            if (t == 12) mc.setScreen(new net.minecraft.client.gui.screens.ChatScreen(""));
            if (t == 40) shot("talk_sassy");
            if (t == 120) shot("talk_banter");
            if (t == 124) {
                mc.setScreen(null);
                server(sp -> {
                    HelperEntity h = first(sp);
                    if (h != null) Talk.handle(sp, h, "พาไปหมู่บ้าน");
                });
            }
            if (t == 170) server(sp -> {
                HelperEntity h = first(sp);
                HelperBuddy.LOG.info("[client smoke] leading the way: {}", h == null ? null : h.mode());
                if (h == null || h.mode() != Mode.GUIDE) HelperBuddy.LOG.error("[client smoke] the helper did not lead the way to the village (com.helperbuddy)");
                if (h != null) {
                    Talk.handle(sp, h, "หยุด");
                    Talk.handle(sp, h, "ลืมเรื่องสีชมพู");
                    Talk.handle(sp, h, "be polite");
                }
            });
            if (t == 150) shot("guide");
            if (t == 180) {
                HelperBuddy.LOG.info("[client smoke] voice syllables played: {}", VoiceClient.played);
                if (VoiceClient.played == 0) HelperBuddy.LOG.error("[client smoke] the helper's voice never played (com.helperbuddy)");
            }
            return t >= 182;
        });
        // the mod's own voice, made on this computer: English from the jar, Thai downloaded once
        STEPS.add(t -> {
            if (t == 0) {
                float sec = LocalVoice.makeNow("Hello! I found some diamonds at X 120 Y 12 Z -40, follow me.", "c");
                HelperBuddy.LOG.info("[client smoke] own voice, English: {} s of speech, made in {} ms, rms {}", sec, LocalVoice.lastMillis, LocalVoice.lastRms);
                if (sec < 1f || LocalVoice.lastRms < 0.01f) HelperBuddy.LOG.error("[client smoke] the helper's own English voice made no speech (com.helperbuddy)");
                LocalVoice.startThaiDownload();
            }
            if (t > 0 && t % 40 == 0 && LocalVoice.thaiReady()) {
                float sec = LocalVoice.makeNow("สวัสดีครับ ผมเจอเพชร 21 ก้อน ตามผมมาเลย", "tiny");
                HelperBuddy.LOG.info("[client smoke] own voice, Thai: {} s of speech, made in {} ms, rms {}", sec, LocalVoice.lastMillis, LocalVoice.lastRms);
                if (sec < 1f) HelperBuddy.LOG.error("[client smoke] the helper's own Thai voice made no speech (com.helperbuddy)");
                return true;
            }
            if (t >= 2400) {
                HelperBuddy.LOG.warn("[client smoke] the Thai voice was not downloaded in time (network?)");
                return true;
            }
            return false;
        });
        // talking by voice: a recording (a hum here, no microphone in CI) goes to the server
        STEPS.add(t -> {
            if (t == 0) {
                short[] hum = new short[16000];
                for (int i = 0; i < hum.length; i++) hum[i] = (short) (6000 * Math.sin(2 * Math.PI * 220 * i / 16000.0));
                VoiceInput.send(mc, hum);
            }
            if (t == 30) server(sp -> {
                HelperBuddy.LOG.info("[client smoke] voice recordings received: {}", com.helperbuddy.talk.VoiceIn.received);
                if (com.helperbuddy.talk.VoiceIn.received == 0) HelperBuddy.LOG.error("[client smoke] the voice recording never reached the server (com.helperbuddy)");
            });
            if (t == 34) shot("voice_in");
            return t >= 36;
        });
        // building: a hotel and a random house, watched from the side
        String[][] builds = {{"hotel", "build_hotel"}, {"standard", "build_house"}, {"statue", "build_statue"}};
        for (int bi = 0; bi < builds.length; bi++) {
            final String[] b = builds[bi];
            final Vec3 spot = origin.add(-48 * (bi + 1), 0, 0);
            STEPS.add(t -> {
                if (t == 0) server(sp -> {
                    clearHelpers(sp);
                    sp.teleportTo(sp.serverLevel(), spot.x, spot.y, spot.z, 0f, 10f);
                    HelperEntity h = spawn(sp, spot.add(1.5, 0, -1), 3);
                    Gen.Opts o = new Gen.Opts();
                    o.type = b[0];
                    o.speed = 3;
                    o.floors = b[0].equals("hotel") ? 2 : null;
                    Talk.buildFromMenu(sp, h, o);
                });
                if (t == 2) lookAt = spot.add(0, 3, 14);
                if (t == 300) shot(b[1]);
                return t >= 302;
            });
        }
        // "build anything": a request with no plan goes to the AI chosen in the settings (a stand-in answers here, there is
        // no key on the build server). A useless answer and a timeout are told and not counted; a good one is built.
        final Vec3 aiSpot = origin.add(-48 * (builds.length + 1), 0, 0);
        final String[] aiProblem = {null};
        final Object[] saved = new Object[6];
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                sp.teleportTo(sp.serverLevel(), aiSpot.x, aiSpot.y, aiSpot.z, 0f, 10f);
                HelperEntity h = spawn(sp, aiSpot.add(1.5, 0, -1), 2);
                saved[0] = HBConfig.AI_ENABLED.get();
                saved[1] = HBConfig.AI_FOR_BUILDING.get();
                saved[2] = HBConfig.AI_PROVIDER.get();
                saved[3] = HBConfig.AI_KEY.get();
                saved[4] = HBConfig.AI_URL.get();
                saved[5] = HBConfig.AI_BUILDS_PER_DAY.get();
                HBConfig.AI_ENABLED.set(true);
                HBConfig.AI_FOR_BUILDING.set(true);
                HBConfig.AI_PROVIDER.set("anthropic");
                HBConfig.AI_KEY.set("");
                HBConfig.AI_URL.set("");
                HBConfig.AI_BUILDS_PER_DAY.set(2);
                if (AiDesign.ready() != AiDesign.Fail.NO_KEY) aiProblem[0] = "no key is not noticed";
                HBConfig.AI_KEY.set("test-key");
                HBConfig.afterReload = ClientSmoke::aiDesignOn;
                if (AiDesign.ready() != null) aiProblem[0] = "a key is not enough to ask the AI";
                if (AiDesign.fromReply(null, "java.net.http.HttpTimeoutException: request timed out", 32).fail() != AiDesign.Fail.TIMEOUT) aiProblem[0] = "a timeout is not told as one";
                if (AiDesign.fromReply(null, "401 invalid x-api-key", 32).fail() != AiDesign.Fail.BAD_KEY) aiProblem[0] = "a refused key is not told as one";
                AiBridge.stub = (sys, msgs) -> java.util.concurrent.CompletableFuture.completedFuture("Sorry, I can't draw dragons.");
                if (h != null) Talk.handle(sp, h, "สร้างมังกรยักษ์", false);
            });
            if (t == 8) server(sp -> {
                HelperEntity h = first(sp);
                aiDesignOn();
                if (h == null || h.brain().build().active()) aiProblem[0] = "a useless AI answer was built";
                else if (AiDesign.left(sp.getUUID()) != 2) aiProblem[0] = "a useless AI answer was counted";
                AiBridge.stub = (sys, msgs) -> {
                    AiBridge.lastError = "java.net.http.HttpTimeoutException: request timed out";
                    return java.util.concurrent.CompletableFuture.completedFuture(null);
                };
                if (h != null) Talk.handle(sp, h, "build a giant dragon", false);
            });
            if (t == 16) server(sp -> {
                HelperEntity h = first(sp);
                aiDesignOn();
                if (h == null || h.brain().build().active()) aiProblem[0] = "a timed out AI request was built";
                else if (AiDesign.left(sp.getUUID()) != 2) aiProblem[0] = "a timed out AI request was counted";
                AiBridge.stub = (sys, msgs) -> java.util.concurrent.CompletableFuture.completedFuture("Here it is:\n```json\n{\"name\":\"มังกรยักษ์\",\"boxes\":["
                        + "{\"from\":[2,0,2],\"to\":[9,4,12],\"block\":\"minecraft:green_concrete\",\"hollow\":true},"
                        + "{\"from\":[4,5,10],\"to\":[7,8,14],\"block\":\"minecraft:lime_concrete\"},"
                        + "{\"from\":[5,6,15],\"to\":[5,6,15],\"block\":\"minecraft:red_concrete\"},"
                        + "{\"from\":[0,3,5],\"to\":[1,3,9],\"block\":\"minecraft:dragon_wing_that_does_not_exist\"},"
                        + "{\"from\":[10,3,5],\"to\":[500,3,9],\"block\":\"minecraft:command_block\"},"
                        + "{\"from\":[5,0,2],\"to\":[6,2,2],\"block\":\"minecraft:air\"}]}\n```");
                if (h != null) Talk.handle(sp, h, "สร้างมังกรยักษ์", false);
            });
            if (t == 24) server(sp -> {
                HelperEntity h = first(sp);
                aiDesignOn();
                if (h == null || !h.brain().build().active()) aiProblem[0] = "the AI design was not built";
                else if (AiDesign.left(sp.getUUID()) != 1) aiProblem[0] = "the AI design was not counted";
                HBConfig.AI_BUILDS_PER_DAY.set(0);
                if (AiDesign.left(sp.getUUID()) != Integer.MAX_VALUE) aiProblem[0] = "0 designs a day is not 'no limit'";
                HBConfig.AI_BUILDS_PER_DAY.set(2);
                var r = AiDesign.fromReply("{\"boxes\":[{\"from\":[0,0,0],\"to\":[500,500,500],\"block\":\"minecraft:command_block\"}]}", "", 16);
                if (!r.ok() || r.blocks().stream().anyMatch(b -> b.x() > 15 || b.y() > 15 || b.z() > 15 || b.id().contains("command"))) aiProblem[0] = "an AI design goes past the size limit or keeps a forbidden block";
            });
            if (t == 28) {
                HelperBuddy.LOG.info("[client smoke] AI design: {}", aiProblem[0] == null ? "ok" : aiProblem[0]);
                if (aiProblem[0] != null) {
                    fail(aiProblem[0]);
                    return true;
                }
                lookAt = aiSpot.add(0, 3, 14);
            }
            if (t == 300) {
                shot("build_ai_dragon");
                server(sp -> {
                    AiBridge.stub = null;
                    HBConfig.afterReload = null;
                    HBConfig.AI_ENABLED.set((Boolean) saved[0]);
                    HBConfig.AI_FOR_BUILDING.set((Boolean) saved[1]);
                    HBConfig.AI_PROVIDER.set((String) saved[2]);
                    HBConfig.AI_KEY.set((String) saved[3]);
                    HBConfig.AI_URL.set((String) saved[4]);
                    HBConfig.AI_BUILDS_PER_DAY.set((Integer) saved[5]);
                });
            }
            return t >= 302;
        });
        // every typed order goes to the AI first (a stand-in answers here): its tool calls run as the body's own orders, a
        // model that can't use tools is read as text, the day's number of AI orders is kept, and when the AI can't be
        // reached the built-in brain does the order
        final Vec3 ordSpot = origin.add(-48 * (builds.length + 2), 0, 0);
        final String[] ord = {null};
        final Object[] ordSaved = new Object[7];
        final int[] calls = {0};
        final String[] lastSys = {""};
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                // stand on the ground there: the world's spawn can sit on something the server test left, and a helper
                // dropped from up high looks for planting spots around where it is still falling
                int gy = sp.serverLevel().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(ordSpot.x), (int) Math.floor(ordSpot.z));
                Vec3 at = new Vec3(ordSpot.x, gy, ordSpot.z);
                sp.teleportTo(sp.serverLevel(), at.x, at.y, at.z, 0f, 10f);
                HelperEntity h = spawn(sp, at.add(1.5, 0, -1), 3);
                if (h == null) {
                    ord[0] = "no helper for the AI orders";
                    return;
                }
                com.helperbuddy.brain.Bag.add(h, new ItemStack(Items.BIRCH_SAPLING, 2));
                ordSaved[0] = HBConfig.AI_ENABLED.get();
                ordSaved[1] = HBConfig.AI_FOR_COMMANDS.get();
                ordSaved[2] = HBConfig.AI_PROVIDER.get();
                ordSaved[3] = HBConfig.AI_KEY.get();
                ordSaved[4] = HBConfig.AI_URL.get();
                ordSaved[5] = HBConfig.AI_COMMANDS_PER_DAY.get();
                ordSaved[6] = HBConfig.AI_MODEL.get();
                HBConfig.AI_ENABLED.set(true);
                HBConfig.AI_FOR_COMMANDS.set(true);
                HBConfig.AI_PROVIDER.set("anthropic");
                HBConfig.AI_KEY.set("test-key");
                HBConfig.AI_URL.set("");
                HBConfig.AI_MODEL.set("");
                HBConfig.AI_COMMANDS_PER_DAY.set(3);
                HBConfig.afterReload = ClientSmoke::aiOrdersOn;
            });
            // the settings are put again right before each order: Forge reloads the settings file a moment after any
            // save (the game's or an earlier step's), which can quietly put back what the file held
            if (t == 2) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null || ord[0] != null) return;
                aiOrdersOn();
                Talk.aiChanged();
                AiBridge.stub = (sys, msgs) -> {
                    calls[0]++;
                    lastSys[0] = sys;
                    return java.util.concurrent.CompletableFuture.completedFuture("{\"tool_calls\":[{\"name\":\"plant_trees\",\"args\":{\"kind\":\"birch\",\"count\":2}}],\"reply\":\"\"}");
                };
                HelperBuddy.LOG.info("[client smoke] AI orders set up: ai on {}, orders through the AI {}, instant {}, orders left {}, stub {}", AiBridge.enabled(), HBConfig.AI_FOR_COMMANDS.get(),
                        Talk.instant("ช่วยปลูกต้นเบิร์ชหน่อยสองต้นนะ"), AiDesign.ordersLeft(sp.getUUID()), AiBridge.stub != null);
                Talk.handle(sp, h, "ช่วยปลูกต้นเบิร์ชหน่อยสองต้นนะ", true);
                HelperBuddy.LOG.info("[client smoke] AI orders: first order asked the AI {} times", calls[0]);
            });
            if (t == 6) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null) return;
                aiOrdersOn();
                if (calls[0] != 1 || !lastSys[0].contains("Act by calling the tools")) ord[0] = "a typed order was not sent to the AI with its tools (" + calls[0] + " asks)";
                else if (!h.brain().tasks().kind().equals("plant") && Bag.count(h, Items.BIRCH_SAPLING) == 2) ord[0] = "the AI's plant_trees call did not start planting (" + h.brain().tasks().kind() + ")";
                for (int i = 0; i < 2; i++) sp.serverLevel().setBlockAndUpdate(h.blockPosition().offset(3 + i, 0, 2), net.minecraft.world.level.block.Blocks.GLASS.defaultBlockState());
                // a model that can't use tools: asked again the text way
                AiBridge.stub = (sys, msgs) -> {
                    calls[0]++;
                    lastSys[0] = sys;
                    return java.util.concurrent.CompletableFuture.completedFuture(sys.contains("Act by calling the tools") ? "{\"no_tools\":true}" : "{\"commands\":[\"break 1 minecraft:glass\"],\"reply\":\"\"}");
                };
                Talk.handle(sp, h, "พังกระจกให้ทีอันนึง", true);
            });
            if (t == 12) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null || ord[0] != null) return;
                aiOrdersOn();
                if (calls[0] != 3 || !Talk.NO_TOOLS.contains(AiBridge.who())) ord[0] = "a model without tools was not asked again the text way (" + calls[0] + " asks)";
                else if (!h.brain().tasks().kind().equals("breakblocks") && Bag.count(h, Items.GLASS) == 0 && glassLeft(sp, h) == 2) ord[0] = "the AI's text answer did not start breaking blocks (" + h.brain().tasks().kind() + ")";
                else if (com.helperbuddy.talk.AiDesign.ordersLeft(sp.getUUID()) != 1) ord[0] = "AI orders are not counted (" + com.helperbuddy.talk.AiDesign.ordersLeft(sp.getUUID()) + " left of 3)";
                // the AI can't be reached: the built-in brain does it, and the order is not counted
                AiBridge.stub = (sys, msgs) -> {
                    calls[0]++;
                    return java.util.concurrent.CompletableFuture.completedFuture(null);
                };
                Talk.handle(sp, h, "follow me around please", true);
            });
            if (t == 18) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null || ord[0] != null) return;
                aiOrdersOn();
                if (h.mode() != Mode.FOLLOW) ord[0] = "when the AI can't be reached the built-in brain does not take the order (" + h.mode() + ")";
                else if (com.helperbuddy.talk.AiDesign.ordersLeft(sp.getUUID()) != 1) ord[0] = "an AI order that never came back was counted";
                Talk.aiChanged();
                AiBridge.stub = (sys, msgs) -> {
                    calls[0]++;
                    return java.util.concurrent.CompletableFuture.completedFuture("{\"tool_calls\":[{\"name\":\"command\",\"args\":{\"order\":\"stay\"}}]}");
                };
                Talk.handle(sp, h, "อยู่ตรงนั้นแหละไม่ต้องตามแล้ว", true);
            });
            if (t == 24) server(sp -> {
                HelperEntity h = first(sp);
                if (h == null || ord[0] != null) return;
                aiOrdersOn();
                if (h.mode() != Mode.STAY) ord[0] = "the AI's command call did not run (" + h.mode() + ")";
                // the day's orders are used up: the built-in brain answers without asking the AI
                int before = calls[0];
                Talk.handle(sp, h, "follow me around please", true);
                if (calls[0] != before) ord[0] = "the AI was asked after the day's orders were used up";
                else if (h.mode() != Mode.FOLLOW) ord[0] = "after the day's AI orders the built-in brain does not take the order";
            });
            if (t == 28) {
                server(sp -> {
                    AiBridge.stub = null;
                    clearHelpers(sp);
                    HBConfig.afterReload = null;
                    HBConfig.AI_ENABLED.set((Boolean) ordSaved[0]);
                    HBConfig.AI_FOR_COMMANDS.set((Boolean) ordSaved[1]);
                    HBConfig.AI_PROVIDER.set((String) ordSaved[2]);
                    HBConfig.AI_KEY.set((String) ordSaved[3]);
                    HBConfig.AI_URL.set((String) ordSaved[4]);
                    HBConfig.AI_COMMANDS_PER_DAY.set((Integer) ordSaved[5]);
                    HBConfig.AI_MODEL.set((String) ordSaved[6]);
                    Talk.aiChanged();
                });
                HelperBuddy.LOG.info("[client smoke] AI orders: {} ({} asks)", ord[0] == null ? "tool calls run, a model without tools is read as text, the day's number is kept, the built-in brain covers" : ord[0], calls[0]);
                if (ord[0] != null) {
                    fail(ord[0]);
                    return true;
                }
            }
            return t >= 30;
        });
        // its character and moods: a grumpy helper in a foul mood sometimes says no, asking again always works, safety
        // orders are never refused, a gift of its favourite cheers it up, and its pranks (cake, snack, spook) work
        final Vec3 moodSpot = origin.add(-48 * (builds.length + 3), 0, 0);
        final String[] mood = {null};
        final net.minecraft.core.BlockPos[] cake = {null};
        final int[] phase = {0}, phaseAt = {0};
        STEPS.add(t -> {
            if (t == 0) server(sp -> {
                clearHelpers(sp);
                sp.teleportTo(sp.serverLevel(), moodSpot.x, moodSpot.y, moodSpot.z, 0f, 10f);
                HelperEntity h = spawn(sp, moodSpot.add(1.5, 0, -1), 2);
                if (h == null) {
                    mood[0] = "no helper for the mood test";
                    return;
                }
                com.helperbuddy.talk.Persona.R.setSeed(11);
                com.helperbuddy.entity.Feelings f = h.feelings();
                f.trait = com.helperbuddy.talk.MoodCore.Trait.GRUMPY;
                f.sulk = 3;
                f.pranks = true;
                // a refusal, sooner or later
                boolean said = false;
                for (int i = 0; i < 40 && !said; i++) {
                    f.mood = -90;
                    f.refusedAt = -1;
                    f.refusedText = "";
                    f.refusals.clear();
                    said = !h.brain().pranks().order(sp, "chop", "chop some wood", com.helperbuddy.talk.MoodCore.hear("chop some wood"));
                }
                if (!said) mood[0] = "a furious grumpy helper never said no in 40 asks";
                else if (!h.brain().pranks().order(sp, "chop", "chop some wood", com.helperbuddy.talk.MoodCore.hear("chop some wood"))) mood[0] = "asking again did not work";
                for (int i = 0; i < 30 && mood[0] == null; i++) {
                    f.mood = -100;
                    if (!h.brain().pranks().order(sp, "come", "come here", com.helperbuddy.talk.MoodCore.hear("come here"))) mood[0] = "it refused to come";
                }
                // a gift of its favourite
                f.mood = -50;
                net.minecraft.world.item.Item fav = net.minecraft.core.registries.BuiltInRegistries.ITEM.get(HelperBuddy.rl(f.favourite));
                int had = Bag.count(h, fav);
                if (mood[0] == null && !h.brain().pranks().gift(sp, new ItemStack(fav, 3))) mood[0] = "a gift of its favourite was not taken (" + f.favourite + ")";
                else if (mood[0] == null && (f.mood != -10 || Bag.count(h, fav) != had + 1)) mood[0] = "a gift did not cheer it up or did not go in its bag (mood " + f.mood + ")";
                // the player's settings by words
                Talk.handle(sp, h, "personality clingy", true);
                Talk.handle(sp, h, "never sulk", true);
                if (mood[0] == null && (f.trait() != com.helperbuddy.talk.MoodCore.Trait.CLINGY || f.sulk != 0)) mood[0] = "its character or sulking can't be set by words (" + f.trait() + ", " + f.sulk + ")";
                Talk.handle(sp, h, "no pranks", true);
                if (mood[0] == null && f.pranks) mood[0] = "\"no pranks\" did not turn the pranks off";
                f.pranks = true;
                f.mood = 20;
                // a cake lying around
                cake[0] = h.blockPosition().offset(2, 0, 1);
                sp.serverLevel().setBlockAndUpdate(cake[0], net.minecraft.world.level.block.Blocks.CAKE.defaultBlockState());
                com.helperbuddy.brain.Pranks.Prank.last = "";
                if (mood[0] == null && !h.brain().pranks().startPrank(sp, 2)) mood[0] = "it did not find the cake";
            });
            // the cake (it may walk around a little first)
            if (phase[0] == 0 && t > 5 && com.helperbuddy.brain.Pranks.Prank.last.startsWith("cake")) {
                phase[0] = 1;
                server(sp -> {
                    HelperEntity h = first(sp);
                    if (h == null || mood[0] != null) return;
                    net.minecraft.world.level.block.state.BlockState c = sp.serverLevel().getBlockState(cake[0]);
                    if (c.is(net.minecraft.world.level.block.Blocks.CAKE) && c.getValue(net.minecraft.world.level.block.CakeBlock.BITES) == 0) mood[0] = "it said it ate the cake but the cake is whole";
                    // a snack from the player's pocket
                    sp.getInventory().setItem(20, new ItemStack(Items.BREAD, 4));
                    if (mood[0] == null && (!h.brain().pranks().startPrank(sp, 3) || !h.brain().pranks().holdingSnack())) mood[0] = "it did not pinch a snack";
                    h.brain().pranks().giveBackNow();
                    if (mood[0] == null && h.brain().pranks().holdingSnack()) mood[0] = "it kept holding the snack";
                    com.helperbuddy.brain.Pranks.Prank.last = "";
                    if (mood[0] == null) h.brain().pranks().startPrank(sp, 1);
                    phase[0] = 2;
                    phaseAt[0] = t;
                });
            }
            if (phase[0] == 2 && t == phaseAt[0] + 20) shot("mood_spook");
            if (phase[0] == 2 && mood[0] == null && "scare".equals(com.helperbuddy.brain.Pranks.Prank.last)) {
                server(sp -> {
                    HelperEntity h = first(sp);
                    if (h != null) h.feelings().pranks = false;
                    clearHelpers(sp);
                    if (cake[0] != null) sp.serverLevel().removeBlock(cake[0], false);
                });
                HelperBuddy.LOG.info("[client smoke] moods: says no when furious, asking again works, never refuses to come, gifts cheer it up, settings by words, cake, snack and spook pranks work");
                return true;
            }
            if (mood[0] != null || t >= 2000) {
                fail(mood[0] != null ? mood[0] : phase[0] == 0 ? "the cake prank never ate the cake" : "the spook prank never jumped out (" + com.helperbuddy.brain.Pranks.Prank.last + ")");
                return true;
            }
            return false;
        });
    }

    /** Glass blocks still standing where the AI-orders test put two. */
    private static int glassLeft(ServerPlayer sp, HelperEntity h) {
        int n = 0;
        for (net.minecraft.core.BlockPos q : net.minecraft.core.BlockPos.betweenClosed(h.blockPosition().offset(-12, -3, -12), h.blockPosition().offset(12, 3, 12)))
            if (sp.serverLevel().getBlockState(q).is(net.minecraft.world.level.block.Blocks.GLASS)) n++;
        return n;
    }

    /** The AI settings of the "build anything" step (a stand-in key; nothing leaves the game). */
    private static void aiDesignOn() {
        HelperBuddy.LOG.info("[client smoke] AI design settings put (again)");
        HBConfig.AI_ENABLED.set(true);
        HBConfig.AI_FOR_BUILDING.set(true);
        HBConfig.AI_PROVIDER.set("anthropic");
        HBConfig.AI_KEY.set("test-key");
        HBConfig.AI_URL.set("");
        HBConfig.AI_BUILDS_PER_DAY.set(2);
    }

    /** The AI settings of the typed orders step (a stand-in key; nothing leaves the game). */
    private static void aiOrdersOn() {
        HBConfig.AI_ENABLED.set(true);
        HBConfig.AI_FOR_COMMANDS.set(true);
        HBConfig.AI_PROVIDER.set("anthropic");
        HBConfig.AI_KEY.set("test-key");
        HBConfig.AI_URL.set("");
        HBConfig.AI_MODEL.set("");
        HBConfig.AI_COMMANDS_PER_DAY.set(3);
    }

    private static HelperEntity first(ServerPlayer sp) {
        for (Entity en : sp.serverLevel().getAllEntities()) if (en instanceof HelperEntity h && h.isAlive()) return h;
        return null;
    }
}
