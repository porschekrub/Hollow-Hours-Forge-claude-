package com.helperbuddy.talk;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * The helper's actions as AI tools (function calling). Every tool call becomes one of the body's own short English
 * orders ("get 5 minecraft:oak_log", "plant 4 birch trees", "tear down this building"), so a call goes through the same
 * checks and the same work as a typed order. The typed tools cover the common orders; "command" takes any other one.
 */
public final class AiTools {
    private AiTools() {}

    /** One tool the AI called: its name and its arguments. */
    public record Call(String name, JsonObject args) {}

    /** What came back: the words to say, the tools called (in order), and whether the model refused tools altogether. */
    public record Reply(String text, List<Call> calls, boolean noTools) {}

    static final String[] TREES = {"oak", "birch", "spruce", "jungle", "acacia", "dark oak", "cherry", "mangrove"};

    /** The tools, each {name, description, parameters (JSON schema)}. */
    public static JsonArray defs() {
        JsonArray a = new JsonArray();
        a.add(tool("get_item", "Bring the player some of ANY item or block by its real Java id. The helper works out the way by itself (mines, chops, crafts, smelts, hunts, fishes, goes to the Nether).",
                props(p("item_id", "string", "Java id, e.g. minecraft:oak_log, minecraft:diamond, minecraft:soul_sand"), p("count", "integer", "How many; leave out for some"),
                        p("until_full", "boolean", "Keep going until its bag is full")), "item_id"));
        JsonObject kind = p("kind", "string", "Kind of tree; leave out for any");
        JsonArray en = new JsonArray();
        for (String t : TREES) en.add(t);
        kind.add("enum", en);
        a.add(tool("plant_trees", "Plant trees around here (it gets saplings first when it has none).",
                props(kind, p("count", "integer", "How many trees"), p("grow", "boolean", "Use bone meal so they grow at once")), null));
        JsonObject design = p("design", "string", "A ready-made, tested design. ALWAYS pick one when the request fits any of them, even loosely (a golem farm is ironfarm, "
                + "an xp grinder is mobfarm, a stone maker is cobblegen, a plain house is standard): " + designList() + ". Leave it out only for something none of these is.");
        JsonArray ids = new JsonArray();
        for (String[] t : com.helperbuddy.gen.ExtraGen.TYPES) ids.add(t[0]);
        design.add("enum", ids);
        a.add(tool("build", "Build something. Pick a ready-made design whenever one fits (they are tested and always work); describe it in \"what\" only when no design fits, then it designs it from scratch.",
                props(design, p("count", "integer", "How many cells (tradinghall), hives (honeyfarm), furnaces (supersmelter), kinds (sorter) or rows (cropfarm)"),
                        p("floors", "integer", "Floors, for houses and buildings"), p("details", "string", "Other wishes in English: big, small, modern, medieval, thai, with a pool, for 5 people, melon, carrots, a song..."),
                        p("what", "string", "Only when no design fits: what to build, in English, e.g. \"a dragon statue\", \"a rocket\"")), null));
        JsonObject which = p("which", "string", "looked_at: the building the player looks at; your_last_build: the helper's own last build");
        JsonArray w = new JsonArray();
        w.add("looked_at");
        w.add("your_last_build");
        which.add("enum", w);
        a.add(tool("tear_down", "Tear down a whole building (only when the player clearly asks for it). Chests are left alone.", props(which), "which"));
        a.add(tool("break_blocks", "Break blocks (only when the player clearly asks for it): the nearest blocks of one kind, the block the player looks at, or every block in a box.",
                props(p("block_id", "string", "Java id of the kind of block, e.g. minecraft:glass"), p("count", "integer", "How many blocks of that kind"),
                        p("looked_at", "boolean", "The one block the player looks at"), ints("from", "One corner x y z of a box"), ints("to", "The other corner x y z of the box")), null));
        a.add(tool("kill", "Go hunting for a kind of creature and kill it.", props(p("mob_id", "string", "Java id, e.g. minecraft:zombie, minecraft:cow"), p("count", "integer", "How many")), "mob_id"));
        a.add(tool("craft", "Craft an item (it gets the ingredients when it lacks them).", props(p("item", "string", "Item name or Java id"), p("count", "integer", "How many")), "item"));
        a.add(tool("find_place", "Tell where something is (a structure, biome, item, block, mob, player, home, the place the player died) or lead the player there.",
                props(p("what", "string", "e.g. village, stronghold, desert, minecraft:diamond_ore, my home, where i died"), p("lead", "boolean", "Walk ahead and take the player there")), "what"));
        a.add(tool("go_to", "Walk to coordinates.", props(p("x", "integer", "X"), p("y", "integer", "Y"), p("z", "integer", "Z")), "x"));
        a.add(tool("command", "Any other order, written exactly in one of the forms of the order list (come, follow me, stay, cancel, mine, chop wood, fish, farm, smelt, enchant, brew, trade, "
                + "give me, put things in the chest, guard, fight, outfit, speed up, remember that ...).", props(p("order", "string", "The order, in one of the exact English forms")), "order"));
        return a;
    }

    /** "ironfarm (Iron farm)", ... for the build tool's description. */
    static String designList() {
        StringBuilder sb = new StringBuilder();
        for (String[] t : com.helperbuddy.gen.ExtraGen.TYPES) {
            if (sb.length() > 0) sb.append(", ");
            sb.append(t[0]).append(" (").append(t[2]).append(')');
        }
        return sb.toString();
    }

    /** The word a design counts in. */
    static String unit(String design) {
        return switch (design.toLowerCase(Locale.ROOT).replace("_", "")) {
            case "tradinghall" -> "cells";
            case "honeyfarm" -> "hives";
            case "cactusfarm" -> "cacti";
            case "supersmelter" -> "furnaces";
            case "sorter" -> "kinds";
            case "cropfarm" -> "rows";
            default -> "";
        };
    }

    static JsonObject tool(String name, String desc, JsonObject props, String required) {
        JsonObject t = new JsonObject();
        t.addProperty("name", name);
        t.addProperty("description", desc);
        JsonObject params = new JsonObject();
        params.addProperty("type", "object");
        params.add("properties", props);
        if (required != null) {
            JsonArray r = new JsonArray();
            r.add(required);
            params.add("required", r);
        }
        t.add("parameters", params);
        return t;
    }

    static JsonObject p(String name, String type, String desc) {
        JsonObject o = new JsonObject();
        o.addProperty("$name", name);
        o.addProperty("type", type);
        o.addProperty("description", desc);
        return o;
    }

    static JsonObject ints(String name, String desc) {
        JsonObject o = p(name, "array", desc);
        JsonObject it = new JsonObject();
        it.addProperty("type", "integer");
        o.add("items", it);
        return o;
    }

    static JsonObject props(JsonObject... ps) {
        JsonObject o = new JsonObject();
        for (JsonObject p : ps) {
            String n = p.remove("$name").getAsString();
            o.add(n, p);
        }
        return o;
    }

    // ------------------------------------------------------------------ the request, per kind of API
    /** OpenAI-style ("tools": [{type: function, function: {...}}]): OpenAI, Ollama, Groq, OpenRouter, Gemini's compatible endpoint, custom. */
    static JsonArray openAi() {
        JsonArray out = new JsonArray();
        for (JsonElement e : defs()) {
            JsonObject f = new JsonObject();
            f.addProperty("type", "function");
            f.add("function", e);
            out.add(f);
        }
        return out;
    }

    /** Anthropic ("tools": [{name, description, input_schema}]). */
    static JsonArray anthropic() {
        JsonArray out = new JsonArray();
        for (JsonElement e : defs()) {
            JsonObject t = e.getAsJsonObject();
            t.add("input_schema", t.remove("parameters"));
            out.add(t);
        }
        return out;
    }

    /** Gemini's own API ("tools": [{functionDeclarations: [...]}]). */
    static JsonArray gemini() {
        JsonObject fd = new JsonObject();
        fd.add("functionDeclarations", defs());
        JsonArray out = new JsonArray();
        out.add(fd);
        return out;
    }

    // ------------------------------------------------------------------ reading the answer
    static Reply readOpenAi(String body) {
        JsonObject m = JsonParser.parseString(body).getAsJsonObject().getAsJsonArray("choices").get(0).getAsJsonObject().getAsJsonObject("message");
        String text = m.has("content") && m.get("content").isJsonPrimitive() ? m.get("content").getAsString() : "";
        List<Call> calls = new ArrayList<>();
        if (m.has("tool_calls") && m.get("tool_calls").isJsonArray())
            for (JsonElement e : m.getAsJsonArray("tool_calls")) {
                JsonObject f = e.getAsJsonObject().getAsJsonObject("function");
                if (f == null || !f.has("name")) continue;
                JsonElement a = f.get("arguments");
                calls.add(new Call(f.get("name").getAsString(), args(a)));
            }
        return new Reply(text, calls, false);
    }

    static Reply readAnthropic(String body) {
        StringBuilder sb = new StringBuilder();
        List<Call> calls = new ArrayList<>();
        for (JsonElement c : JsonParser.parseString(body).getAsJsonObject().getAsJsonArray("content")) {
            JsonObject co = c.getAsJsonObject();
            String type = co.has("type") ? co.get("type").getAsString() : "";
            if (type.equals("text")) sb.append(co.get("text").getAsString());
            else if (type.equals("tool_use")) calls.add(new Call(co.get("name").getAsString(), args(co.get("input"))));
        }
        return new Reply(sb.toString(), calls, false);
    }

    static Reply readGemini(String body) {
        StringBuilder sb = new StringBuilder();
        List<Call> calls = new ArrayList<>();
        JsonObject content = JsonParser.parseString(body).getAsJsonObject().getAsJsonArray("candidates").get(0).getAsJsonObject().getAsJsonObject("content");
        if (content != null && content.has("parts"))
            for (JsonElement p : content.getAsJsonArray("parts")) {
                JsonObject po = p.getAsJsonObject();
                if (po.has("thought") && po.get("thought").getAsBoolean()) continue;
                if (po.has("functionCall")) {
                    JsonObject fc = po.getAsJsonObject("functionCall");
                    calls.add(new Call(fc.get("name").getAsString(), args(fc.get("args"))));
                } else if (po.has("text")) sb.append(po.get("text").getAsString());
            }
        return new Reply(sb.toString(), calls, false);
    }

    public static Reply readOpenAiForTest(String body) {
        return readOpenAi(body);
    }

    public static Reply readAnthropicForTest(String body) {
        return readAnthropic(body);
    }

    public static Reply readGeminiForTest(String body) {
        return readGemini(body);
    }

    /** Arguments come as an object, or as a JSON string of one (OpenAI). */
    static JsonObject args(JsonElement a) {
        try {
            if (a == null || a.isJsonNull()) return new JsonObject();
            if (a.isJsonObject()) return a.getAsJsonObject();
            JsonElement e = JsonParser.parseString(a.getAsString());
            return e.isJsonObject() ? e.getAsJsonObject() : new JsonObject();
        } catch (Exception e) {
            return new JsonObject();
        }
    }

    /**
     * A test's stand-in answer: {"tool_calls":[{"name":..,"args":{..}}],"reply":".."}, {"no_tools":true}, the plain
     * {"commands":[..],"reply":".."} of the text way (each order as a "command" call), or plain words.
     */
    static Reply readStub(String s) {
        if (s == null) return null;
        JsonObject o = AiBridge.jsonIn(s);
        if (o == null) return new Reply(s, List.of(), false);
        if (o.has("no_tools") && o.get("no_tools").getAsBoolean()) return new Reply("", List.of(), true);
        String text = o.has("reply") && o.get("reply").isJsonPrimitive() ? o.get("reply").getAsString() : "";
        List<Call> calls = new ArrayList<>();
        if (o.has("tool_calls"))
            for (JsonElement e : o.getAsJsonArray("tool_calls")) {
                JsonObject c = e.getAsJsonObject();
                calls.add(new Call(c.get("name").getAsString(), args(c.get("args"))));
            }
        if (o.has("commands"))
            for (JsonElement e : o.getAsJsonArray("commands")) {
                JsonObject a = new JsonObject();
                a.addProperty("order", e.getAsString());
                calls.add(new Call("command", a));
            }
        return new Reply(text, calls, false);
    }

    // ------------------------------------------------------------------ calls -> the body's orders
    /** The answer in the text way's shape, {"commands":[...],"reply":"..."}, so both ways run the same. */
    public static JsonObject asCommands(Reply r) {
        JsonObject o = new JsonObject();
        JsonArray cs = new JsonArray();
        for (Call c : r.calls()) {
            String order = order(c);
            if (order != null && !order.isBlank()) cs.add(order.trim());
        }
        o.add("commands", cs);
        o.addProperty("reply", r.text() == null ? "" : r.text().replaceAll("(?s)<think>.*?</think>", "").trim());
        return o;
    }

    static String str(JsonObject a, String k) {
        return a.has(k) && a.get(k).isJsonPrimitive() ? a.get(k).getAsString().trim() : null;
    }

    static Integer num(JsonObject a, String k) {
        try {
            return a.has(k) && a.get(k).isJsonPrimitive() ? (int) Math.round(a.get(k).getAsDouble()) : null;
        } catch (Exception e) {
            return null;
        }
    }

    static boolean yes(JsonObject a, String k) {
        try {
            return a.has(k) && a.get(k).isJsonPrimitive() && a.get(k).getAsBoolean();
        } catch (Exception e) {
            return false;
        }
    }

    static int[] xyz(JsonObject a, String k) {
        if (!a.has(k)) return null;
        try {
            JsonElement e = a.get(k);
            int[] v = new int[3];
            if (e.isJsonArray() && e.getAsJsonArray().size() >= 3) {
                for (int i = 0; i < 3; i++) v[i] = (int) Math.round(e.getAsJsonArray().get(i).getAsDouble());
                return v;
            }
            if (e.isJsonPrimitive()) {
                String[] ps = e.getAsString().trim().split("[\\s,]+");
                if (ps.length < 3) return null;
                for (int i = 0; i < 3; i++) v[i] = (int) Math.round(Double.parseDouble(ps[i]));
                return v;
            }
        } catch (Exception ignored) {
        }
        return null;
    }

    static String id(String s) {
        if (s == null) return null;
        s = s.trim().toLowerCase(Locale.ROOT).replace(' ', '_');
        return s.contains(":") ? s : "minecraft:" + s;
    }

    /** The order a call stands for (null: nothing usable in it). */
    public static String order(Call c) {
        JsonObject a = c.args() == null ? new JsonObject() : c.args();
        Integer n = num(a, "count");
        String count = n == null || n <= 0 ? "" : n + " ";
        switch (c.name()) {
            case "get_item" -> {
                String item = id(str(a, "item_id"));
                if (item == null) return null;
                return yes(a, "until_full") ? "get full " + item : "get " + count + item;
            }
            case "plant_trees" -> {
                String k = str(a, "kind");
                return "plant " + count + (k == null || k.isBlank() ? "" : k.toLowerCase(Locale.ROOT).replace('_', ' ') + " ") + "trees" + (yes(a, "grow") ? " grow them" : "");
            }
            case "build" -> {
                String d = str(a, "design");
                if (d != null && com.helperbuddy.talk.Nlu.designOf("build design " + d) != null) {
                    StringBuilder sb = new StringBuilder("build design ").append(d.toLowerCase(Locale.ROOT));
                    if (n != null && n > 0 && !unit(d).isEmpty()) sb.append(' ').append(n).append(' ').append(unit(d));
                    Integer f = num(a, "floors");
                    if (f != null && f > 0) sb.append(' ').append(f).append(" floors");
                    String more = str(a, "details");
                    if (more != null && !more.isBlank()) sb.append(' ').append(more.replaceAll("[\\r\\n]+", " "));
                    return sb.toString();
                }
                String w = str(a, "what");
                if (w == null || w.isBlank()) return null;
                w = w.replaceFirst("(?i)^build\\s+", "");
                return "build " + w;
            }
            case "tear_down" -> {
                return "your_last_build".equals(str(a, "which")) ? "tear down the house you built" : "tear down this building";
            }
            case "break_blocks" -> {
                int[] f = xyz(a, "from"), t = xyz(a, "to");
                if (f != null && t != null) return "break from " + f[0] + " " + f[1] + " " + f[2] + " to " + t[0] + " " + t[1] + " " + t[2];
                String b = str(a, "block_id");
                if (b != null && !b.isBlank()) return "break " + count + id(b);
                return "break this block";
            }
            case "kill" -> {
                String m = id(str(a, "mob_id"));
                return m == null ? null : "kill " + count + m;
            }
            case "craft" -> {
                String i = str(a, "item");
                return i == null ? null : "craft " + count + i;
            }
            case "find_place" -> {
                String w = str(a, "what");
                if (w == null || w.isBlank()) return null;
                w = w.replaceFirst("(?i)^(where is|take me to)\\s+", "");
                if (w.matches("(?i)(my home|home|where i died|i died|me|you|there)")) {
                    if (w.equalsIgnoreCase("where i died") || w.equalsIgnoreCase("i died")) return yes(a, "lead") ? "take me to where i died" : "where did i die";
                    if (w.equalsIgnoreCase("me")) return "where am i";
                    if (w.equalsIgnoreCase("you")) return "where are you";
                    if (w.equalsIgnoreCase("there")) return "take me there";
                    return yes(a, "lead") ? "take me to my home" : "where is my home";
                }
                return (yes(a, "lead") ? "take me to " : "where is ") + (w.contains(":") || w.matches("(?i)^(the|my) .*") ? w : "the " + w);
            }
            case "go_to" -> {
                Integer x = num(a, "x"), y = num(a, "y"), z = num(a, "z");
                if (x == null || z == null) return null;
                return "go to " + x + " " + (y == null ? 64 : y) + " " + z;
            }
            case "command", "run_command" -> {
                String o = str(a, "order");
                if (o == null) o = str(a, "command");
                return o;
            }
            default -> {
                // a model that made up a tool name: its arguments may still hold an order
                String o = str(a, "order");
                return o == null ? null : o;
            }
        }
    }
}
