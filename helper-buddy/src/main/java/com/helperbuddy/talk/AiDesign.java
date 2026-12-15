package com.helperbuddy.talk;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.helperbuddy.HelperBuddy;
import com.helperbuddy.brain.BuildJob;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.gen.Gen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;

import javax.annotation.Nullable;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;

/**
 * "Build anything": a build the helper has no plan for is described to the AI chosen in the settings (Claude, Gemini,
 * OpenAI, a local Ollama ...), which answers with boxes of blocks. The answer is checked (real block ids only, inside the
 * size limit, a sane number of blocks) before the helper builds it with its usual build job. Each player has a daily
 * number of designs (config aiBuildsPerDay), counted in config/helperbuddy-ai-builds.json.
 */
public final class AiDesign {
    private AiDesign() {}

    /** Why a design did not come back. */
    public enum Fail { OFF, NO_KEY, LIMIT, TIMEOUT, BAD_KEY, QUOTA, NETWORK, BAD_REPLY }

    public record Result(@Nullable List<BuildJob.CustomBlock> blocks, @Nullable String name, @Nullable Fail fail) {
        public boolean ok() {
            return fail == null && blocks != null && !blocks.isEmpty();
        }
    }

    /** The most blocks one design may have. */
    static final int MAX_BLOCKS = 40000;

    static final String PROMPT = "You design small Minecraft (Java 1.20.1) builds for a helper to place. Reply with JSON only: "
            + "{\"name\":\"short name in LANG\",\"boxes\":[{\"from\":[x,y,z],\"to\":[x,y,z],\"block\":\"minecraft:block_id\",\"hollow\":false}]}. "
            + "Coordinates are blocks: x = left/right, y = up (0 = ground level, nothing below 0), z = away from the player (the front faces z = -1). "
            + "Every coordinate must be between 0 and MAX-1. Use real Java block ids (stone_bricks, oak_planks, glass, white_wool, red_concrete, black_concrete, quartz_block, iron_block, ...). "
            + "Boxes are filled; \"hollow\":true leaves the inside empty (walls only). Later boxes overwrite earlier ones, so carve doors and windows with \"minecraft:air\" boxes. "
            + "Use 5 to 60 boxes. Make it recognisable and detailed.";

    /** Null when a design can be asked for, else why not (switched off, or the chosen AI needs a key that is missing). */
    @Nullable
    public static Fail ready() {
        if (!HBConfig.AI_ENABLED.get() || !HBConfig.AI_FOR_BUILDING.get()) return Fail.OFF;
        if (!AiBridge.enabled()) return Fail.NO_KEY;
        return null;
    }

    public static int maxSize() {
        return Math.max(8, Math.min(64, HBConfig.AI_MAX_BUILD.get()));
    }

    /** Asks the AI for a design of what the player described; never fails exceptionally. */
    public static CompletableFuture<Result> design(String text, String lang, int max) {
        Fail f = ready();
        if (f != null) return CompletableFuture.completedFuture(new Result(null, null, f));
        String sys = PROMPT.replace("MAX", String.valueOf(max)).replace("LANG", lang);
        return AiBridge.send(sys, List.of(new AiBridge.Msg("user", "Build: " + text)), 4000, 0.4)
                .thenApply(res -> fromReply(res, AiBridge.lastError, max))
                .exceptionally(e -> new Result(null, null, Fail.NETWORK));
    }

    /** What an answer comes to: the blocks, or why there are none (from the answer, or from the request's error). */
    public static Result fromReply(@Nullable String res, @Nullable String error, int max) {
        if (res == null) return new Result(null, null, failOf(error));
        JsonObject o = AiBridge.jsonIn(res);
        if (o == null) return new Result(null, null, Fail.BAD_REPLY);
        List<BuildJob.CustomBlock> blocks;
        try {
            blocks = blocks(o, max);
        } catch (Exception e) {
            HelperBuddy.LOG.warn("[Helper Buddy] the AI design could not be read: {}", e.toString());
            return new Result(null, null, Fail.BAD_REPLY);
        }
        if (blocks.isEmpty()) return new Result(null, null, Fail.BAD_REPLY);
        String name = null;
        if (o.has("name") && o.get("name").isJsonPrimitive()) name = AiBridge.clean(o.get("name").getAsString());
        return new Result(blocks, name, null);
    }

    static Fail failOf(@Nullable String error) {
        String e = error == null ? "" : error.toLowerCase(Locale.ROOT);
        if (e.contains("timed out") || e.contains("timeout")) return Fail.TIMEOUT;
        if (e.startsWith("401") || e.startsWith("403")) return Fail.BAD_KEY;
        if (e.startsWith("429") || e.contains("quota") || e.contains("rate limit")) return Fail.QUOTA;
        return Fail.NETWORK;
    }

    /** What the helper says when a design did not work out. */
    public static String[] message(Fail f, String text) {
        String prov = providerLabel();
        int n = HBConfig.AI_BUILDS_PER_DAY.get();
        return switch (f) {
            case OFF -> new String[] {"ผมยังไม่รู้จักวิธีสร้าง \"" + text + "\" ครับ ถ้าเปิด AI ออกแบบไว้ ผมจะออกแบบอะไรก็ได้ให้ §7(Mods > Helper Buddy > Config > AI)",
                    "I don't know how to build \"" + text + "\" yet. Turn on AI designs and I can design anything §7(Mods > Helper Buddy > Config > AI)"};
            case NO_KEY -> new String[] {"§cยังไม่ได้ใส่ key ของ " + prov + "§r ใส่ได้ที่ Mods > Helper Buddy > Config > AI (หรือเลือก Ollama ที่ไม่ต้องใช้ key)",
                    "§cThere is no key for " + prov + " yet.§r Add it in Mods > Helper Buddy > Config > AI (or pick Ollama, which needs none)"};
            case LIMIT -> new String[] {"วันนี้ใช้ AI ออกแบบครบ " + n + " ครั้งแล้วครับ พรุ่งนี้มาใหม่นะ (เปลี่ยนจำนวนได้ในหน้า Config)",
                    "That's all " + n + " AI designs for today. More tomorrow (the number is in the Config screen)"};
            case TIMEOUT -> new String[] {"§c" + prov + " ตอบช้าเกินไป§r ลองใหม่อีกที หรือเพิ่มเวลารอในหน้า Config",
                    "§c" + prov + " took too long to answer.§r Try again, or wait longer (Config screen)"};
            case BAD_KEY -> new String[] {"§c" + prov + " ไม่รับ key นี้§r เช็ก key ในหน้า Config อีกทีนะ", "§c" + prov + " refused the key.§r Check it in the Config screen"};
            case QUOTA -> new String[] {"§c" + prov + " บอกว่าใช้เกินโควตาแล้ว§r รอสักพักแล้วลองใหม่", "§c" + prov + " says the quota is used up.§r Wait a little and try again"};
            case NETWORK -> {
                if (java.util.List.of("offline", "nomodel", "empty").contains(AiBridge.lastKind)) {
                    String[] why = AiBridge.failText();
                    yield new String[] {"§c" + why[0], "§c" + why[1]};
                }
                yield new String[] {"§cติดต่อ " + prov + " ไม่ได้§r เช็กเน็ต (หรือว่าเปิด Ollama ไว้หรือยัง) แล้วลองใหม่",
                        "§cI couldn't reach " + prov + ".§r Check the internet (or that Ollama is running) and try again"};
            }
            case BAD_REPLY -> new String[] {"ขอโทษครับ " + prov + " ส่งแบบแปลนที่ใช้ไม่ได้กลับมา ลองอธิบายใหม่อีกทีนะ",
                    "Sorry, " + prov + " sent back a plan I can't use. Try describing it again"};
        };
    }

    public static String providerLabel() {
        return switch (AiBridge.provider()) {
            case "anthropic" -> "Claude";
            case "gemini" -> "Gemini";
            case "openai" -> "OpenAI";
            case "ollama" -> "Ollama";
            case "openrouter" -> "OpenRouter";
            case "groq" -> "Groq";
            default -> "AI";
        };
    }

    /** Expands the AI's boxes (or raw blocks) into a block list, keeping only real blocks inside the size limit. */
    public static List<BuildJob.CustomBlock> blocks(JsonObject o, int max) {
        Map<Long, BuildJob.CustomBlock> cells = new LinkedHashMap<>();
        int total = 0;
        if (o.has("boxes") && o.get("boxes").isJsonArray()) {
            for (JsonElement e : o.getAsJsonArray("boxes")) {
                if (!e.isJsonObject()) continue;
                JsonObject b = e.getAsJsonObject();
                int[] f = vec(b.get("from")), t = vec(b.get("to"));
                if (f == null) continue;
                if (t == null) t = f;
                String id = b.has("block") && b.get("block").isJsonPrimitive() ? b.get("block").getAsString() : "minecraft:stone";
                boolean air = id.endsWith(":air") || id.equals("air");
                id = air ? id : blockId(id);
                boolean hollow = b.has("hollow") && b.get("hollow").isJsonPrimitive() && b.get("hollow").getAsBoolean();
                int x0 = clamp(Math.min(f[0], t[0]), max), x1 = clamp(Math.max(f[0], t[0]), max);
                int y0 = clamp(Math.min(f[1], t[1]), max), y1 = clamp(Math.max(f[1], t[1]), max);
                int z0 = clamp(Math.min(f[2], t[2]), max), z1 = clamp(Math.max(f[2], t[2]), max);
                for (int x = x0; x <= x1; x++)
                    for (int y = y0; y <= y1; y++)
                        for (int z = z0; z <= z1; z++) {
                            if (hollow && x > x0 && x < x1 && y > y0 && y < y1 && z > z0 && z < z1) continue;
                            long k = Gen.key(x, y, z);
                            if (air) cells.remove(k);
                            else cells.put(k, new BuildJob.CustomBlock(x, y, z, id, null, null, null));
                            if (++total > 400000) return cap(cells);
                        }
            }
        }
        if (o.has("blocks") && o.get("blocks").isJsonArray()) {
            for (JsonElement e : o.getAsJsonArray("blocks")) {
                if (!e.isJsonArray()) continue;
                JsonArray a = e.getAsJsonArray();
                if (a.size() < 4) continue;
                int[] v = vec(a);
                if (v == null || !a.get(3).isJsonPrimitive()) continue;
                int x = clamp(v[0], max), y = clamp(v[1], max), z = clamp(v[2], max);
                cells.put(Gen.key(x, y, z), new BuildJob.CustomBlock(x, y, z, blockId(a.get(3).getAsString()), null, null, null));
            }
        }
        return cap(cells);
    }

    static List<BuildJob.CustomBlock> cap(Map<Long, BuildJob.CustomBlock> cells) {
        List<BuildJob.CustomBlock> out = new ArrayList<>(cells.values());
        return out.size() > MAX_BLOCKS ? new ArrayList<>(out.subList(0, MAX_BLOCKS)) : out;
    }

    /** A real block id, or stone for one the game doesn't have (and no technical blocks). */
    static String blockId(String id) {
        ResourceLocation rl = ResourceLocation.tryParse(id.contains(":") ? id.trim() : "minecraft:" + id.trim());
        if (rl == null || !BuiltInRegistries.BLOCK.containsKey(rl)) return "minecraft:stone";
        String p = rl.getPath();
        if (p.contains("command_block") || p.equals("structure_block") || p.equals("jigsaw") || p.equals("barrier") || p.equals("bedrock") || p.equals("end_portal")
                || p.equals("end_gateway") || p.equals("moving_piston") || p.equals("light") || p.equals("structure_void") || p.contains("tnt")) return "minecraft:stone";
        return rl.toString();
    }

    static int clamp(int v, int max) {
        return Math.max(0, Math.min(max - 1, v));
    }

    @Nullable
    static int[] vec(JsonElement e) {
        if (e == null || !e.isJsonArray() || e.getAsJsonArray().size() < 3) return null;
        JsonArray a = e.getAsJsonArray();
        try {
            return new int[] {a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
        } catch (Exception ex) {
            return null;
        }
    }

    // ------------------------------------------------------------------ the daily number of designs
    static Path file = Paths.get("config", "helperbuddy-ai-builds.json");
    private static final Map<String, Integer> USED = new HashMap<>();
    private static String day = "";
    private static boolean loaded;

    static String today() {
        return LocalDate.now().toString();
    }

    /** Designs this player has left today (Integer.MAX_VALUE without a limit). */
    public static synchronized int left(UUID player) {
        int n = HBConfig.AI_BUILDS_PER_DAY.get();
        if (n <= 0) return Integer.MAX_VALUE;
        load();
        return Math.max(0, n - USED.getOrDefault(player.toString(), 0));
    }

    /** Counts one design for this player; false (nothing counted) when today's number is used up. */
    public static synchronized boolean take(UUID player) {
        if (left(player) <= 0) return false;
        if (HBConfig.AI_BUILDS_PER_DAY.get() <= 0) return true;
        USED.merge(player.toString(), 1, Integer::sum);
        save();
        return true;
    }

    /** Orders and chats this player may still send to the AI today (Integer.MAX_VALUE without a limit). */
    public static synchronized int ordersLeft(UUID player) {
        int n = HBConfig.AI_COMMANDS_PER_DAY.get();
        if (n <= 0) return Integer.MAX_VALUE;
        load();
        return Math.max(0, n - USED.getOrDefault("orders:" + player, 0));
    }

    /** Counts one order sent to the AI; false (nothing counted) when today's number is used up. */
    public static synchronized boolean takeOrder(UUID player) {
        if (ordersLeft(player) <= 0) return false;
        if (HBConfig.AI_COMMANDS_PER_DAY.get() <= 0) return true;
        USED.merge("orders:" + player, 1, Integer::sum);
        save();
        return true;
    }

    /** An order the AI never answered is not counted. */
    public static synchronized void giveBackOrder(UUID player) {
        if (HBConfig.AI_COMMANDS_PER_DAY.get() <= 0) return;
        load();
        USED.computeIfPresent("orders:" + player, (k, v) -> v <= 1 ? null : v - 1);
        save();
    }

    /** A design that did not come back is not counted. */
    public static synchronized void giveBack(UUID player) {
        if (HBConfig.AI_BUILDS_PER_DAY.get() <= 0) return;
        load();
        USED.computeIfPresent(player.toString(), (k, v) -> v <= 1 ? null : v - 1);
        save();
    }

    private static void load() {
        String d = today();
        if (loaded && d.equals(day)) return;
        USED.clear();
        day = d;
        if (!loaded) {
            loaded = true;
            try {
                if (Files.exists(file)) {
                    JsonObject o = new Gson().fromJson(Files.readString(file, StandardCharsets.UTF_8), JsonObject.class);
                    if (o != null && d.equals(o.has("day") ? o.get("day").getAsString() : "") && o.has("used"))
                        for (var en : o.getAsJsonObject("used").entrySet()) USED.put(en.getKey(), en.getValue().getAsInt());
                }
            } catch (Exception e) {
                HelperBuddy.LOG.warn("[Helper Buddy] {} could not be read: {}", file, e.toString());
            }
        }
    }

    private static void save() {
        try {
            JsonObject o = new JsonObject();
            o.addProperty("day", day);
            JsonObject u = new JsonObject();
            USED.forEach(u::addProperty);
            o.add("used", u);
            if (file.getParent() != null) Files.createDirectories(file.getParent());
            Files.writeString(file, o.toString(), StandardCharsets.UTF_8);
        } catch (Exception e) {
            HelperBuddy.LOG.warn("[Helper Buddy] {} could not be saved: {}", file, e.toString());
        }
    }
}
