package com.helperbuddy;

import com.helperbuddy.brain.Bag;
import com.helperbuddy.brain.BuildJob;
import com.helperbuddy.brain.Crafter;
import com.helperbuddy.brain.Tasks;
import com.helperbuddy.blocks.BlockMap;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.entity.Mode;
import com.helperbuddy.gen.ExtraGen;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.gen.HouseGen;
import com.helperbuddy.registry.HBRegistry;
import com.helperbuddy.talk.ItemWords;
import com.helperbuddy.talk.Nlu;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

import java.util.HashSet;
import java.util.Set;
import java.util.TreeSet;

/**
 * CI server smoke test (-Dhelperbuddy.smoketest=true): checks every generator block maps to a Java block, the
 * built-in brain understands sample sentences, then spawns a helper and lets it build, mine, chop, farm, collect, dig
 * a mine and craft for a while. Any exception or failed check fails the build. Prints "SMOKE TEST OK" and stops.
 */
public final class SmokeTest {
    private SmokeTest() {}

    static MinecraftServer server;
    static HelperEntity h;
    /** the skills: fishing, trading, enchanting, brewing, a machine, end crystals */
    static HelperEntity hf, ht, he, hb, hm, hc;
    /** planting trees, tearing down a hut, breaking glass by kind, clearing a box */
    static HelperEntity hpl, hwr, hbr, har;
    static BlockPos hut, glassAt, boxAt;
    static net.minecraft.world.entity.Entity crystal;
    static final boolean[] skillsOk = new boolean[4];

    static String bagText(HelperEntity x) {
        StringBuilder b = new StringBuilder();
        if (!x.tool().isEmpty()) b.append("hand ").append(x.tool().getItem()).append("; ");
        for (int i = 0; i < x.bag.getContainerSize(); i++)
            if (!x.bag.getItem(i).isEmpty()) b.append(x.bag.getItem(i).getCount()).append(' ').append(x.bag.getItem(i).getItem()).append(", ");
        return b.toString();
    }
    static int t;
    static BlockPos base;

    public static void start(MinecraftServer s) {
        server = s;
        try {
            staticChecks();
            smartChecks();
            ServerLevel level = s.overworld();
            // no monsters to keep the helper busy fighting (the checks are about its work); the end crystal and bosses are tested on their own
            s.setDifficulty(net.minecraft.world.Difficulty.PEACEFUL, true);
            level.setDayTime(1000);
            BlockPos sp = level.getSharedSpawnPos();
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, sp.getX(), sp.getZ());
            base = new BlockPos(sp.getX(), y, sp.getZ());
            // a server without players stops ticking entities after 15 seconds unless chunks are force-loaded
            for (int dx = -4; dx <= 4; dx++)
                for (int dz = -4; dz <= 4; dz++) level.setChunkForced((base.getX() >> 4) + dx, (base.getZ() >> 4) + dz, true);
            h = HBRegistry.HELPER.get().create(level);
            check(h != null, "create helper");
            h.moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5, 0, 0);
            HelperEntity.initNew(h, null);
            level.addFreshEntity(h);
            animChecks(h);
            h.setTool(new ItemStack(Items.IRON_PICKAXE));
            for (ItemStack st : new ItemStack[] {new ItemStack(Items.IRON_AXE), new ItemStack(Items.IRON_SHOVEL), new ItemStack(Items.IRON_HOE), new ItemStack(Items.TORCH, 64),
                    new ItemStack(Items.BREAD, 16), new ItemStack(Items.COAL, 16), new ItemStack(Items.WHEAT_SEEDS, 16), new ItemStack(Items.OAK_LOG, 16), new ItemStack(Items.RAW_IRON, 4)})
                Bag.add(h, st);
            Gen.Opts o = new Gen.Opts();
            o.type = "standard";
            o.size = 0;
            o.floors = 1;
            o.speed = 3;
            BuildJob.randomize(o, h.getRandom());
            BuildJob.Site site = h.brain().build().prepareAt(level, base.offset(0, 0, 3), Direction.NORTH, o, null, "test");
            HelperBuddy.LOG.info("[smoke] build site: ok={} {}", site.ok(), site.en());
            if (site.ok()) h.brain().build().start(site.job());
            // a 60 floor house for 10 people: planned, cut to fit under the top of the world when it must
            Gen.Opts tall = new Gen.Opts();
            tall.type = "standard";
            tall.style = 4;
            tall.variant = 16 + 21 * 5;
            tall.floors = 60;
            tall.floorsExact = true;
            tall.people = 10;
            tall.furniture = true;
            BuildJob.Site ts = h.brain().build().prepareAt(level, base.offset(60, 0, -60), Direction.NORTH, tall, null, "tall");
            HelperBuddy.LOG.info("[smoke] tall house: ok={} floors={} at y={} top of world {} ({})", ts.ok(), ts.ok() ? ts.job().opts().floors : -1,
                    ts.ok() ? ts.job().origin().getY() : -1, level.getMaxBuildHeight(), ts.en());
            if (ts.ok()) check(ts.job().origin().getY() + 4 * ts.job().opts().floors < level.getMaxBuildHeight() && ts.job().opts().floors >= 10, "tall house fits the world");
            MinecraftForge.EVENT_BUS.addListener(SmokeTest::tick);
        } catch (Throwable e) {
            HelperBuddy.LOG.error("SMOKE TEST FAILED", e);
            s.halt(false);
        }
    }

    /** Every tool the AI can call becomes an order the body understands. */
    static void aiToolChecks() {
        String[][] cases = {
                {"get_item", "{\"item_id\":\"oak_log\",\"count\":5}", "get 5 minecraft:oak_log"},
                {"get_item", "{\"item_id\":\"minecraft:diamond\",\"until_full\":true}", "get full minecraft:diamond"},
                {"plant_trees", "{\"kind\":\"dark oak\",\"count\":3,\"grow\":true}", "plant 3 dark oak trees grow them"},
                {"plant_trees", "{}", "plant trees"},
                {"build", "{\"what\":\"a modern house with 3 floors\"}", "build a modern house with 3 floors"},
                {"build", "{\"what\":\"an iron farm\"}", "build an iron farm"},
                {"tear_down", "{\"which\":\"looked_at\"}", "tear down this building"},
                {"tear_down", "{\"which\":\"your_last_build\"}", "tear down the house you built"},
                {"break_blocks", "{\"block_id\":\"glass\",\"count\":4}", "break 4 minecraft:glass"},
                {"break_blocks", "{\"looked_at\":true}", "break this block"},
                {"break_blocks", "{\"from\":[1,2,3],\"to\":[4,5,6]}", "break from 1 2 3 to 4 5 6"},
                {"kill", "{\"mob_id\":\"zombie\",\"count\":5}", "kill 5 minecraft:zombie"},
                {"craft", "{\"item\":\"crafting table\"}", "craft crafting table"},
                {"find_place", "{\"what\":\"village\"}", "where is the village"},
                {"find_place", "{\"what\":\"stronghold\",\"lead\":true}", "take me to the stronghold"},
                {"find_place", "{\"what\":\"my home\"}", "where is my home"},
                {"go_to", "{\"x\":10,\"y\":70,\"z\":-20}", "go to 10 70 -20"},
                {"command", "{\"order\":\"follow me\"}", "follow me"},
                {"command", "{\"order\":\"chop wood\"}", "chop wood"},
                {"build", "{\"design\":\"ironfarm\"}", "build design ironfarm"},
                {"build", "{\"design\":\"tradinghall\",\"count\":6}", "build design tradinghall 6 cells"},
                {"build", "{\"design\":\"standard\",\"floors\":3,\"details\":\"with a pool\"}", "build design standard 3 floors with a pool"},
                {"build", "{\"design\":\"ironfarm\",\"count\":3}", "build design ironfarm"},
                {"build", "{\"design\":\"spaceship\",\"what\":\"a rocket\"}", "build a rocket"}};
        for (String[] c : cases) {
            String got = com.helperbuddy.talk.AiTools.order(new com.helperbuddy.talk.AiTools.Call(c[0], com.google.gson.JsonParser.parseString(c[1]).getAsJsonObject()));
            check(c[2].equals(got), "AI tool " + c[0] + " " + c[1] + " gives \"" + got + "\", not \"" + c[2] + "\"");
            check(!Nlu.parse(got).k.equals("unknown"), "the body understands the AI tool order \"" + got + "\"");
        }
        check(com.helperbuddy.talk.AiTools.defs().size() == 10, "10 AI tools");
        // every ready-made design comes back as itself, whatever its name, so the AI only has to pick it
        for (String[] t : com.helperbuddy.gen.ExtraGen.TYPES) {
            var it = Nlu.parse("build design " + t[0]);
            String got = it.house == null ? null : it.house.o.type == null ? "standard" : it.house.o.type;
            check(t[0].equals(got), "the design order for " + t[0] + " builds " + got);
        }
        var th = Nlu.parse("build design tradinghall 6 cells");
        check(th.house != null && Integer.valueOf(6).equals(th.house.o.w), "a design order keeps its count");
        var sh = Nlu.parse("build design standard 3 floors with a pool");
        check(sh.house != null && sh.house.o.type == null && Integer.valueOf(3).equals(sh.house.o.floors) && Boolean.TRUE.equals(sh.house.o.pool), "a design order keeps floors and a pool");
        check(Nlu.parse("build design spaceship").k.equals("aibuild"), "an unknown design is designed from scratch");
        check(com.helperbuddy.talk.Talk.aiCommandsPromptForTest().contains("build design <id>"), "the AI is told about ready-made designs");
        // an OpenAI-style answer with two calls (arguments as a JSON string), and an Anthropic one
        var r = com.helperbuddy.talk.AiTools.readOpenAiForTest("{\"choices\":[{\"message\":{\"content\":null,\"tool_calls\":[{\"type\":\"function\",\"function\":{\"name\":\"get_item\",\"arguments\":\"{\\\"item_id\\\":\\\"minecraft:oak_sapling\\\",\\\"count\\\":4}\"}},"
                + "{\"type\":\"function\",\"function\":{\"name\":\"plant_trees\",\"arguments\":\"{\\\"count\\\":4}\"}}]}}]}");
        check(com.helperbuddy.talk.AiTools.asCommands(r).toString().equals("{\"commands\":[\"get 4 minecraft:oak_sapling\",\"plant 4 trees\"],\"reply\":\"\"}"), "reading an OpenAI tool answer: " + com.helperbuddy.talk.AiTools.asCommands(r));
        var a = com.helperbuddy.talk.AiTools.readAnthropicForTest("{\"content\":[{\"type\":\"text\",\"text\":\"On it\"},{\"type\":\"tool_use\",\"id\":\"x\",\"name\":\"tear_down\",\"input\":{\"which\":\"looked_at\"}}]}");
        check(com.helperbuddy.talk.AiTools.asCommands(a).toString().equals("{\"commands\":[\"tear down this building\"],\"reply\":\"On it\"}"), "reading a Claude tool answer: " + com.helperbuddy.talk.AiTools.asCommands(a));
        var g = com.helperbuddy.talk.AiTools.readGeminiForTest("{\"candidates\":[{\"content\":{\"parts\":[{\"functionCall\":{\"name\":\"break_blocks\",\"args\":{\"block_id\":\"minecraft:glass\",\"count\":2}}}]}}]}");
        check(com.helperbuddy.talk.AiTools.asCommands(g).toString().equals("{\"commands\":[\"break 2 minecraft:glass\"],\"reply\":\"\"}"), "reading a Gemini tool answer: " + com.helperbuddy.talk.AiTools.asCommands(g));
        HelperBuddy.LOG.info("[smoke] AI tools: {} tools, every call becomes an order the body understands", com.helperbuddy.talk.AiTools.defs().size());
    }

    /**
     * Ollama needs no key: a fake Ollama on this machine answers like the real one (a model without a thinking switch,
     * a model that is not downloaded, an empty answer, nothing running), and each failure is told as what it is.
     */
    static void ollamaChecks() {
        String prov = HBConfig.AI_PROVIDER.get(), key = HBConfig.AI_KEY.get(), model = HBConfig.AI_MODEL.get(), url = HBConfig.AI_URL.get();
        boolean on = HBConfig.AI_ENABLED.get();
        com.sun.net.httpserver.HttpServer fake = null;
        try {
            String[] lastBody = {""}, lastAuth = {""};
            fake = com.sun.net.httpserver.HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            fake.createContext("/", ex -> {
                String body = new String(ex.getRequestBody().readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
                lastBody[0] = body;
                String auth = ex.getRequestHeaders().getFirst("authorization");
                lastAuth[0] = auth == null ? "" : auth;
                com.google.gson.JsonObject o = com.google.gson.JsonParser.parseString(body).getAsJsonObject();
                String m = o.get("model").getAsString();
                int code = 200;
                String out;
                if (!ex.getRequestURI().getPath().equals("/v1/chat/completions")) {
                    code = 404;
                    out = "404 page not found";
                } else if (m.equals("missing")) {
                    code = 404;
                    out = "{\"error\":{\"message\":\"model \\\"missing\\\" not found, try pulling it first\",\"type\":\"api_error\"}}";
                } else if (m.equals("noswitch") && o.has("reasoning_effort")) {
                    code = 400;
                    out = "{\"error\":{\"message\":\"\\\"noswitch\\\" does not support thinking\",\"type\":\"invalid_request_error\"}}";
                } else if (m.equals("thinker")) {
                    out = "{\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"\",\"reasoning\":\"hmm...\"},\"finish_reason\":\"length\"}]}";
                } else if (o.has("tools")) {
                    out = "{\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"\",\"tool_calls\":[{\"type\":\"function\",\"function\":{\"name\":\"command\",\"arguments\":\"{\\\"order\\\":\\\"follow me\\\"}\"}}]}}]}";
                } else {
                    out = "{\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"OK\"}}]}";
                }
                byte[] b = out.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                ex.getResponseHeaders().add("content-type", "application/json");
                ex.sendResponseHeaders(code, b.length);
                ex.getResponseBody().write(b);
                ex.close();
            });
            fake.start();
            // the config file is written (and saved, so the file watcher's reload keeps these values) until they hold
            String fakeUrl = "http://127.0.0.1:" + fake.getAddress().getPort();
            for (int i = 0; i < 20; i++) {
                HBConfig.AI_ENABLED.set(true);
                HBConfig.AI_PROVIDER.set("ollama");
                HBConfig.AI_KEY.set("");
                HBConfig.AI_URL.set(fakeUrl);
                HBConfig.SPEC.save();
                Thread.sleep(250);
                if (HBConfig.AI_ENABLED.get() && "ollama".equals(HBConfig.AI_PROVIDER.get()) && fakeUrl.equals(HBConfig.AI_URL.get())) break;
            }
            com.helperbuddy.talk.AiBridge.reset();
            check(com.helperbuddy.talk.AiBridge.enabled(), "Ollama works without a key");
            check(com.helperbuddy.talk.AiDesign.ready() == null || !HBConfig.AI_FOR_BUILDING.get(), "AI designs with Ollama need no key");
            check(com.helperbuddy.talk.AiBridge.waitSeconds() >= 90, "a local model gets time to load");
            var msgs = java.util.List.of(new com.helperbuddy.talk.AiBridge.Msg("user", "ping"));
            // a thinking model is asked to answer at once
            ollamaModel("qwen3.5:4b");
            String r = com.helperbuddy.talk.AiBridge.send("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            check("OK".equals(r), "Ollama answers: " + r + " " + com.helperbuddy.talk.AiBridge.lastError);
            check(lastBody[0].contains("\"reasoning_effort\":\"none\""), "Ollama is asked not to think first: " + lastBody[0]);
            check(lastAuth[0].isEmpty(), "no key is sent to Ollama");
            var tr = com.helperbuddy.talk.AiBridge.sendTools("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            check(tr != null && com.helperbuddy.talk.AiTools.asCommands(tr).toString().contains("follow me"), "Ollama orders with tools: " + tr);
            // a model without a thinking switch: asked again without it
            ollamaModel("noswitch");
            r = com.helperbuddy.talk.AiBridge.send("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            check("OK".equals(r) && com.helperbuddy.talk.AiBridge.thinkingSwitchRefused(), "a model without a thinking switch is asked again without it: " + r);
            tr = com.helperbuddy.talk.AiBridge.sendTools("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            check(tr != null && !tr.noTools() && !tr.calls().isEmpty(), "a model without a thinking switch still uses tools: " + tr);
            // a model that is not downloaded
            ollamaModel("missing");
            r = com.helperbuddy.talk.AiBridge.send("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            String[] why = com.helperbuddy.talk.AiBridge.failText();
            check(r == null && "nomodel".equals(com.helperbuddy.talk.AiBridge.lastKind) && why[1].contains("ollama pull missing"), "a missing Ollama model is told as one: " + com.helperbuddy.talk.AiBridge.lastKind + " / " + why[1]);
            check(!why[0].toLowerCase().contains("key") && !why[1].toLowerCase().contains("key"), "no word of a key for Ollama: " + why[1]);
            check(com.helperbuddy.talk.AiDesign.message(com.helperbuddy.talk.AiDesign.Fail.NETWORK, "x")[1].contains("ollama pull missing"), "an AI design tells the missing model too");
            // an empty answer (all thinking, no words)
            ollamaModel("thinker");
            r = com.helperbuddy.talk.AiBridge.send("test", msgs, 50, 0).get(20, java.util.concurrent.TimeUnit.SECONDS);
            check(r == null && "empty".equals(com.helperbuddy.talk.AiBridge.lastKind), "an empty Ollama answer is told as one: " + com.helperbuddy.talk.AiBridge.lastKind);
            // nothing running there
            fake.stop(0);
            fake = null;
            ollamaModel("");
            r = com.helperbuddy.talk.AiBridge.send("test", msgs, 50, 0).get(30, java.util.concurrent.TimeUnit.SECONDS);
            why = com.helperbuddy.talk.AiBridge.failText();
            check(r == null && "offline".equals(com.helperbuddy.talk.AiBridge.lastKind) && why[1].contains("not running"), "Ollama not running is told as such: " + com.helperbuddy.talk.AiBridge.lastKind + " / " + why[1]
                    + " / " + com.helperbuddy.talk.AiBridge.lastError);
            check(!why[1].toLowerCase().contains("key"), "no word of a key when Ollama is not running: " + why[1]);
            HelperBuddy.LOG.info("[smoke] Ollama: works without a key, thinking off, missing model / empty answer / not running are told as such");
        } catch (Exception e) {
            check(false, "Ollama checks: " + e);
        } finally {
            if (fake != null) fake.stop(0);
            HBConfig.AI_PROVIDER.set(prov);
            HBConfig.AI_KEY.set(key);
            HBConfig.AI_MODEL.set(model);
            HBConfig.AI_URL.set(url);
            HBConfig.AI_ENABLED.set(on);
            HBConfig.SPEC.save();
            com.helperbuddy.talk.AiBridge.reset();
        }
    }

    /** Sets the model and saves it, so a reload of the config file by its watcher keeps it. */
    static void ollamaModel(String m) throws InterruptedException {
        for (int i = 0; i < 20; i++) {
            HBConfig.AI_MODEL.set(m);
            HBConfig.SPEC.save();
            Thread.sleep(150);
            if (m.equals(HBConfig.AI_MODEL.get())) return;
        }
    }

    static void staticChecks() {
        aiToolChecks();
        moodChecks();
        // every block of every building exists in Java
        Set<String> missing = new TreeSet<>();
        int plans = 0, blocks = 0;
        for (String[] type : ExtraGen.TYPES) {
            int variants = Math.max(1, ExtraGen.variantCount(type[0]));
            for (int v = 0; v < variants; v++)
                for (int wood = 0; wood < 9; wood += 4)
                    for (int mat = 0; mat < 10; mat += 3) {
                        Gen.Opts o = new Gen.Opts();
                        o.type = type[0];
                        o.variant = v;
                        o.model = v;
                        o.wood = wood;
                        o.mat = mat;
                        o.pool = true;
                        o.porch = true;
                        o.chimney = true;
                        o.light = true;
                        o.furniture = true;
                        for (int style = 0; style < (type[0].equals("standard") ? 4 : 1); style++) { // the designer (style 4) has its own loop below
                            o.style = style;
                            Gen.Plan p = HouseGen.generate(o);
                            plans++;
                            for (Gen.Blk b : p.blocks) {
                                blocks++;
                                if (BlockMap.state(b, Direction.NORTH) == null) missing.add(b.id);
                                String it = b.placeItem();
                                if (it != null && BlockMap.item(it) == null) missing.add("item " + it);
                            }
                            if (p.fillBlock != null && BlockMap.state(p.fillBlock, null, Direction.NORTH) == null) missing.add("fill " + p.fillBlock);
                        }
                    }
        }
        // designer houses: every theme, several layouts, every size and floor count
        int n = com.helperbuddy.gen.DesignGen.THEMES.length;
        for (int v = 0; v < n * 8; v++)
            for (int size = 0; size <= 2; size++)
                for (int fl = 1; fl <= 3; fl++) {
                    Gen.Opts o = new Gen.Opts();
                    o.type = "standard";
                    o.style = 4;
                    o.variant = v + n * v * 7;
                    o.size = size;
                    o.floors = fl;
                    o.light = true;
                    o.furniture = true;
                    o.pool = v % 2 == 0;
                    o.chimney = v % 3 == 0;
                    Gen.Plan p = HouseGen.generate(o);
                    plans++;
                    for (Gen.Blk b : p.blocks) {
                        blocks++;
                        if (BlockMap.state(b, Direction.NORTH) == null) missing.add(b.id);
                        String it = b.placeItem();
                        if (it != null && BlockMap.item(it) == null) missing.add("item " + it);
                    }
                    if (BlockMap.state(p.fillBlock, null, Direction.NORTH) == null) missing.add("fill " + p.fillBlock);
                }
        HelperBuddy.LOG.info("[smoke] {} plans, {} blocks checked", plans, blocks);
        check(missing.isEmpty(), "unknown blocks: " + missing);
        // the built-in brain
        check(Nlu.parse("ไปตัดไม้").k.equals("chop"), "nlu chop th");
        check(Nlu.parse("chop wood").k.equals("chop"), "nlu chop en");
        check(Nlu.parse("ขุดเพชร").k.equals("mine"), "nlu mine th");
        check(Nlu.parse("build a hotel").k.equals("house") && "hotel".equals(Nlu.parse("build a hotel").house.o.type), "nlu hotel");
        check(Nlu.parse("สร้างคุก").k.equals("house"), "nlu prison th");
        check(Nlu.parse("เก็บไม้ไผ่ 64").k.equals("gather"), "nlu bamboo");
        check(Nlu.splitChain("ตัดไม้ 20 ท่อน แล้วขุดหิน 64 ก้อน แล้วเอามาให้").size() == 3, "nlu chain");
        check("minecraft:diamond_sword".equals(ItemWords.resolve("diamond sword")), "item words en");
        check("minecraft:diamond_sword".equals(ItemWords.resolve("ดาบเพชร")), "item words th");
        check(Crafter.craftable(server.overworld(), Items.CRAFTING_TABLE), "crafting recipes");
        // understanding amounts, places, memory and personality
        Nlu.Intent meat = Nlu.parse("หาเนื้อมา 64 อัน");
        check(meat.k.equals("findFood") && meat.meat && Integer.valueOf(64).equals(Nlu.extractQty(Nlu.norm("หาเนื้อมา 64 อัน")).n()), "nlu 64 meat");
        check(Nlu.parse("get 20 beef").meat && !Nlu.parse("hunt 3 cows").meat, "nlu beef vs cows");
        check(Nlu.parse("get me 64 meat").k.equals("findFood") && Nlu.parse("get me 64 meat").meat && Nlu.parse("เอาหมูมา 20 ชิ้น").meat
                && !Nlu.parse("ฆ่าวัว 3 ตัว").meat, "nlu meat pieces");
        check(Nlu.parse("ไปหมู่บ้านกัน").lead && Nlu.parse("มีหมู่บ้านแถวนี้ไหม").k.equals("locate") && Nlu.parse("ไปสร้างบ้านในป่า").k.equals("house")
                && Nlu.parse("go to the nearest village").lead && !Nlu.parse("หมู่บ้านไปทางไหน").lead, "nlu go to a place");
        check(Nlu.parse("หมู่บ้านอยู่ไหน").k.equals("locate") && Nlu.parse("หมู่บ้านอยู่ไหน").place.kind().equals("structure"), "nlu where is the village");
        check(Nlu.parse("take me to a desert").lead && Nlu.parse("take me to a desert").place.kind().equals("biome"), "nlu take me to");
        check(Nlu.parse("สร้างบ้าน").k.equals("house") && Nlu.parse("จำไว้ว่าฉันชอบแมว").k.equals("remember") && Nlu.parse("พูดหยาบได้").k.equals("persona"), "nlu new intents");
        check(com.helperbuddy.talk.Persona.th(com.helperbuddy.talk.Persona.Style.SASSY, "ผมไปแล้วนะครับ", new java.util.Random(1)).contains("ข้า"), "persona sassy");
        check(com.helperbuddy.talk.Persona.th(com.helperbuddy.talk.Persona.Style.RUDE, "คุณต้องการอะไรครับ", new java.util.Random(1)).contains("มึง"), "persona rude");
        check(com.helperbuddy.talk.Memory.selfTest(), "memory file");
        check(Nlu.parse("ตกปลา 10 ตัว").k.equals("fish") && Nlu.parse("go fishing").k.equals("fish"), "nlu fishing");
        check(Nlu.parse("แลกมรกตกับชาวบ้าน").k.equals("trade") && Nlu.parse("buy bread from villagers").k.equals("trade"), "nlu trading");
        check(Nlu.parse("ร่ายมนตร์ดาบ").k.equals("enchant") && "sword".equals(Nlu.parse("enchant my sword").text) && !Nlu.parse("คราฟโต๊ะร่ายมนตร์").k.equals("enchant"), "nlu enchanting");
        check(Nlu.parse("ต้มยาวิ่งเร็ว").k.equals("brew") && "swiftness".equals(Nlu.parse("ต้มยาวิ่งเร็ว").text) && "long_".equals(Nlu.parse("brew a long potion of swiftness").name), "nlu brewing");
        check(Nlu.parse("put raw iron in the furnace").k.equals("machine") && Nlu.parse("ใส่เหล็กดิบในเตาเผา").k.equals("machine"), "nlu machines");
        // houses for a number of people, any number of floors, every style word a family of looks
        check(Integer.valueOf(4).equals(Nlu.parse("สร้างบ้านสำหรับ 4 คน").house.o.people) && Integer.valueOf(6).equals(Nlu.parse("build a house for 6 players").house.o.people)
                && Integer.valueOf(-1).equals(Nlu.parse("สร้างบ้านตามจำนวนผู้เล่น").house.o.people) && Integer.valueOf(-1).equals(Nlu.parse("build a house for everyone").house.o.people),
                "nlu house for people");
        check(Integer.valueOf(20).equals(Nlu.parse("สร้างบ้าน 20 ชั้น").house.o.floors) && Integer.valueOf(50).equals(Nlu.parse("build a house with 50 floors").house.o.floors),
                "nlu many floors");
        check(Integer.valueOf(16).equals(Nlu.parse("สร้างบ้านโมเดิร์นกระจก").house.o.variant) && Nlu.parse("build a farmhouse").k.equals("house"), "nlu new looks");
        {
            Set<String> looks = new HashSet<>();
            net.minecraft.util.RandomSource rr = net.minecraft.util.RandomSource.create(7);
            for (int i = 0; i < 12; i++) {
                Gen.Opts m = new Gen.Opts();
                m.type = "standard";
                m.style = 2;
                BuildJob.randomize(m, rr);
                looks.add(m.style == 4 ? "t" + Math.floorMod(m.variant, com.helperbuddy.gen.DesignGen.THEMES.length) : "classic");
            }
            HelperBuddy.LOG.info("[smoke] modern looks in 12 orders: {}", looks);
            check(looks.size() >= 4, "modern picks several looks: " + looks);
            Set<Integer> ships = new HashSet<>();
            for (int i = 0; i < 2; i++) {
                Gen.Opts m = new Gen.Opts();
                m.type = "ship";
                BuildJob.randomize(m, rr);
                ships.add(Math.floorMod(m.variant, 2));
            }
            check(ships.size() == 2, "two ship orders in a row look different");
        }
        check(Nlu.parse("ไปเนเธอร์").k.equals("locate") && Nlu.parse("ไปเนเธอร์").place.kind().equals("portal") && Nlu.parse("take me to the end").lead, "nlu nether / end");
        // voice orders: the recording as a WAV file, the request to the AI, what it heard
        byte[] wav = com.helperbuddy.talk.VoiceIn.wav(new byte[] {(byte) 0xFF, (byte) 0x80, 0x00, 0x7F}, 16000);
        check(wav.length == 44 + 8 && new String(wav, 0, 4).equals("RIFF") && new String(wav, 8, 4).equals("WAVE"), "voice wav");
        check(com.helperbuddy.talk.AiBridge.heardRequest(wav).toString().contains("\"mime_type\":\"audio/wav\""), "voice request");
        check(com.helperbuddy.talk.AiBridge.heardText("{\"candidates\":[{\"content\":{\"parts\":[{\"text\":\"\\\"ตกปลา  3 ตัว\\\"\\n\"}]}}]}").equals("ตกปลา 3 ตัว"),
                "voice heard text");
        check(com.helperbuddy.talk.AiBridge.heardText("{\"candidates\":[]}").isEmpty(), "voice heard nothing");
        check("th".equals(Nlu.parse("พูดภาษาไทยหน่อย").text) && Nlu.parse("speak english").k.equals("lang") && "en".equals(Nlu.parse("speak english").text), "nlu language");
        check("Japanese".equals(Nlu.parse("พูดภาษาญี่ปุ่นนะ").text) && "Spanish".equals(Nlu.parse("talk in spanish").text) && !Nlu.parse("ใช้ลาวาเผา").k.equals("lang"), "nlu any language");
        check(!com.helperbuddy.talk.Say.thai(null), "english by default");
        check(Nlu.parse("ฆ่ามังกร").k.equals("boss") && Nlu.parse("kill the dragon").k.equals("boss"), "nlu boss");
        check(Nlu.parse("ปลูกต้นไม้ 10 ต้น").k.equals("planttree") && Nlu.parse("plant 5 birch trees").item.equals("minecraft:birch_sapling") && Nlu.parse("ปลูกข้าวสาลี").k.equals("farm"), "nlu planting trees");
        check(Nlu.parse("รื้อบ้านที่เพิ่งสร้าง").home && Nlu.parse("tear down this building").k.equals("wreck"), "nlu tearing down");
        check(Nlu.parse("ทุบกระจก 4 ก้อน").k.equals("breakblocks") && Nlu.parse("break this block").k.equals("breakblocks") && Nlu.parse("break from 1 2 3 to 4 5 6").pos != null
                && Nlu.parse("ทำลายคริสตัล").k.equals("boss") && Nlu.parse("ฆ่าซอมบี้ 5 ตัว").k.equals("slay"), "nlu breaking blocks");
        check("smelter".equals(Nlu.parse("build an auto smelter").house.o.type) && "autodoor".equals(Nlu.parse("สร้างประตูอัตโนมัติ").house.o.type), "nlu redstone builds");
        check("canefarm".equals(Nlu.parse("สร้างฟาร์มอ้อย").house.o.type) && "canefarm".equals(Nlu.parse("build a sugar cane farm").house.o.type), "nlu sugar cane farm");
        Nlu.Intent ss = Nlu.parse("สร้างซูเปอร์สเมลเตอร์ 8 เตา");
        check("supersmelter".equals(ss.house.o.type) && Integer.valueOf(8).equals(ss.house.o.w) && "supersmelter".equals(Nlu.parse("build a super smelter").house.o.type), "nlu super smelter");
        Nlu.Intent ff = Nlu.parse("สร้างฟาร์มแตงโม");
        check("fruitfarm".equals(ff.house.o.type) && Integer.valueOf(1).equals(ff.house.o.variant) && Integer.valueOf(0).equals(Nlu.parse("build a pumpkin farm").house.o.variant), "nlu pumpkin/melon farm");
        Nlu.Intent jp = Nlu.parse("สร้างบ้านญี่ปุ่น 2 ชั้น"), bw = Nlu.parse("สร้างบ้านโมเดิร์นขาวดำ"), cool = Nlu.parse("สร้างบ้านเฟี้ยวๆ");
        check(jp.k.equals("house") && Integer.valueOf(4).equals(jp.house.o.style) && Integer.valueOf(1).equals(jp.house.o.variant), "nlu japanese house");
        check(Integer.valueOf(4).equals(bw.house.o.style) && Integer.valueOf(5).equals(bw.house.o.variant), "nlu black and white house");
        check(cool.k.equals("house") && Integer.valueOf(4).equals(cool.house.o.style) && cool.house.o.variant == null, "nlu cool house");
        check(Integer.valueOf(4).equals(Nlu.parse("build a cool house").house.o.style) && Integer.valueOf(1).equals(Nlu.parse("build a japanese house").house.o.variant), "nlu designer en");
        // ten orders in a row: no look twice within eight orders
        java.util.List<Integer> looks = new java.util.ArrayList<>();
        net.minecraft.util.RandomSource rs = net.minecraft.util.RandomSource.create(7);
        for (int i = 0; i < 10; i++) {
            Gen.Opts o = new Gen.Opts();
            o.type = "standard";
            o.style = 4;
            BuildJob.randomize(o, rs);
            looks.add(com.helperbuddy.gen.DesignGen.themeOf(o));
        }
        for (int i = 0; i < looks.size(); i++)
            for (int j = Math.max(0, i - 7); j < i; j++) check(!looks.get(i).equals(looks.get(j)), "designer looks repeat: " + looks);
        HelperBuddy.LOG.info("[smoke] designer looks in a row: {}", looks);
        for (String[] t : new String[][] {{"สร้างบ้านลับ", "secrethouse"}, {"build a secret house", "secrethouse"}, {"ทำห้องลับให้หน่อย", "secrethouse"},
                {"สร้างธนาคาร", "bank"}, {"build a bank", "bank"}, {"สร้างบ้านมีเบสเมนต์", "basement"}, {"build a house with a basement", "basement"},
                {"สร้างห้องเก็บของ", "storage"}, {"build a storage room", "storage"}, {"สร้างตึกระฟ้า", "skyscraper"}, {"build a skyscraper", "skyscraper"},
                {"สร้างลิฟต์น้ำ", "elevator"}, {"build a water elevator", "elevator"}, {"สร้างกังหันลม", "windmill"}, {"build a windmill", "windmill"},
                {"สร้างเรือโจรสลัด", "ship"}, {"build a pirate ship", "ship"}, {"สร้างเรือ", "ship"}}) {
            Nlu.Intent i = Nlu.parse(t[0]);
            check(i.k.equals("house") && i.house != null && t[1].equals(i.house.o.type), "nlu " + t[0] + " -> " + t[1] + " (got " + i.k + " " + (i.house == null ? "-" : i.house.o.type) + ")");
        }
        check(!Nlu.parse("เอาของไปเก็บเข้าหีบ").k.equals("house"), "nlu putting things away is not a build");
        check("cobblegen".equals(Nlu.parse("สร้างเครื่องปั๊มหิน").house.o.type) && "cobblegen".equals(Nlu.parse("build a cobblestone generator").house.o.type), "nlu cobblestone generator");
        Nlu.Intent mu = Nlu.parse("สร้างเครื่องเล่นเพลง จิงเกิ้ลเบล");
        check("music".equals(mu.house.o.type) && Integer.valueOf(2).equals(mu.house.o.variant) && "music".equals(Nlu.parse("build a note block song player").house.o.type), "nlu song player");
        byte[] pcm = new byte[] {0, 0, (byte) 0xE8, 0x03, 0x18, (byte) 0xFC, (byte) 0xFF, 0x7F};
        byte[] u = com.helperbuddy.talk.VoiceTts.toUlaw(pcm);
        check(u.length == 4 && Math.abs(com.helperbuddy.talk.VoiceTts.fromUlaw(u[1]) - 1000) < 40 && Math.abs(com.helperbuddy.talk.VoiceTts.fromUlaw(u[2]) + 1000) < 40, "mu-law");
    }

    /** 2.17: orders about any thing, speed, outfits, talking less; the planner that works out how to get something. */
    static void smartChecks() {
        Nlu.Intent g = Nlu.parse("get 3 minecraft:soul_sand");
        check(g.k.equals("get") && "minecraft:soul_sand".equals(g.item) && Integer.valueOf(3).equals(g.n), "nlu exact get");
        for (String say : new String[] {"ไปหา soulsand หน่อย", "find soul sand", "ไปหาทรายวิญญาณมาให้หน่อย", "soul sand pls", "เอา soul sand มา 10"}) {
            Nlu.Intent i = Nlu.parse(say);
            check(i.k.equals("get") && "minecraft:soul_sand".equals(i.item) || i.k.equals("gather") && i.ids != null && i.ids.length > 0 && i.ids[0].contains("soul_sand"), "nlu soul sand: " + say);
        }
        check(Nlu.parse("kill 5 minecraft:zombie").k.equals("slay") && Nlu.parse("ไปหาไข่มุกเอนเดอร์ 4").k.equals("get"), "nlu hunting");
        Nlu.Intent w = Nlu.parse("ทรายวิญญาณอยู่ไหน");
        check(w.k.equals("locate") && w.place.kind().equals("thing") && w.place.ids()[0].equals("minecraft:soul_sand"), "nlu where is a thing");
        check(Nlu.parse("where are the cows").place.kind().equals("mob") && Nlu.parse("where is minecraft:diamond").place.kind().equals("thing")
                && Nlu.parse("หมู่บ้านอยู่ไหน").place.kind().equals("structure"), "nlu where is");
        check("max".equals(Nlu.parse("ทำงานเร็วสุดๆ").text) && Nlu.parse("เร็วๆหน่อย").k.equals("speed") && Nlu.parse("speed normal").k.equals("speed"), "nlu speed");
        check(Nlu.parse("ใส่ชุดนินจา").k.equals("outfit") && Nlu.parse("outfit astronaut").k.equals("outfit"), "nlu outfit");
        check(Nlu.parse("เงียบหน่อย").k.equals("chatty") && !Nlu.parse("shut up").on && Nlu.parse("talk like me").k.equals("persona") && Nlu.parse("ทำไรอยู่").k.equals("status"), "nlu talking less");
        check(HelperEntity.OUTFITS.length == 18 && HelperEntity.OUTFIT_NAMES.length == 18, "18 outfits");
        // how to get an iron pickaxe with empty hands: wood, a wooden and a stone pickaxe, iron, smelting, crafting
        ServerLevel level = server.overworld();
        HelperEntity x = HBRegistry.HELPER.get().create(level);
        HelperEntity.initNew(x, null);
        x.moveTo(0.5, 100, 0.5, 0, 0);
        contractAndNameChecks(level, x);
        com.helperbuddy.brain.Fetch.Result r = com.helperbuddy.brain.Fetch.plan(null, x, "minecraft:iron_pickaxe", 1, false, true);
        StringBuilder plan = new StringBuilder();
        boolean mines = false, chops = false, smelts = false;
        if (r.ok()) for (com.helperbuddy.brain.Plan.Step st : r.steps()) {
            plan.append(st.k).append(st.task != null ? ":" + st.task.getString("kind") + " " + st.task.getString("item") : "").append(" | ");
            mines |= st.k.equals("mine");
            chops |= st.k.equals("chop");
            smelts |= st.task != null && st.task.getString("kind").equals("smelt");
        }
        HelperBuddy.LOG.info("[smoke] plan for an iron pickaxe from nothing: {}", plan);
        check(r.ok() && mines && chops && smelts && r.steps().size() >= 6, "planning an iron pickaxe from nothing");
        com.helperbuddy.brain.Plan.Step last = r.steps().get(r.steps().size() - 1);
        check(last.task != null && last.task.getString("item").equals("minecraft:iron_pickaxe"), "the plan ends with the pickaxe");
        // soul sand is only in the Nether: with no portal around it says so instead of looking for ever
        com.helperbuddy.brain.Fetch.Result far = com.helperbuddy.brain.Fetch.plan(null, x, "minecraft:soul_sand", 8, false, true);
        HelperBuddy.LOG.info("[smoke] soul sand from the overworld: ok={} {}", far.ok(), far.en());
        check(!far.ok() && far.en().toLowerCase().contains("nether"), "soul sand needs the nether");
        // an ender pearl is hunted for
        com.helperbuddy.brain.Fetch.Result pearl = com.helperbuddy.brain.Fetch.plan(null, x, "minecraft:ender_pearl", 2, false, true);
        check(pearl.ok() && pearl.steps().get(0).task != null && pearl.steps().get(0).task.getString("kind").equals("slay"), "ender pearls are hunted for");
        // a way of talking in the player's own words: the built-in lines take the closest style, a preset puts it back to normal
        x.setStyleNote("พูดหยาบๆ กูมึง");
        check(com.helperbuddy.talk.Persona.of(x) == com.helperbuddy.talk.Persona.Style.RUDE && !com.helperbuddy.talk.Persona.auto(x), "style note: rough");
        x.setStyleNote("talk like a sweet old pirate");
        check(com.helperbuddy.talk.Persona.of(x) == com.helperbuddy.talk.Persona.Style.POLITE, "style note: plain lines");
        x.setPersona("auto");
        check(x.styleNote().isEmpty() && com.helperbuddy.talk.Persona.auto(x), "style note cleared by a preset");
        check(com.helperbuddy.net.AiSetup.LANGUAGES[0][0].equals("en") && com.helperbuddy.net.AiSetup.PROVIDERS.length == 7, "ai setup lists");
        // the voice: its own voice by default; an AI voice only from services that speak; voices to pick from
        check(com.helperbuddy.talk.Voice.source().equals("mod"), "the mod's own voice is the default");
        check(com.helperbuddy.talk.VoiceCatalog.ALL.length >= 10 && com.helperbuddy.talk.VoiceCatalog.next("", 1).equals("a")
                && com.helperbuddy.talk.VoiceCatalog.next("a", -1).isEmpty(), "voice catalog");
        check(com.helperbuddy.client.ThaiText.numbers("21").contains("ยี่สิบเอ็ด") && com.helperbuddy.client.ThaiText.number(101).equals("หนึ่งร้อยเอ็ด"), "thai numbers");
        HelperBuddy.LOG.info("[smoke] {}", com.helperbuddy.ai.Ollama.describe());
        // what the owner attacks, it attacks: an iron golem too (but not on its own)
        net.minecraft.world.entity.animal.IronGolem golem = net.minecraft.world.entity.EntityType.IRON_GOLEM.create(level);
        check(golem != null && x.brain().combat().canTarget(golem, true) && !x.brain().combat().canTarget(golem, false), "attacking a golem only when told");
        for (String say : new String[] {"ไปล่ามัน", "kill it", "ตีไอร่อนโกเลม", "attack the iron golem", "attack minecraft:iron_golem"})
            check(Nlu.parse(say).k.equals("attack"), "nlu attack: " + say);
        check(Nlu.parse("ตีไอร่อนโกเลม").mobs[0].equals("minecraft:iron_golem") && Nlu.parse("ฆ่าชาวบ้าน 2 ตัว").k.equals("slay") && Nlu.parse("ไปล่าสัตว์").k.equals("findFood"), "nlu attack kinds");
        x.discard();
    }

    static HelperEntity hg, hp, hk;

    /** 2.17, live: digging up a kind of block until it has enough, making its own pickaxe, a crafting step of a bigger job. */
    static void startSmart(ServerLevel level) {
        BlockPos gp = base.offset(14, 0, -10);
        for (int i = 0; i < 5; i++) level.setBlockAndUpdate(gp.offset(3 + i % 3, i / 3, 2), net.minecraft.world.level.block.Blocks.SOUL_SAND.defaultBlockState());
        hg = spawnHelper(level, gp);
        hg.brain().plan().start(new java.util.ArrayList<>(java.util.List.of(com.helperbuddy.brain.Plan.gatherFor(new String[] {"minecraft:soul_sand"}, "minecraft:soul_sand", "Soul Sand", 3, false))));
        // no pickaxe, two logs: it makes one the moment it needs it
        hp = spawnHelper(level, base.offset(-14, 0, -10), new ItemStack(Items.OAK_LOG, 2));
        check(Bag.equip(hp, Bag.Kind.PICKAXE) && hp.tool().is(Items.WOODEN_PICKAXE), "making its own pickaxe");
        hk = spawnHelper(level, base.offset(-14, 0, 10), new ItemStack(Items.OAK_LOG, 1), new ItemStack(Items.COBBLESTONE, 3));
        hk.brain().tasks().start(Tasks.keep(Tasks.craft("minecraft:stone_pickaxe", 1)));
    }

    static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || h == null) return;
        t++;
        try {
            if (t == 300) {
                HelperBuddy.LOG.info("[smoke] build progress {}% (placed blocks)", h.brain().build().progress());
                check(!h.brain().build().active() || h.brain().build().progress() > 0, "build made progress");
                h.brain().leaveJob();
                h.brain().build().cancel();
                h.setMode(Mode.MINE);
            }
            if (t == 360) h.setMode(Mode.CHOP);
            // after the start, when the config file is no longer being written and reloaded
            if (t == 200) ollamaChecks();
            if (t == 380) RedstoneSmoke.build(server.overworld(), base);
            if (t == 400) RedstoneSmoke.start(server.overworld());
            if (t == 700) RedstoneSmoke.middle(server.overworld());
            if (t == 420) {
                h.brain().work().setGather(new String[] {"sand", "dirt"});
                h.setMode(Mode.GATHER);
            }
            if (t == 480) h.setMode(Mode.FOOD);
            if (t == 540) h.setMode(Mode.FARM);
            if (t == 600) {
                Nlu.MineOpts mo = new Nlu.MineOpts();
                mo.depth = 4;
                mo.length = 6;
                mo.branch = 2;
                h.brain().dig().start(mo, Direction.EAST, h.blockPosition());
                h.setMode(Mode.DIG);
            }
            // (with nobody in the game only the chunks around the start are kept ticking: looking for trees and food it may
            // have walked out of them, so it is brought back for the last part)
            if (t == 690) {
                h.brain().leaveJob();
                h.teleportTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5);
            }
            if (t == 700) h.brain().tasks().start(Tasks.craft("minecraft:crafting_table", 1));
            if (t == 760) h.brain().tasks().start(Tasks.smelt("iron", 4));
            if (t % 100 == 50) HelperBuddy.LOG.info("[smoke] t={} mode {} status '{}' tasks {} bag {}/36", t, h.mode(), h.status(), h.brain().tasks().active(), Bag.usedSlots(h));
            if (t == 790) {
                // finding a village (the flat test world has some) and a biome it doesn't have
                long t0 = System.currentTimeMillis();
                var v = com.helperbuddy.brain.Navigator.findStructure(server.overworld(), base, new String[] {"#minecraft:village"});
                HelperBuddy.LOG.info("[smoke] nearest village: {} ({} ms)", v, System.currentTimeMillis() - t0);
                check(v != null, "found a village");
                check(com.helperbuddy.brain.Navigator.findBiome(server.overworld(), base, new String[] {"minecraft:desert"}) == null, "no desert in a flat world");
            }
            if (t == 800) {
                check(h.isAlive(), "helper alive");
                StringBuilder bag = new StringBuilder();
                for (int i = 0; i < h.bag.getContainerSize(); i++)
                    if (!h.bag.getItem(i).isEmpty()) bag.append(h.bag.getItem(i).getCount()).append(' ').append(h.bag.getItem(i).getItem()).append(", ");
                HelperBuddy.LOG.info("[smoke] bag: {}", bag);
                check(Bag.count(h, Items.IRON_INGOT) > 0 || Bag.count(h, Items.CRAFTING_TABLE) > 0, "crafting / smelting produced something");
                HelperBuddy.LOG.info("[smoke] mode {} status '{}' bag {}/36", h.mode(), h.status(), Bag.usedSlots(h));
                startSkills(server.overworld());
                startSmart(server.overworld());
                startWorldJobs(server.overworld());
            }
            if (t == 820) {
                BlockPos portal = com.helperbuddy.brain.Navigator.findPortal(server.overworld(), base, 128);
                HelperBuddy.LOG.info("[smoke] nearest nether portal: {}", portal);
                check(portal != null, "found the nether portal");
            }
            if (t > 810 && t % 100 == 0)
                for (HelperEntity x : new HelperEntity[] {hf, ht, he, hb, hm, hc})
                    if (x != null) HelperBuddy.LOG.info("[smoke] skill helper {}: mode {} status '{}' task {}", x.helperName(), x.mode(), x.status(), x.brain().tasks().active());
            if (t == 1200) {
                // log everything first, then check (one run shows every skill that broke)
                int caught = Bag.count(hf, st -> !st.isEmpty() && !(st.getItem() instanceof net.minecraft.world.item.FishingRodItem));
                HelperBuddy.LOG.info("[smoke] fishing: {} things caught", caught);
                HelperBuddy.LOG.info("[smoke] trading: {} emeralds, {} wheat left", Bag.count(ht, Items.EMERALD), Bag.count(ht, Items.WHEAT));
                HelperBuddy.LOG.info("[smoke] enchanting: {} enchanted books, bag {}", Bag.count(he, Items.ENCHANTED_BOOK), bagText(he));
                HelperBuddy.LOG.info("[smoke] end crystal alive: {}, arrows left {}", crystal.isAlive(), Bag.count(hc, Items.ARROW));
                skillsOk[0] = caught > 0;
                skillsOk[1] = Bag.count(ht, Items.EMERALD) > 0;
                skillsOk[2] = Bag.count(he, Items.ENCHANTED_BOOK) > 0;
                skillsOk[3] = !crystal.isAlive();
            }
            if (t > 400 && t < 1860) RedstoneSmoke.tickBatchC(server.overworld(), t);
            if (t == 1880) RedstoneSmoke.verify(server.overworld());
            if (t == 1900) {
                int swift = Bag.count(hb, st -> com.helperbuddy.compat.Compat.potionId(st).equals("minecraft:swiftness"));
                HelperBuddy.LOG.info("[smoke] brewing: {} potions of swiftness, bag {}", swift, bagText(hb));
                HelperBuddy.LOG.info("[smoke] machine: {} iron ingots from the furnace, bag {}", Bag.count(hm, Items.IRON_INGOT), bagText(hm));
                HelperBuddy.LOG.info("[smoke] smart: soul sand {} (mode {}), stone pickaxe {}", Bag.count(hg, Items.SOUL_SAND), hg.mode(), bagText(hk));
                check(Bag.count(hg, Items.SOUL_SAND) >= 3, "digging up 3 soul sand");
                check(Bag.count(hk, Items.STONE_PICKAXE) > 0 || hk.tool().is(Items.STONE_PICKAXE), "a crafting step keeps what it made");
                check(skillsOk[0], "fishing caught something");
                check(skillsOk[1], "trading with a villager");
                check(skillsOk[2], "enchanting a book");
                check(skillsOk[3], "shooting the end crystal");
                check(swift > 0, "brewing a potion of swiftness");
                check(Bag.count(hm, Items.IRON_INGOT) > 0, "running a furnace (a machine)");
                verifyWorldJobs(server.overworld());
                HelperBuddy.LOG.info("SMOKE TEST OK");
                h = null;
                server.halt(false);
            }
        } catch (Throwable ex) {
            HelperBuddy.LOG.error("SMOKE TEST FAILED", ex);
            h = null;
            server.halt(false);
        }
    }

    static HelperEntity spawnHelper(ServerLevel level, BlockPos at, ItemStack... bag) {
        HelperEntity x = HBRegistry.HELPER.get().create(level);
        x.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0);
        HelperEntity.initNew(x, null);
        level.addFreshEntity(x);
        for (ItemStack st : bag) Bag.add(x, st);
        return x;
    }

    /** Planting trees, tearing down a hut with a chest in it, breaking 4 of 6 glass blocks, clearing a box. */
    static void startWorldJobs(ServerLevel level) {
        BlockPos pp = base.offset(36, 0, 0);
        hpl = spawnHelper(level, pp, new ItemStack(Items.OAK_SAPLING, 4), new ItemStack(Items.BONE_MEAL, 16));
        net.minecraft.nbt.CompoundTag plant = com.helperbuddy.brain.Wreck.plant("minecraft:oak_sapling", 4);
        plant.putBoolean("grow", true);
        hpl.brain().tasks().start(plant);
        // a little plank hut with a chest inside
        hut = base.offset(36, 0, -36);
        var planks = net.minecraft.world.level.block.Blocks.OAK_PLANKS.defaultBlockState();
        for (int x = 0; x < 5; x++)
            for (int z = 0; z < 5; z++)
                for (int y = 0; y < 4; y++) {
                    boolean wall = x == 0 || x == 4 || z == 0 || z == 4 || y == 3;
                    if (wall && !(z == 0 && x == 2 && y < 2)) level.setBlockAndUpdate(hut.offset(x, y, z), planks);
                }
        level.setBlockAndUpdate(hut.offset(2, 0, 2), net.minecraft.world.level.block.Blocks.CHEST.defaultBlockState());
        hwr = spawnHelper(level, hut.offset(2, 0, -2), new ItemStack(Items.IRON_AXE));
        net.minecraft.nbt.CompoundTag wreck = com.helperbuddy.brain.Wreck.wreck(null, false);
        wreck.putLong("seed", hut.offset(4, 1, 4).asLong());
        hwr.brain().tasks().start(wreck);
        // six glass blocks, four to break
        glassAt = base.offset(36, 0, 36);
        for (int x = 0; x < 6; x++) level.setBlockAndUpdate(glassAt.offset(x, 0, 3), net.minecraft.world.level.block.Blocks.GLASS.defaultBlockState());
        hbr = spawnHelper(level, glassAt, new ItemStack(Items.STONE_PICKAXE));
        hbr.brain().tasks().start(com.helperbuddy.brain.Wreck.breakBlocks(null, "minecraft:glass", 4, null));
        // a 3x2x3 box of cobblestone, cleared by its corners
        boxAt = base.offset(-36, 0, 36);
        for (BlockPos q : BlockPos.betweenClosed(boxAt.offset(2, 0, 2), boxAt.offset(4, 1, 4))) level.setBlockAndUpdate(q, net.minecraft.world.level.block.Blocks.COBBLESTONE.defaultBlockState());
        har = spawnHelper(level, boxAt, new ItemStack(Items.STONE_PICKAXE));
        BlockPos a = boxAt.offset(2, 0, 2), b = boxAt.offset(4, 1, 4);
        har.brain().tasks().start(com.helperbuddy.brain.Wreck.breakBlocks(null, null, null, new int[] {a.getX(), a.getY(), a.getZ(), b.getX(), b.getY(), b.getZ()}));
    }

    static int countBlocks(ServerLevel level, BlockPos from, BlockPos to, java.util.function.Predicate<net.minecraft.world.level.block.state.BlockState> f) {
        int n = 0;
        for (BlockPos q : BlockPos.betweenClosed(from, to)) if (f.test(level.getBlockState(q))) n++;
        return n;
    }

    static void verifyWorldJobs(ServerLevel level) {
        BlockPos pp = base.offset(36, 0, 0);
        int saplings = countBlocks(level, pp.offset(-16, -2, -16), pp.offset(16, 2, 16), s -> s.is(net.minecraft.tags.BlockTags.SAPLINGS));
        int logs = countBlocks(level, pp.offset(-16, 0, -16), pp.offset(16, 0, 16), s -> s.is(net.minecraft.world.level.block.Blocks.OAK_LOG));
        int planks = countBlocks(level, hut, hut.offset(4, 3, 4), s -> s.is(net.minecraft.world.level.block.Blocks.OAK_PLANKS));
        boolean chest = level.getBlockState(hut.offset(2, 0, 2)).is(net.minecraft.world.level.block.Blocks.CHEST);
        int glass = countBlocks(level, glassAt.offset(0, 0, 3), glassAt.offset(5, 0, 3), s -> s.is(net.minecraft.world.level.block.Blocks.GLASS));
        int cobble = countBlocks(level, boxAt.offset(2, 0, 2), boxAt.offset(4, 1, 4), s -> !s.isAir());
        HelperBuddy.LOG.info("[smoke] planting: {} saplings and {} grown trees standing, {} saplings left in the bag ({}); tearing down: {} planks left, chest kept {}, {} planks in the bag ({}); "
                        + "breaking glass: {} of 6 left ({}); clearing a box: {} blocks left ({})",
                saplings, logs, Bag.count(hpl, Items.OAK_SAPLING), hpl.status(), planks, chest, Bag.count(hwr, Items.OAK_PLANKS), hwr.status(), glass, hbr.status(), cobble, har.status());
        check(Bag.count(hpl, Items.OAK_SAPLING) == 0 && saplings + logs >= 3 && logs > 0, "planting trees (and bone meal grows them)");
        check(planks == 0 && chest, "tearing down a hut, leaving the chest");
        check(glass == 2, "breaking 4 of the 6 glass blocks");
        check(cobble == 0, "clearing every block in a box");
    }

    /** One helper for each skill, each with what it needs, all at once. */
    static void startSkills(ServerLevel level) {
        // fishing at a little pond
        BlockPos fp = base.offset(20, 0, 20);
        for (int dx = 2; dx <= 4; dx++)
            for (int dz = -1; dz <= 1; dz++) level.setBlockAndUpdate(fp.offset(dx, -1, dz), net.minecraft.world.level.block.Blocks.WATER.defaultBlockState());
        hf = spawnHelper(level, fp, new ItemStack(Items.FISHING_ROD));
        net.minecraft.nbt.CompoundTag fish = Tasks.fish(2);
        fish.putBoolean("fast", true);
        hf.brain().tasks().start(fish);
        // trading with a farmer who buys wheat
        BlockPos tp = base.offset(-20, 0, 20);
        ht = spawnHelper(level, tp, new ItemStack(Items.WHEAT, 40));
        net.minecraft.world.entity.npc.Villager v = net.minecraft.world.entity.EntityType.VILLAGER.create(level);
        v.moveTo(tp.getX() + 2.5, tp.getY(), tp.getZ() + 0.5, 0, 0);
        v.setVillagerData(v.getVillagerData().setProfession(net.minecraft.world.entity.npc.VillagerProfession.FARMER));
        v.setNoAi(true);
        level.addFreshEntity(v);
        //#if MC>=12100
        //$$ v.getOffers().add(new net.minecraft.world.item.trading.MerchantOffer(new net.minecraft.world.item.trading.ItemCost(Items.WHEAT, 20), new ItemStack(Items.EMERALD), 12, 2, 0.05f));
        //#else
        v.getOffers().add(new net.minecraft.world.item.trading.MerchantOffer(new ItemStack(Items.WHEAT, 20), new ItemStack(Items.EMERALD), 12, 2, 0.05f));
        //#endif
        ht.brain().tasks().start(Tasks.trade("minecraft:emerald", null, 1));
        // enchanting a book
        BlockPos ep = base.offset(20, 0, -20);
        level.setBlockAndUpdate(ep.offset(2, 0, 0), net.minecraft.world.level.block.Blocks.ENCHANTING_TABLE.defaultBlockState());
        he = spawnHelper(level, ep, new ItemStack(Items.BOOK), new ItemStack(Items.LAPIS_LAZULI, 3));
        net.minecraft.nbt.CompoundTag en = Tasks.enchant(null, "book");
        en.putBoolean("free", true);
        he.brain().tasks().start(en);
        // brewing swiftness: nether wart, then sugar
        BlockPos bp = base.offset(-20, 0, -20);
        level.setBlockAndUpdate(bp.offset(2, 0, 0), net.minecraft.world.level.block.Blocks.BREWING_STAND.defaultBlockState());
        ItemStack water = com.helperbuddy.compat.Compat.potion(Items.POTION, "minecraft:water");
        hb = spawnHelper(level, bp, water.copy(), water.copy(), water.copy(), new ItemStack(Items.NETHER_WART), new ItemStack(Items.SUGAR), new ItemStack(Items.BLAZE_POWDER, 2));
        hb.brain().tasks().start(Tasks.brew("minecraft:swiftness", null, 3));
        // a furnace run as a machine
        BlockPos mp = base.offset(0, 0, -24);
        level.setBlockAndUpdate(mp.offset(2, 0, 0), net.minecraft.world.level.block.Blocks.FURNACE.defaultBlockState());
        hm = spawnHelper(level, mp, new ItemStack(Items.RAW_IRON, 2), new ItemStack(Items.COAL, 4));
        hm.brain().tasks().start(Tasks.machine("minecraft:raw_iron", 2, "furnace", null, "run"));
        // an end crystal to shoot
        BlockPos cp = base.offset(0, 0, 14);
        hc = spawnHelper(level, cp, new ItemStack(Items.BOW), new ItemStack(Items.ARROW, 16));
        crystal = new net.minecraft.world.entity.boss.enderdragon.EndCrystal(level, cp.getX() + 0.5, cp.getY() + 3, cp.getZ() + 10.5);
        ((net.minecraft.world.entity.boss.enderdragon.EndCrystal) crystal).setShowBottom(false);
        level.addFreshEntity(crystal);
        hc.brain().combat().startBoss();
        // a nether portal to find
        BlockPos pp = base.offset(-26, 0, 0);
        for (int x = 0; x <= 3; x++)
            for (int y = 0; y <= 4; y++) {
                boolean frame = x == 0 || x == 3 || y == 0 || y == 4;
                if (frame) level.setBlockAndUpdate(pp.offset(x, y, 0), net.minecraft.world.level.block.Blocks.OBSIDIAN.defaultBlockState());
            }
        for (int x = 1; x <= 2; x++)
            for (int y = 1; y <= 3; y++)
                level.setBlock(pp.offset(x, y, 0), net.minecraft.world.level.block.Blocks.NETHER_PORTAL.defaultBlockState()
                        .setValue(net.minecraft.world.level.block.NetherPortalBlock.AXIS, Direction.Axis.X), 2 | 16);
        HelperBuddy.LOG.info("[smoke] skills started");
    }

    /** Characters, moods, sulking and making up: the pure parts. */
    static void moodChecks() {
        java.util.Random r = new java.util.Random(7);
        com.helperbuddy.talk.MoodCore.Heard h = com.helperbuddy.talk.MoodCore.hear("ขอโทษนะ เก่งมากเลย");
        check(h.sorry() && h.praise(), "mood hears sorry and praise");
        check(com.helperbuddy.talk.MoodCore.hear("โง่จริงๆ").insult(), "mood hears an insult");
        check(!com.helperbuddy.talk.MoodCore.hear("ไม่ได้ว่าโง่นะ").insult(), "a denied insult is no insult");
        check(com.helperbuddy.talk.MoodCore.hear("เป็นไงบ้าง").asksFeeling(), "mood hears how are you");
        check(com.helperbuddy.talk.MoodCore.moodDelta(com.helperbuddy.talk.MoodCore.hear("sorry, you're awesome"), com.helperbuddy.talk.MoodCore.Trait.GRUMPY, -80) > 0, "making up raises the mood");
        // never refuses safety orders, never when it never sulks, never in a good mood
        for (String safe : new String[]{"come", "follow", "stay", "cancel", "rescue", "fight"})
            for (int i = 0; i < 200; i++)
                check(com.helperbuddy.talk.MoodCore.decide(safe, -100, com.helperbuddy.talk.MoodCore.Trait.GRUMPY, 3, false, false, 0, r) != com.helperbuddy.talk.MoodCore.Answer.REFUSE, "never refuses " + safe);
        int refused = 0;
        for (int i = 0; i < 400; i++) {
            check(com.helperbuddy.talk.MoodCore.decide("chop", -100, com.helperbuddy.talk.MoodCore.Trait.GRUMPY, 0, false, false, 0, r) != com.helperbuddy.talk.MoodCore.Answer.REFUSE, "never refuses when told never to sulk");
            check(com.helperbuddy.talk.MoodCore.decide("chop", 40, com.helperbuddy.talk.MoodCore.Trait.LAZY, 3, false, false, 0, r) != com.helperbuddy.talk.MoodCore.Answer.REFUSE, "never refuses in a good mood");
            check(com.helperbuddy.talk.MoodCore.decide("chop", -100, com.helperbuddy.talk.MoodCore.Trait.GRUMPY, 3, true, false, 0, r) != com.helperbuddy.talk.MoodCore.Answer.REFUSE, "asking again always works");
            if (com.helperbuddy.talk.MoodCore.decide("chop", -90, com.helperbuddy.talk.MoodCore.Trait.GRUMPY, 3, false, false, 0, r) == com.helperbuddy.talk.MoodCore.Answer.REFUSE) refused++;
        }
        check(refused > 40 && refused < 300, "a furious helper sometimes says no (" + refused + " of 400)");
        // moods come back slowly, not all at once
        int m = -80;
        int after = com.helperbuddy.talk.MoodCore.drift(m, com.helperbuddy.talk.MoodCore.Trait.CHEERFUL, 50);
        check(after > m && after - m <= 5, "the mood comes back slowly (" + m + " -> " + after + ")");
        check(Nlu.parse("นิสัยแบบขี้อ้อน").k.equals("trait") && "clingy".equals(Nlu.parse("นิสัยแบบขี้อ้อน").text), "nlu trait th");
        check("lazy".equals(Nlu.parse("personality lazy").text), "nlu trait en");
        check("random".equals(Nlu.parse("นิสัยสุ่มเลย").text), "nlu trait random");
        check(Nlu.parse("อย่าแกล้งนะ").k.equals("pranks") && !Nlu.parse("อย่าแกล้งนะ").on, "nlu no pranks");
        check(Nlu.parse("ห้ามงอน").k.equals("sulk") && Nlu.parse("ห้ามงอน").n == 0, "nlu never sulk");
        check(Nlu.parse("ตัดไม้ 20 ท่อน").k.equals("chop"), "pranks words don't break chop");
        // it's all saved
        com.helperbuddy.entity.Feelings f = new com.helperbuddy.entity.Feelings();
        f.born(r);
        f.trait = com.helperbuddy.talk.MoodCore.Trait.SHY;
        f.mood = -33;
        f.bond = 77;
        f.sulk = 1;
        f.pranks = true;
        com.helperbuddy.entity.Feelings g = new com.helperbuddy.entity.Feelings();
        g.load(f.save());
        check(g.trait == com.helperbuddy.talk.MoodCore.Trait.SHY && g.mood == -33 && g.bond == 77 && g.sulk == 1 && g.pranks && g.favourite.equals(f.favourite), "feelings are saved");
        check(!com.helperbuddy.talk.MoodCore.forAi(com.helperbuddy.talk.MoodCore.Trait.GRUMPY, -50, 30, 2, true, "minecraft:cake").isEmpty(), "the AI hears the mood");
        HelperBuddy.LOG.info("[smoke] moods: characters, sulking, making up and saving work ({} of 400 furious asks refused)", refused);
    }

    /** Every animation the helper plays is in its animation file, uses only bones its model has, and the picks rarely repeat. */
    /** The contract: one per player, no recipe makes it, it doesn't stack. New helpers get a fitting random name. */
    static void contractAndNameChecks(ServerLevel level, HelperEntity x) {
        int makers = 0;
        for (var rec : level.getRecipeManager().getRecipes())
            if (rec.getResultItem(level.registryAccess()).is(HBRegistry.CONTRACT.get())) makers++;
        HelperBuddy.LOG.info("[smoke] recipes that make the contract: {}, contract stack size {}", makers, new net.minecraft.world.item.ItemStack(HBRegistry.CONTRACT.get()).getMaxStackSize());
        check(makers == 0, "no recipe makes the helper contract");
        check(new net.minecraft.world.item.ItemStack(HBRegistry.CONTRACT.get()).getMaxStackSize() == 1, "the helper contract doesn't stack");
        java.util.Set<String> pool = new java.util.HashSet<>(java.util.Arrays.asList(com.helperbuddy.entity.HelperNames.EN));
        pool.addAll(java.util.Arrays.asList(com.helperbuddy.entity.HelperNames.TH));
        check(pool.contains(x.rawName()), "a new helper gets a name from the list (" + x.rawName() + ")");
        StringBuilder names = new StringBuilder();
        java.util.Set<String> seen = new java.util.HashSet<>();
        for (int i = 0; i < 8; i++) {
            HelperEntity y = HBRegistry.HELPER.get().create(level);
            HelperEntity.initNew(y, null);
            names.append(y.rawName()).append(' ');
            seen.add(y.rawName());
            check(pool.contains(y.rawName()), "every new helper gets a name from the list");
        }
        HelperBuddy.LOG.info("[smoke] new helper names: {}{}", x.rawName() + " ", names);
        check(seen.size() == 8, "eight new helpers in a row get eight different names");
        // one owner's helpers never share a name, and the list runs out only after every name was used
        for (boolean thai : new boolean[] {true, false}) {
            java.util.List<String> taken = new java.util.ArrayList<>(), recent = new java.util.ArrayList<>();
            String[] all = thai ? com.helperbuddy.entity.HelperNames.TH : com.helperbuddy.entity.HelperNames.EN;
            java.util.Random r = new java.util.Random(7);
            for (int i = 0; i < all.length; i++) taken.add(com.helperbuddy.entity.HelperNames.pick(r, thai, taken, recent));
            check(new java.util.HashSet<>(taken).size() == all.length, "an owner's helpers all get different names (" + (thai ? "Thai" : "English") + ")");
        }
        check(com.helperbuddy.entity.HelperNames.TH.length >= 60 && com.helperbuddy.entity.HelperNames.EN.length >= 60, "plenty of names to pick from");
        x.setHelperName("Captain");
        HelperEntity.initNew(x, null);
        check("Captain".equals(x.helperName()), "a helper keeps the name it was given");
    }

    static void animChecks(HelperEntity h) {
        com.google.gson.JsonObject anims, geo;
        try (java.io.Reader r = new java.io.InputStreamReader(SmokeTest.class.getResourceAsStream("/assets/helperbuddy/animations/entity/helper.animation.json"), java.nio.charset.StandardCharsets.UTF_8);
             java.io.Reader g = new java.io.InputStreamReader(SmokeTest.class.getResourceAsStream("/assets/helperbuddy/geo/entity/helper.geo.json"), java.nio.charset.StandardCharsets.UTF_8)) {
            anims = com.google.gson.JsonParser.parseReader(r).getAsJsonObject().getAsJsonObject("animations");
            geo = com.google.gson.JsonParser.parseReader(g).getAsJsonObject();
        } catch (Exception e) {
            throw new IllegalStateException("check failed: animation files load", e);
        }
        Set<String> bones = new HashSet<>();
        for (com.google.gson.JsonElement gm : geo.getAsJsonArray("minecraft:geometry"))
            for (com.google.gson.JsonElement b : gm.getAsJsonObject().getAsJsonArray("bones")) bones.add(b.getAsJsonObject().get("name").getAsString());
        Set<String> missing = new TreeSet<>(), badBones = new TreeSet<>();
        for (String a : com.helperbuddy.entity.AnimSet.allAnims()) {
            com.google.gson.JsonObject an = anims.getAsJsonObject(com.helperbuddy.entity.AnimSet.PREFIX + a);
            if (an == null) {
                missing.add(a);
                continue;
            }
            if (an.has("bones")) for (String b : an.getAsJsonObject("bones").keySet()) if (!bones.contains(b)) badBones.add(a + ":" + b);
        }
        check(missing.isEmpty(), "animations missing from the file: " + missing);
        check(badBones.isEmpty(), "animations move bones the model lacks: " + badBones);
        java.util.Random r = new java.util.Random(7);
        for (String kind : com.helperbuddy.entity.AnimSet.ACTIONS.keySet()) {
            java.util.Deque<String> hist = com.helperbuddy.entity.AnimSet.history();
            String last = null;
            Set<String> seen = new HashSet<>();
            for (int i = 0; i < 60; i++) {
                String v = com.helperbuddy.entity.AnimSet.pick(kind, r, hist, 3);
                check(v != null, "a variant for " + kind);
                if (com.helperbuddy.entity.AnimSet.ACTIONS.get(kind).length > 1) check(!v.equals(last), kind + " played the same variant twice in a row");
                last = v;
                seen.add(v);
            }
            check(seen.size() == com.helperbuddy.entity.AnimSet.ACTIONS.get(kind).length, "every variant of " + kind + " comes up");
        }
        java.util.Deque<String> fh = com.helperbuddy.entity.AnimSet.history();
        java.util.List<String> got = new java.util.ArrayList<>();
        for (int i = 0; i < 200; i++) got.add(com.helperbuddy.entity.AnimSet.pickFrom(com.helperbuddy.entity.AnimSet.FIDGETS, r, fh, 4));
        for (int i = 1; i < got.size(); i++)
            for (int k = Math.max(0, i - 4); k < i; k++) check(!got.get(i).equals(got.get(k)), "a fidget came back within 4 picks: " + got.get(i));
        for (int i = 0; i < 50; i++) check(com.helperbuddy.entity.AnimSet.nextStyle(5, i % 5, r) != i % 5, "a new style differs from the last");
        check(com.helperbuddy.entity.AnimSet.kindOf("cheer_flip").equals("cheer") && com.helperbuddy.entity.AnimSet.kindOf("nonsense") == null, "variants know their kind");
        // the server side plays every kind without trouble
        for (String kind : com.helperbuddy.entity.AnimSet.ACTIONS.keySet()) h.act(kind);
        for (String a : com.helperbuddy.entity.AnimSet.actionAnims()) h.actExact(a);
        h.greetSoon();
        HelperBuddy.LOG.info("[smoke] animations: {} kinds of action, {} variants, {} fidgets, all in the file", com.helperbuddy.entity.AnimSet.ACTIONS.size(),
                com.helperbuddy.entity.AnimSet.actionAnims().size(), com.helperbuddy.entity.AnimSet.FIDGETS.length);
    }

    static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException("check failed: " + what);
    }
}
