package com.helperbuddy.talk;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.helperbuddy.HelperBuddy;
import com.helperbuddy.config.HBConfig;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;

/**
 * Optional real AI (off by default; set it up in config/helperbuddy-common.toml with a key). Providers: gemini (free key
 * from Google AI Studio), openai, anthropic (Claude), openrouter, groq, ollama (local, no key), custom (any
 * OpenAI-compatible URL).
 * Without it the built-in Thai/English brain does everything.
 */
public final class AiBridge {
    private AiBridge() {}

    public record Msg(String role, String text) {}

    private static HttpClient client;

    static HttpClient client() {
        if (client == null) client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
        return client;
    }

    public static boolean enabled() {
        if (!HBConfig.AI_ENABLED.get()) return false;
        String p = provider();
        return p.equals("ollama") || p.equals("custom") || !HBConfig.AI_KEY.get().isBlank();
    }

    static String provider() {
        String p = HBConfig.AI_PROVIDER.get().trim().toLowerCase(Locale.ROOT);
        if (p.equals("claude")) return "anthropic";
        if (p.equals("google")) return "gemini";
        if (p.equals("chatgpt") || p.equals("gpt")) return "openai";
        return p;
    }

    static String model() {
        String m = HBConfig.AI_MODEL.get().trim();
        if (!m.isEmpty()) return m;
        String pick = ollamaPick;
        if (pick != null && provider().equals("ollama")) return pick;
        return switch (provider()) {
            case "anthropic" -> "claude-haiku-5-5";
            case "openai" -> "gpt-4o-mini";
            // understands Thai, can use tools, runs on an ordinary gaming PC (the Ollama screen offers others)
            case "ollama" -> OLLAMA_DEFAULT;
            case "openrouter" -> "openrouter/auto";
            case "groq" -> "llama-3.3-70b-versatile";
            default -> "gemini-flash-lite-latest";
        };
    }

    static String url() {
        String u = HBConfig.AI_URL.get().trim();
        if (!u.isEmpty()) {
            // "http://localhost:11434" is fine too: the chat endpoint is added
            if (!provider().equals("anthropic") && !u.endsWith("completions")) {
                u = u.replaceAll("/+$", "");
                u += u.endsWith("/v1") || u.endsWith("/openai") ? "/chat/completions" : "/v1/chat/completions";
            }
            return u;
        }
        return switch (provider()) {
            case "anthropic" -> "https://api.anthropic.com/v1/messages";
            case "openai" -> "https://api.openai.com/v1/chat/completions";
            // 127.0.0.1, not localhost: Ollama listens on IPv4 only, and localhost can mean ::1 first
            case "ollama" -> "http://127.0.0.1:11434/v1/chat/completions";
            case "openrouter" -> "https://openrouter.ai/api/v1/chat/completions";
            case "groq" -> "https://api.groq.com/openai/v1/chat/completions";
            default -> "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions";
        };
    }

    /** Short spoken reply (cleaned, one line). Completes with null on failure. */
    public static CompletableFuture<String> chat(String system, List<Msg> msgs, int maxTokens, double temperature) {
        return send(system, msgs, maxTokens, temperature).thenApply(AiBridge::clean);
    }

    /** Raw reply text (for JSON answers). Completes with null on failure; never throws. */
    public static CompletableFuture<String> send(String system, List<Msg> msgs, int maxTokens, double temperature) {
        java.util.function.BiFunction<String, List<Msg>, CompletableFuture<String>> st = stub;
        if (st != null) return st.apply(system, msgs);
        if (provider().equals("gemini") && HBConfig.AI_URL.get().isBlank()) return sendGemini(system, msgs, maxTokens, temperature);
        try {
            boolean anth = provider().equals("anthropic");
            JsonObject body = new JsonObject();
            body.addProperty("model", model());
            body.addProperty("max_tokens", maxTokens);
            body.addProperty("temperature", temperature);
            JsonArray arr = new JsonArray();
            if (anth) body.addProperty("system", system);
            else arr.add(msg("system", system));
            for (Msg m : msgs) arr.add(msg(m.role, m.text));
            body.add("messages", arr);
            thinkingOff(body);
            HttpRequest.Builder rb = HttpRequest.newBuilder(URI.create(url()))
                    .timeout(Duration.ofSeconds(timeout()))
                    .header("content-type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(body.toString()));
            String key = HBConfig.AI_KEY.get().trim();
            if (anth) rb.header("x-api-key", key).header("anthropic-version", "2023-06-01");
            else if (!key.isEmpty()) rb.header("authorization", "Bearer " + key);
            return client().sendAsync(rb.build(), HttpResponse.BodyHandlers.ofString()).thenCompose(r -> {
                if (r.statusCode() / 100 != 2) {
                    if (askAgain(r.statusCode(), r.body())) return send(system, msgs, maxTokens, temperature);
                    failed(r.statusCode(), r.body());
                    return CompletableFuture.completedFuture((String) null);
                }
                lastError = "";
                lastKind = "";
                String text = parse(r.body(), anth);
                if (text == null || text.replaceAll("(?s)<think>.*?</think>", "").isBlank()) {
                    HelperBuddy.LOG.warn("[Helper Buddy] the AI answered with nothing: {}", trim(r.body(), 300));
                    lastError = "empty answer";
                    lastKind = "empty";
                    text = null;
                }
                return CompletableFuture.completedFuture(text);
            }).exceptionally(e -> {
                failed(e);
                return null;
            });
        } catch (Exception e) {
            failed(e);
            return CompletableFuture.completedFuture(null);
        }
    }

    /** The Ollama model used when none is set. */
    public static final String OLLAMA_DEFAULT = "qwen3.5:4b";

    /**
     * Asks with the helper's actions as tools (function calling). Completes with null on failure (never throws); with a
     * reply whose noTools is true when the model can't use tools (many small Ollama models), so the text way is used.
     */
    public static CompletableFuture<AiTools.Reply> sendTools(String system, List<Msg> msgs, int maxTokens, double temperature) {
        java.util.function.BiFunction<String, List<Msg>, CompletableFuture<String>> st = stub;
        if (st != null) return st.apply(system, msgs).thenApply(AiTools::readStub);
        String prov = provider();
        boolean gem = prov.equals("gemini") && HBConfig.AI_URL.get().isBlank(), anth = prov.equals("anthropic");
        try {
            JsonObject body = new JsonObject();
            String key = HBConfig.AI_KEY.get().trim();
            HttpRequest.Builder rb;
            if (gem) {
                body.add("systemInstruction", parts(system));
                JsonArray contents = new JsonArray();
                for (Msg m : msgs) {
                    JsonObject c = parts(m.text);
                    c.addProperty("role", m.role.equals("assistant") ? "model" : "user");
                    contents.add(c);
                }
                body.add("contents", contents);
                body.add("tools", AiTools.gemini());
                JsonObject gen = new JsonObject();
                gen.addProperty("maxOutputTokens", Math.max(maxTokens, 2048));
                gen.addProperty("temperature", temperature);
                body.add("generationConfig", gen);
                rb = HttpRequest.newBuilder(URI.create(geminiBase + model().replaceFirst("^models/", "") + ":generateContent")).header("x-goog-api-key", key);
            } else {
                body.addProperty("model", model());
                body.addProperty("max_tokens", maxTokens);
                body.addProperty("temperature", temperature);
                JsonArray arr = new JsonArray();
                if (anth) body.addProperty("system", system);
                else arr.add(msg("system", system));
                for (Msg m : msgs) arr.add(msg(m.role, m.text));
                body.add("messages", arr);
                body.add("tools", anth ? AiTools.anthropic() : AiTools.openAi());
                thinkingOff(body);
                rb = HttpRequest.newBuilder(URI.create(url()));
                if (anth) rb.header("x-api-key", key).header("anthropic-version", "2023-06-01");
                else if (!key.isEmpty()) rb.header("authorization", "Bearer " + key);
            }
            HttpRequest rq = rb.timeout(Duration.ofSeconds(timeout())).header("content-type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(body.toString())).build();
            return client().sendAsync(rq, HttpResponse.BodyHandlers.ofString()).thenCompose(r -> {
                if (r.statusCode() / 100 != 2) {
                    String b = r.body() == null ? "" : r.body();
                    if (askAgain(r.statusCode(), b)) return sendTools(system, msgs, maxTokens, temperature);
                    // "registry.ollama.ai/library/gemma3:4b does not support tools", "tools are not supported", ...
                    if (r.statusCode() == 400 && b.toLowerCase(Locale.ROOT).matches("(?s).*(tool|function).*")) {
                        HelperBuddy.LOG.info("[Helper Buddy] the AI model {} can't use tools, reading its answers as text: {}", model(), trim(b, 200));
                        return CompletableFuture.completedFuture(new AiTools.Reply("", List.of(), true));
                    }
                    failed(r.statusCode(), b);
                    return CompletableFuture.completedFuture((AiTools.Reply) null);
                }
                lastError = "";
                lastKind = "";
                try {
                    AiTools.Reply rep = gem ? AiTools.readGemini(r.body()) : anth ? AiTools.readAnthropic(r.body()) : AiTools.readOpenAi(r.body());
                    if (rep.calls().isEmpty() && (rep.text() == null || rep.text().replaceAll("(?s)<think>.*?</think>", "").isBlank())) {
                        HelperBuddy.LOG.warn("[Helper Buddy] the AI answered with nothing: {}", trim(r.body(), 300));
                        lastError = "empty answer";
                        lastKind = "empty";
                        return CompletableFuture.completedFuture((AiTools.Reply) null);
                    }
                    return CompletableFuture.completedFuture(rep);
                } catch (Exception e) {
                    HelperBuddy.LOG.warn("[Helper Buddy] AI reply could not be read: {}", trim(r.body(), 300));
                    lastError = "unreadable answer";
                    lastKind = "empty";
                    return CompletableFuture.completedFuture((AiTools.Reply) null);
                }
            }).exceptionally(e -> {
                failed(e);
                return null;
            });
        } catch (Exception e) {
            failed(e);
            return CompletableFuture.completedFuture(null);
        }
    }

    // ------------------------------------------------------------------ why a request failed, in words the player can act on

    /** Why the last request failed: offline, nomodel, timeout, badkey, quota, empty, other; empty after one that worked. */
    public static volatile String lastKind = "";

    /** Ollama models that refused reasoning_effort (no thinking switch): they are asked without it. */
    static final java.util.Set<String> NO_EFFORT = java.util.concurrent.ConcurrentHashMap.newKeySet();

    /** An installed Ollama model used when the default one is not downloaded (and no model is set). */
    static volatile String ollamaPick;

    /** Set when Ollama was found stopped and is being started. */
    static volatile boolean ollamaStarting;

    static boolean ollama() {
        return provider().equals("ollama");
    }

    /** For tests: the current model is asked without the thinking switch. */
    public static boolean thinkingSwitchRefused() {
        return NO_EFFORT.contains(who());
    }

    /** For tests: seconds a request may take. */
    public static int waitSeconds() {
        return timeout();
    }

    /** Settings changed: forget what was learnt about the old AI. */
    public static void reset() {
        NO_EFFORT.clear();
        ollamaPick = null;
        ollamaStarting = false;
        lastKind = "";
        lastError = "";
    }

    /**
     * Thinking models (qwen3.5, qwen3, deepseek-r1 ...) think before every answer in Ollama, which on an ordinary PC
     * alone takes longer than the wait (and eats the answer's tokens): ask them to answer at once.
     */
    static void thinkingOff(JsonObject body) {
        if (ollama() && !NO_EFFORT.contains(who())) body.addProperty("reasoning_effort", "none");
    }

    /** Seconds to wait. A local model is first loaded into the graphics card, which can take a minute. */
    static int timeout() {
        int t = Math.max(3, HBConfig.AI_TIMEOUT.get());
        return ollama() ? Math.max(t, 90) : t;
    }

    /** True when the same question should be sent again: the model has no thinking switch, or it is not downloaded but another is. */
    static boolean askAgain(int status, String body) {
        if (!ollama()) return false;
        String b = body == null ? "" : body.toLowerCase(Locale.ROOT);
        if (status == 400 && !NO_EFFORT.contains(who()) && (b.contains("think") || b.contains("reasoning"))) {
            HelperBuddy.LOG.info("[Helper Buddy] the Ollama model {} has no thinking switch, asking without it: {}", model(), trim(body, 200));
            NO_EFFORT.add(who());
            return true;
        }
        if (missingModel(status, b) && HBConfig.AI_MODEL.get().isBlank() && HBConfig.AI_URL.get().isBlank() && ollamaPick == null) {
            String pick = installedModel();
            if (pick != null) {
                HelperBuddy.LOG.info("[Helper Buddy] the Ollama model {} is not downloaded, using {} that is", model(), pick);
                ollamaPick = pick;
                return true;
            }
        }
        return false;
    }

    static boolean missingModel(int status, String lowerBody) {
        return lowerBody.contains("model") && lowerBody.contains("not found") || status == 404 && ollama() && lowerBody.contains("model");
    }

    /** A chat model this computer's Ollama has (null when none, or Ollama can't be asked). */
    static String installedModel() {
        try {
            List<String> have = com.helperbuddy.ai.Ollama.installedNow();
            // the models the mod recommends first, in its order, then any other chat model ("-instruct" ones are chat models in Ollama)
            for (String[] r : com.helperbuddy.ai.Ollama.RECOMMENDED)
                for (String m : have) if (m.equals(r[0]) || m.equals(r[0] + ":latest")) return m;
            for (String m : have) if (chatModel(m.replace("instruct", ""))) return m;
        } catch (Throwable ignored) {
        }
        return null;
    }

    static void failed(int status, String body) {
        String b = body == null ? "" : body;
        HelperBuddy.LOG.warn("[Helper Buddy] AI request failed ({}): {}", status, trim(b, 300));
        lastError = status + " " + trim(b, 200);
        String l = b.toLowerCase(Locale.ROOT);
        if (missingModel(status, l)) lastKind = "nomodel";
        else if (status == 401 || status == 403) lastKind = "badkey";
        else if (status == 429 || l.contains("quota") || l.contains("rate limit")) lastKind = "quota";
        else if (status == 408 || status == 504) lastKind = "timeout";
        else lastKind = "other";
    }

    static void failed(Throwable e) {
        Throwable c = e;
        while ((c instanceof java.util.concurrent.CompletionException || c instanceof java.util.concurrent.ExecutionException) && c.getCause() != null) c = c.getCause();
        HelperBuddy.LOG.warn("[Helper Buddy] AI request failed: {}", c.toString());
        lastError = String.valueOf(c.getMessage() == null ? c : c.getMessage());
        String l = c.toString().toLowerCase(Locale.ROOT);
        boolean offline = c instanceof java.net.http.HttpConnectTimeoutException || c instanceof java.net.ConnectException || c instanceof java.net.UnknownHostException
                || c instanceof java.nio.channels.UnresolvedAddressException || l.contains("connection refused") || l.contains("connectexception");
        if (offline) {
            lastKind = "offline";
            // the helpers think with Ollama but it is not running (it was installed by the mod, or switched to during play): start it
            if (ollama() && HBConfig.AI_URL.get().isBlank()) {
                try {
                    ollamaStarting = com.helperbuddy.ai.Ollama.wakeUp();
                } catch (Throwable ignored) {
                    ollamaStarting = false;
                }
            }
        } else if (c instanceof java.net.http.HttpTimeoutException || l.contains("timed out") || l.contains("timeout")) lastKind = "timeout";
        else lastKind = "other";
    }

    /** {Thai, English}: why the AI did not answer and what to do about it (no word of a key for Ollama, which needs none). */
    public static String[] failText() {
        String prov = AiDesign.providerLabel(), m = model();
        boolean ol = ollama();
        String err = trim(lastError == null ? "" : lastError, 90);
        String key = HBConfig.AI_KEY.get().trim();
        if (!key.isEmpty()) err = err.replace(key, "***");
        return switch (lastKind == null ? "" : lastKind) {
            case "offline" -> ol ? (ollamaStarting
                    ? new String[] {"Ollama ยังไม่ได้เปิดอยู่ ผมกำลังเปิดให้ รอสัก 10 วิแล้วสั่งใหม่", "Ollama was not running, so I'm starting it: give it 10 seconds and ask again"}
                    : new String[] {"Ollama ยังไม่ได้เปิดอยู่ (หรือที่อยู่ในช่อง URL ผิด) เปิดแอป Ollama หรือกด Local AI setup ในหน้า AI ของผู้ช่วย แล้วสั่งใหม่",
                            "Ollama is not running (or the URL box is wrong). Start the Ollama app, or press Local AI setup on the helper's AI page, then ask again"})
                    : new String[] {"ต่อ " + prov + " ไม่ได้ เช็กเน็ตแล้วลองใหม่", "I couldn't reach " + prov + ": check the internet and try again"};
            case "nomodel" -> ol
                    ? new String[] {"ใน Ollama ยังไม่มีรุ่น " + m + " พิมพ์ §eollama pull " + m + "§r ใน cmd (หรือโหลดในหน้า Local AI setup) แล้วสั่งใหม่",
                            "Ollama has no model " + m + " yet: run §eollama pull " + m + "§r in a terminal (or download it on the Local AI setup page), then ask again"}
                    : new String[] {prov + " ไม่มีรุ่นชื่อ " + m + " ลบชื่อในช่อง Model ให้ว่างเพื่อใช้ค่าเริ่มต้น", prov + " has no model called " + m + ": empty the Model box to use the default"};
            case "timeout" -> ol
                    ? new String[] {"Ollama ตอบไม่ทันใน " + timeout() + " วิ (ครั้งแรกมันต้องโหลดรุ่นเข้าการ์ดจอนาน ลองสั่งอีกที ถ้ายังช้าให้ใช้รุ่นเล็กลง เช่น qwen3:4b-instruct)",
                            "Ollama did not answer within " + timeout() + " s (the first time it has to load the model, which is slow). Ask again; if it stays slow use a smaller model such as qwen3:4b-instruct"}
                    : new String[] {prov + " ตอบไม่ทันใน " + timeout() + " วิ ลองใหม่ หรือเพิ่มเวลารอในหน้า Config", prov + " did not answer within " + timeout() + " s: try again, or wait longer (Config screen)"};
            case "badkey" -> ol
                    ? new String[] {"Ollama ไม่ยอมรับคำขอ (" + err + ")", "Ollama refused the request (" + err + ")"}
                    : new String[] {prov + " ไม่รับ API key นี้ เช็ก key ที่ Mods > Helper Buddy > Config > AI", prov + " refused the API key: check it in Mods > Helper Buddy > Config > AI"};
            case "quota" -> new String[] {prov + " บอกว่าใช้เกินโควตาแล้ว รอสักพักแล้วลองใหม่", prov + " says the quota is used up: wait a little and try again"};
            case "empty" -> new String[] {prov + " (" + m + ") ตอบกลับมาว่างเปล่า ลองใหม่ หรือเปลี่ยนรุ่น", prov + " (" + m + ") answered with nothing: try again, or pick another model"};
            default -> new String[] {"ถาม " + prov + " ไม่สำเร็จ (" + err + ") ดูรายละเอียดใน logs/latest.log", "Asking " + prov + " did not work (" + err + "), details in logs/latest.log"};
        };
    }

    /** Which provider, model and address answer now (a model that can't use tools is remembered by this). */
    public static String who() {
        return provider() + "|" + model() + "|" + HBConfig.AI_URL.get().trim();
    }

    /** Tests answer in place of a real AI here (there is no key on the build server); null in a real game. */
    public static volatile java.util.function.BiFunction<String, List<Msg>, CompletableFuture<String>> stub;

    /** Why the last request failed ("401 ...", "timed out"), empty after one that worked. For the setup screen. */
    public static volatile String lastError = "";

    public static String providerName() {
        return provider();
    }

    public static String modelName() {
        return model();
    }

    /** The models the configured provider offers for chatting, asked from the provider itself (empty when it can't be asked). */
    public static CompletableFuture<List<String>> listModels() {
        try {
            String prov = provider(), key = HBConfig.AI_KEY.get().trim();
            HttpRequest.Builder rb;
            if (prov.equals("gemini") && HBConfig.AI_URL.get().isBlank()) {
                rb = HttpRequest.newBuilder(URI.create(geminiBase.replaceAll("/+$", "") + "?pageSize=200")).header("x-goog-api-key", key);
            } else if (prov.equals("anthropic")) {
                rb = HttpRequest.newBuilder(URI.create(url().replaceFirst("/messages$", "/models") + "?limit=100")).header("x-api-key", key).header("anthropic-version", "2023-06-01");
            } else {
                rb = HttpRequest.newBuilder(URI.create(url().replaceFirst("/chat/completions$", "/models")));
                if (!key.isEmpty()) rb.header("authorization", "Bearer " + key);
            }
            return client().sendAsync(rb.timeout(Duration.ofSeconds(15)).GET().build(), HttpResponse.BodyHandlers.ofString()).thenApply(r -> {
                List<String> out = new java.util.ArrayList<>();
                if (r.statusCode() / 100 != 2) return out;
                try {
                    JsonObject o = JsonParser.parseString(r.body()).getAsJsonObject();
                    JsonArray arr = o.has("models") ? o.getAsJsonArray("models") : o.getAsJsonArray("data");
                    for (JsonElement e : arr) {
                        JsonObject m = e.getAsJsonObject();
                        String id = (m.has("id") ? m.get("id").getAsString() : m.get("name").getAsString()).replaceFirst("^models/", "");
                        if (m.has("supportedGenerationMethods") && !m.get("supportedGenerationMethods").toString().contains("generateContent")) continue;
                        // "-instruct" models are chat models in Ollama
                        if (chatModel(prov.equals("ollama") ? id.replace("instruct", "") : id) && !out.contains(id)) out.add(id);
                        if (out.size() >= 80) break;
                    }
                } catch (Exception ex) {
                    HelperBuddy.LOG.warn("[Helper Buddy] the list of models could not be read: {}", ex.toString());
                }
                return out;
            }).exceptionally(e -> new java.util.ArrayList<>());
        } catch (Exception e) {
            return CompletableFuture.completedFuture(new java.util.ArrayList<>());
        }
    }

    /** A model to talk with (not one for speech, pictures, embeddings ...). */
    static boolean chatModel(String id) {
        String s = id.toLowerCase(Locale.ROOT);
        return !s.matches(".*(tts|embed|image|imagen|veo|audio|realtime|transcri|whisper|dall-e|moderation|speech|rerank|guard|aqa|robotics|computer-use|live|lyria|sora|search-preview|instruct).*");
    }

    /** Gemini's own endpoint (base, model is appended); tests point it at a local fake server. */
    static String geminiBase = "https://generativelanguage.googleapis.com/v1beta/models/";

    /**
     * Gemini through its native API with the key in the x-goog-api-key header. Google's newer "AQ." keys (the only
     * kind AI Studio hands out now) are refused by its OpenAI-compatible endpoint, the old "AIza" keys work here too.
     */
    static CompletableFuture<String> sendGemini(String system, List<Msg> msgs, int maxTokens, double temperature) {
        try {
            JsonObject body = new JsonObject();
            body.add("systemInstruction", parts(system));
            JsonArray contents = new JsonArray();
            for (Msg m : msgs) {
                JsonObject c = parts(m.text);
                c.addProperty("role", m.role.equals("assistant") ? "model" : "user");
                contents.add(c);
            }
            body.add("contents", contents);
            JsonObject gen = new JsonObject();
            // thinking models count their thoughts in this budget: leave room so the answer is not cut off
            gen.addProperty("maxOutputTokens", Math.max(maxTokens, 2048));
            gen.addProperty("temperature", temperature);
            body.add("generationConfig", gen);
            String model = model().replaceFirst("^models/", "");
            HttpRequest rq = HttpRequest.newBuilder(URI.create(geminiBase + model + ":generateContent"))
                    .timeout(Duration.ofSeconds(Math.max(3, HBConfig.AI_TIMEOUT.get())))
                    .header("content-type", "application/json")
                    .header("x-goog-api-key", HBConfig.AI_KEY.get().trim())
                    .POST(HttpRequest.BodyPublishers.ofString(body.toString())).build();
            return client().sendAsync(rq, HttpResponse.BodyHandlers.ofString()).thenApply(r -> {
                if (r.statusCode() / 100 != 2) {
                    failed(r.statusCode(), r.body());
                    return (String) null;
                }
                lastError = "";
                lastKind = "";
                try {
                    JsonObject o = JsonParser.parseString(r.body()).getAsJsonObject();
                    StringBuilder sb = new StringBuilder();
                    JsonObject content = o.getAsJsonArray("candidates").get(0).getAsJsonObject().getAsJsonObject("content");
                    for (JsonElement p : content.getAsJsonArray("parts")) {
                        JsonObject po = p.getAsJsonObject();
                        if (po.has("thought") && po.get("thought").getAsBoolean()) continue;
                        if (po.has("text")) sb.append(po.get("text").getAsString());
                    }
                    return sb.length() == 0 ? null : sb.toString();
                } catch (Exception e) {
                    HelperBuddy.LOG.warn("[Helper Buddy] {}", "AI reply could not be read: " + trim(r.body(), 300));
                    return null;
                }
            }).exceptionally(e -> {
                failed(e);
                return null;
            });
        } catch (Exception e) {
            failed(e);
            return CompletableFuture.completedFuture(null);
        }
    }

    /** Speech can be written down: Gemini through its own endpoint (it hears audio). */
    public static boolean canHear() {
        return enabled() && provider().equals("gemini") && HBConfig.AI_URL.get().isBlank();
    }

    /** The request that asks Gemini to write down what is said in a WAV recording. */
    public static JsonObject heardRequest(byte[] wav) {
        JsonObject audio = new JsonObject();
        JsonObject inline = new JsonObject();
        inline.addProperty("mime_type", "audio/wav");
        inline.addProperty("data", java.util.Base64.getEncoder().encodeToString(wav));
        audio.add("inline_data", inline);
        JsonObject ask = new JsonObject();
        ask.addProperty("text", "This is a player of Minecraft talking to their helper (in any language, often Thai or English). Write down exactly what they say, "
                + "in the language they speak, in its own script (Thai in Thai script, Japanese in Japanese ...). Reply with only those words: no quotes, no notes, no translation. "
                + "If nobody speaks, reply with nothing.");
        JsonArray ps = new JsonArray();
        ps.add(audio);
        ps.add(ask);
        JsonObject c = new JsonObject();
        c.addProperty("role", "user");
        c.add("parts", ps);
        JsonArray contents = new JsonArray();
        contents.add(c);
        JsonObject body = new JsonObject();
        body.add("contents", contents);
        JsonObject gen = new JsonObject();
        gen.addProperty("maxOutputTokens", 2048);
        gen.addProperty("temperature", 0);
        body.add("generationConfig", gen);
        return body;
    }

    /** The words in Gemini's answer ("" when it heard nothing). */
    public static String heardText(String response) {
        JsonObject o = JsonParser.parseString(response).getAsJsonObject();
        StringBuilder sb = new StringBuilder();
        var cand = o.getAsJsonArray("candidates");
        if (cand == null || cand.isEmpty()) return "";
        JsonObject content = cand.get(0).getAsJsonObject().getAsJsonObject("content");
        if (content == null || !content.has("parts")) return "";
        for (JsonElement p : content.getAsJsonArray("parts")) {
            JsonObject po = p.getAsJsonObject();
            if (po.has("thought") && po.get("thought").getAsBoolean()) continue;
            if (po.has("text")) sb.append(po.get("text").getAsString());
        }
        return sb.toString().replaceAll("[\"“”]", "").replaceAll("\\s+", " ").trim();
    }

    /** What is said in a WAV recording, written down (null on failure, "" when nobody speaks). */
    public static CompletableFuture<String> transcribe(byte[] wav) {
        try {
            String model = model().replaceFirst("^models/", "");
            HttpRequest rq = HttpRequest.newBuilder(URI.create(geminiBase + model + ":generateContent"))
                    .timeout(Duration.ofSeconds(Math.max(10, HBConfig.AI_TIMEOUT.get())))
                    .header("content-type", "application/json")
                    .header("x-goog-api-key", HBConfig.AI_KEY.get().trim())
                    .POST(HttpRequest.BodyPublishers.ofString(heardRequest(wav).toString())).build();
            return client().sendAsync(rq, HttpResponse.BodyHandlers.ofString()).thenApply(r -> {
                if (r.statusCode() / 100 != 2) {
                    HelperBuddy.LOG.warn("[Helper Buddy] {}", "listening failed (" + r.statusCode() + "): " + trim(r.body(), 300));
                    return (String) null;
                }
                try {
                    return heardText(r.body());
                } catch (Exception e) {
                    HelperBuddy.LOG.warn("[Helper Buddy] {}", "what was heard could not be read: " + trim(r.body(), 300));
                    return null;
                }
            }).exceptionally(e -> {
                HelperBuddy.LOG.warn("[Helper Buddy] {}", "listening failed: " + e);
                return null;
            });
        } catch (Exception e) {
            HelperBuddy.LOG.warn("[Helper Buddy] {}", "listening could not start: " + e);
            return CompletableFuture.completedFuture(null);
        }
    }

    static JsonObject parts(String text) {
        JsonObject t = new JsonObject();
        t.addProperty("text", text);
        JsonArray a = new JsonArray();
        a.add(t);
        JsonObject o = new JsonObject();
        o.add("parts", a);
        return o;
    }

    static JsonObject msg(String role, String text) {
        JsonObject o = new JsonObject();
        o.addProperty("role", role);
        o.addProperty("content", text);
        return o;
    }

    static String parse(String body, boolean anth) {
        try {
            JsonObject o = JsonParser.parseString(body).getAsJsonObject();
            if (anth) {
                StringBuilder sb = new StringBuilder();
                for (JsonElement c : o.getAsJsonArray("content")) {
                    JsonObject co = c.getAsJsonObject();
                    if (co.has("text")) sb.append(co.get("text").getAsString());
                }
                return sb.toString();
            }
            JsonObject m = o.getAsJsonArray("choices").get(0).getAsJsonObject().getAsJsonObject("message");
            return m.get("content").getAsString();
        } catch (Exception e) {
            HelperBuddy.LOG.warn("[Helper Buddy] AI reply could not be read: {}", trim(body, 300));
            return null;
        }
    }

    /** Strips quotes, markdown and thinking tags; keeps it short and printable. */
    static String clean(String s) {
        if (s == null) return null;
        s = s.replaceAll("(?s)<think>.*?</think>", "").replace("**", "").replace("§", "").trim();
        if (s.startsWith("\"") && s.endsWith("\"") && s.length() > 1) s = s.substring(1, s.length() - 1).trim();
        s = s.replaceAll("\\s+", " ");
        if (s.isEmpty()) return null;
        return trim(s, 300);
    }

    /** The JSON object inside a reply (models like to wrap it in ``` fences or prose). */
    public static JsonObject jsonIn(String s) {
        if (s == null) return null;
        s = s.replaceAll("(?s)<think>.*?</think>", "");
        int a = s.indexOf('{'), b = s.lastIndexOf('}');
        if (a < 0 || b <= a) return null;
        try {
            return JsonParser.parseString(s.substring(a, b + 1)).getAsJsonObject();
        } catch (Exception e) {
            return null;
        }
    }

    static String trim(String s, int n) {
        return s == null ? "" : s.length() <= n ? s : s.substring(0, n);
    }
}
