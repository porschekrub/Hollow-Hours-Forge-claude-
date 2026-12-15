package com.helperbuddy.config;

import net.minecraftforge.common.ForgeConfigSpec;

/** config/helperbuddy-common.toml */
public final class HBConfig {
    public static final ForgeConfigSpec SPEC;
    /** Only for the game's own tests: run after Forge has read the settings file again (it would undo their settings). */
    public static volatile Runnable afterReload;

    public static final ForgeConfigSpec.IntValue SEARCH_RADIUS, MAX_HELPERS_PER_PLAYER, BUILD_SPEED_DEFAULT;
    public static final ForgeConfigSpec.IntValue HOUSE_COOLDOWN, BUSY_COOLDOWN, BUSY_HOUSES, BUSY_WINDOW;
    public static final ForgeConfigSpec.BooleanValue FREE_BUILD, GIVE_CONTRACT_ON_JOIN, ALLOW_PVP_FIGHT_BACK, TELEPORT_TO_OWNER, KEEP_BOOK;
    public static final ForgeConfigSpec.DoubleValue WORK_SPEED, DAMAGE_MULT;

    public static final ForgeConfigSpec.BooleanValue AI_ENABLED, AI_FOR_COMMANDS, AI_FOR_CHAT, AI_FOR_BUILDING;
    public static final ForgeConfigSpec.ConfigValue<String> STYLE, VOICE, VOICE_MODEL, VOICE_NAME, VOICE_PROVIDER, VOICE_KEY;
    public static final ForgeConfigSpec.BooleanValue THAI_VOICE_DOWNLOAD;
    public static final ForgeConfigSpec.BooleanValue TROLLING, MIX_ENGLISH, BANTER, MEMORY, KEEP_LOADED, EXPLORE, LISTEN;
    public static final ForgeConfigSpec.DoubleValue TROLL_CHANCE, VOICE_VOLUME;
    public static final ForgeConfigSpec.ConfigValue<String> AI_PROVIDER, AI_KEY, AI_MODEL, AI_URL;
    public static final ForgeConfigSpec.IntValue AI_TIMEOUT, AI_MAX_BUILD, AI_BUILDS_PER_DAY, AI_COMMANDS_PER_DAY;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("How the helper works").push("helper");
        SEARCH_RADIUS = b.comment("How far (blocks) the helper sees ores, trees, blocks and animals. 0 = no limit: everything loaded in the world around it",
                "(the server view distance); when nothing is left it walks on further (exploreFurther). A number (16-512) limits it").defineInRange("sightRadius", 0, 0, 512);
        MAX_HELPERS_PER_PLAYER = b.comment("How many helpers one player may own").defineInRange("maxHelpersPerPlayer", 8, 1, 64);
        WORK_SPEED = b.comment("Mining / chopping speed multiplier (1 = like a player with the same tool)").defineInRange("workSpeed", 1.25, 0.25, 10.0);
        DAMAGE_MULT = b.comment("Helper attack damage multiplier").defineInRange("damageMultiplier", 1.0, 0.1, 10.0);
        BUILD_SPEED_DEFAULT = b.comment("Default building speed: 0 = 5 blocks/s, 1 = 10 blocks/s, 2 = 20 blocks/s, 3 = 40 blocks/s").defineInRange("buildSpeed", 1, 0, 3);
        FREE_BUILD = b.comment("Houses are built without using blocks (a nether portal and items for crafting always need the real items)").define("freeBuild", true);
        GIVE_CONTRACT_ON_JOIN = b.comment("Give every player one helper contract the first time they join").define("contractOnFirstJoin", true);
        ALLOW_PVP_FIGHT_BACK = b.comment("Helpers also fight back against other players (only when the server allows PvP)").define("fightBackPlayers", true);
        TELEPORT_TO_OWNER = b.comment("A following helper teleports to its owner when it falls far behind or the owner changes dimension").define("teleportToOwner", true);
        KEEP_BOOK = b.comment("The command book stays with you when you die").define("keepCommandBookOnDeath", true);
        KEEP_LOADED = b.comment("A working helper keeps the chunks around it loaded, so it goes on working (and travelling) however far away you are",
                "(only while its owner is online)").define("keepChunksLoaded", true);
        EXPLORE = b.comment("When nothing is left within sightRadius, the helper walks on to look further away (no distance limit)").define("exploreFurther", true);
        b.pop();

        b.comment("Waiting time between houses (per player). In game: /helper cooldown <minutes> <busy minutes> (operators)").push("houseCooldown");
        HOUSE_COOLDOWN = b.comment("Minutes before the next house can be ordered (0 = no waiting)").defineInRange("minutes", 5, 0, 1440);
        BUSY_COOLDOWN = b.comment("Minutes to wait instead when a player builds a lot (see busyHouses)").defineInRange("busyMinutes", 10, 0, 1440);
        BUSY_HOUSES = b.comment("This many houses within busyWindowMinutes counts as building a lot").defineInRange("busyHouses", 3, 1, 100);
        BUSY_WINDOW = b.comment("The time (minutes) the houses of busyHouses are counted in").defineInRange("busyWindowMinutes", 30, 1, 1440);
        b.pop();

        b.comment("The helper's personality").push("personality");
        STYLE = b.comment("How helpers talk (each helper can be told otherwise in chat: \"be polite\" / \"be sassy\" / \"be rude\"):",
                "auto = it talks the way you do (polite when you are polite, cheeky when you are casual, rough when you swear at it),",
                "polite = always nice, sassy = cheeky, teases you a little, rude = rough, swears now and then").define("talkStyle", "auto");
        TROLLING = b.comment("Helpers sometimes play tricks: hide and jump out at you, sneak up looking spooky, nibble a cake, pinch a snack and give it back, beg for a treat, change clothes "
                + "(and sassy / rude ones with Hollow Hours may dig a hole and hide from a ghost). Each helper can also be told \"no pranks\". They never break your builds").define("trolling", true);
        TROLL_CHANCE = b.comment("How often a trick happens when it can (0 - 1)").defineInRange("trickChance", 0.1, 0.0, 1.0);
        MIX_ENGLISH = b.comment("Helpers speaking Thai mix in a few everyday English words now and then (ok, chill, no way ...), like people do").define("mixEnglish", true);
        BANTER = b.comment("Helpers near each other talk to each other now and then (a few lines, every half hour or so)").define("helpersTalk", true);
        MEMORY = b.comment("Helpers remember you across every world and server on this computer (config/helperbuddy-memory.json)").define("memory", true);
        b.pop();

        b.comment("The helper's voice").push("voice");
        VOICE = b.comment("Where the helper's voice comes from:",
                "mod = its own voice, made on your computer: free, no key, no internet (English voices are in the mod; the Thai voice is downloaded once, 108 MB),",
                "ai = a real voice from an AI service for its answers (see speechProvider; the rest, and anything the service can't do, in its own voice),",
                "cartoon = the AI voice played faster and higher, babble = cartoon babble sounds, off = no voice").define("voiceSource", "mod");
        VOICE_PROVIDER = b.comment("The AI service for the voice: same (the one in [ai], when it can speak), gemini, openai, openrouter, groq (English only), ollama (Mac only), custom ([ai] url)")
                .define("speechProvider", "same");
        VOICE_KEY = b.comment("API key for the voice service; empty = the [ai] key (keep this file private)").define("speechKey", "");
        VOICE_MODEL = b.comment("Speech model; empty = the service's default (Gemini: the newest one that works)").define("speechModelName", "");
        VOICE_NAME = b.comment("Voice of the service (Gemini: Puck, Kore, ...; OpenAI: marin, cedar, coral, ...); empty = one per helper").define("speechVoice", "");
        THAI_VOICE_DOWNLOAD = b.comment("The mod's own Thai voice (Meta MMS-TTS, licence CC-BY-NC 4.0) may be downloaded the first time a helper speaks Thai").define("thaiVoiceDownload", true);
        VOICE_VOLUME = b.comment("Voice loudness (also follows the game's Voice/Speech volume slider)").defineInRange("volume", 1.0, 0.0, 2.0);
        LISTEN = b.comment("Talking to helpers with your voice: hold the key (B, see Controls) and speak. Needs the Gemini AI ([ai] key):",
                "the recording is sent to Google to be written down, then the helper does what you said").define("listen", true);
        b.pop();

        b.comment("Optional real AI (understands any sentence, chats, designs custom buildings).",
                "Easier: set all of this in the game, on the AI page of the helper's menu (right-click your helper).",
                "Without it the built-in Thai/English brain is used. Providers: gemini (free key: aistudio.google.com), openai, anthropic, openrouter, groq, ollama, custom",
                "custom = any OpenAI-compatible endpoint (set url).").push("ai");
        AI_ENABLED = b.comment("Turn the AI on (needs a key, except for ollama)").define("enabled", false);
        AI_PROVIDER = b.define("provider", "gemini");
        AI_KEY = b.comment("API key (keep this file private)").define("apiKey", "");
        AI_MODEL = b.comment("Model name, empty = the provider's default").define("model", "");
        AI_URL = b.comment("Endpoint for ollama / custom (e.g. http://localhost:11434)").define("url", "");
        AI_TIMEOUT = b.comment("Seconds to wait for an answer").defineInRange("timeoutSeconds", 25, 3, 120);
        AI_FOR_COMMANDS = b.comment("Every typed order goes to the AI first (it can use every action the helper has); the built-in brain is the fallback").define("useForCommands", true);
        AI_FOR_CHAT = b.comment("Use the AI for small talk / questions").define("useForChat", true);
        AI_FOR_BUILDING = b.comment("Let the AI design things the helper has no blueprint for (\"build a dragon\")").define("useForBuilding", true);
        AI_MAX_BUILD = b.comment("Largest AI design (blocks per side)").defineInRange("maxBuildSize", 32, 8, 64);
        AI_BUILDS_PER_DAY = b.comment("How many AI designs each player may ask for in a day (0 = no limit; each one is a paid request with most AIs)").defineInRange("designsPerDay", 20, 0, 1000);
        AI_COMMANDS_PER_DAY = b.comment("How many orders and chats each player may send to the AI in a day (0 = no limit). After that the built-in brain answers until tomorrow")
                .defineInRange("commandsPerDay", 300, 0, 100000);
        b.pop();
        SPEC = b.build();
    }

    private HBConfig() {}

    public static boolean aiReady() {
        if (!AI_ENABLED.get()) return false;
        String p = AI_PROVIDER.get().trim().toLowerCase();
        return p.equals("ollama") || p.equals("custom") ? !AI_URL.get().isBlank() || p.equals("ollama") : !AI_KEY.get().isBlank();
    }
}
