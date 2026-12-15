package com.helperbuddy.talk;

import com.helperbuddy.HelperBuddy;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.helperbuddy.Helpers;
import com.helperbuddy.brain.Bag;
import com.helperbuddy.brain.BuildJob;
import com.helperbuddy.brain.HouseCooldown;
import com.helperbuddy.brain.Crafter;
import com.helperbuddy.brain.Fetch;
import com.helperbuddy.brain.Sources;
import com.helperbuddy.brain.Navigator;
import com.helperbuddy.brain.Plan;
import com.helperbuddy.brain.Tasks;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.entity.Mode;
import com.helperbuddy.entity.Settings;
import com.helperbuddy.gen.ExtraGen;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.gen.HouseGen;
import com.helperbuddy.item.CommandBookItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * What the player says to a helper: single orders, chains of orders ("... แล้ว ..." / "... then ..."), questions and
 * small talk. The built-in brain (Nlu) understands Thai and English; with a real AI configured, sentences it does not
 * understand are rewritten by the AI, chat gets AI answers and unknown buildings are designed by the AI.
 */
public final class Talk {
    private Talk() {}

    static final Map<UUID, String> LAST_ORDER = new HashMap<>();
    static final Map<UUID, UUID> LAST_HELPER = new HashMap<>();

    static boolean th(ServerPlayer p) {
        return Say.thai(p);
    }

    /** The language the AI answers in: what the player told it to speak, else the language they wrote in, whatever it is (English when unclear). */
    static String lang(ServerPlayer p, String text) {
        String s = Say.speak(p);
        if (s.equals("th")) return "Thai";
        if (s.equals("en")) return "English";
        if (!s.isEmpty()) return s;
        if (text != null && Nlu.looksThai(text)) return "Thai";
        return "the same language as the player's message (English if you can't tell)";
    }

    static void say(ServerPlayer p, HelperEntity h, String th, String en) {
        Say.to(p, h, th, en);
    }

    // ------------------------------------------------------------------ entry from chat / command / screen
    /** Picks which helper(s) the player is talking to ("ทุกคน ..." / "everyone ..." / "<name> ...", else the last or nearest). */
    public static void command(ServerPlayer p, String raw) {
        command(p, raw, 0);
    }

    /** attempt: how often helpers left far away (in chunks that are not loaded) have been called for this order. */
    static void command(ServerPlayer p, String raw, int attempt) {
        List<HelperEntity> mine = Helpers.owned(p);
        // helpers that are not in the game's memory (left far away): call them first when the order is for them
        com.helperbuddy.HelperIndex index = com.helperbuddy.HelperIndex.get(p.server);
        List<com.helperbuddy.HelperIndex.Entry> asleep = index.asleep(p.server, p.getUUID());
        if (!asleep.isEmpty()) {
            String low = Nlu.norm(raw);
            boolean everyone = low.matches("^(ทุกคน|ทุกตัว|all|everyone|everybody)\\b.*");
            List<com.helperbuddy.HelperIndex.Entry> wanted = new ArrayList<>();
            for (com.helperbuddy.HelperIndex.Entry e : asleep) {
                String n = Nlu.norm(e.name());
                if (mine.isEmpty() || everyone || !n.isEmpty() && low.startsWith(n)) wanted.add(e);
            }
            if (!wanted.isEmpty()) {
                if (attempt < 3) {
                    index.wake(p.server, wanted);
                    if (attempt == 0) p.sendSystemMessage(Component.literal(Say.t(p, "§7(กำลังเรียกผู้ช่วยที่อยู่ไกล...)", "§7(calling your helper from far away...)")));
                    java.util.UUID pid = p.getUUID();
                    net.minecraft.server.MinecraftServer server = p.server;
                    com.helperbuddy.HBEvents.later(attempt == 0 ? 25 : 40, () -> {
                        ServerPlayer again = server.getPlayerList().getPlayer(pid);
                        if (again != null) command(again, raw, attempt + 1);
                    });
                    return;
                }
                index.prune(p.server, wanted);
            }
        }
        if (mine.isEmpty()) {
            p.sendSystemMessage(Component.literal(Say.t(p, "§6[ผู้ช่วย]§r คุณยังไม่มีผู้ช่วยเลย ใช้ §eสัญญาจ้างผู้ช่วย§r คลิกที่พื้นเพื่อเรียกผู้ช่วยก่อนนะ",
                    "§6[Helper]§r You have no helper yet. Use a §eHelper Contract§r on the ground to call one")));
            return;
        }
        String text = raw.trim();
        String t = Nlu.norm(text);
        List<HelperEntity> targets = new ArrayList<>();
        java.util.regex.Matcher all = java.util.regex.Pattern.compile("^(ทุกคน|ทุกตัว|all|everyone|everybody)[\\s,:]*").matcher(t);
        if (all.find()) {
            targets.addAll(mine);
            text = text.replaceFirst("(?i)^\\s*(ทุกคน|ทุกตัว|all|everyone|everybody)[\\s,:]*", "");
        } else {
            for (HelperEntity h : mine) {
                String n = Nlu.norm(h.helperName());
                if (!n.isEmpty() && t.startsWith(n)) {
                    targets.add(h);
                    text = text.substring(Math.min(text.length(), h.helperName().length())).replaceFirst("^[\\s,:]+", "");
                    break;
                }
            }
        }
        if (targets.isEmpty()) {
            UUID last = LAST_HELPER.get(p.getUUID());
            for (HelperEntity h : mine) if (h.getUUID().equals(last)) targets.add(h);
            if (targets.isEmpty()) {
                mine.sort((a, b) -> Double.compare(score(p, a), score(p, b)));
                targets.add(mine.get(0));
            }
        }
        if (text.isBlank()) {
            help(p);
            return;
        }
        Nlu.Intent it = Nlu.parse(text);
        if (targets.size() > 1 && (it.k.equals("house") || it.k.equals("dig") || it.k.equals("name") || it.k.equals("aibuild"))) targets = List.of(targets.get(0));
        for (HelperEntity h : targets) handle(p, h, text);
    }

    static double score(ServerPlayer p, HelperEntity h) {
        if (h.level() != p.level()) return 1e9;
        return h.distanceTo(p);
    }

    /** Executes what the player said to one helper. */
    public static void handle(ServerPlayer p, HelperEntity h, String raw) {
        handle(p, h, raw, true);
    }

    /** `typed` = the player wrote it (echoed, language noted); false for menu buttons. */
    public static void handle(ServerPlayer p, HelperEntity h, String raw, boolean typed) {
        String text = raw.trim();
        if (text.isEmpty()) return;
        LAST_HELPER.put(p.getUUID(), h.getUUID());
        if (typed) {
            p.sendSystemMessage(Component.literal("§7[" + Say.t(p, "คุณ", "You") + " → " + h.helperName() + "]§f " + text));
        }
        if (!h.isOwner(p)) {
            say(p, h, "ผมเป็นผู้ช่วยของ " + h.ownerName() + " นะครับ", "I'm " + h.ownerName() + "'s helper");
            return;
        }
        // an order gets it out of its hiding hole (and it is not bored any more)
        h.brain().antics().onOrder();
        if (h.brain().antics().hiding()) h.brain().antics().endHide();
        Voice.replying(p);
        // with a real AI set up, it reads every typed sentence first (orders, chat, questions); the built-in brain is the
        // fallback when the AI can't be reached. Menu buttons stay on the built-in brain (instant, exact).
        if (typed) Persona.observe(p, text);
        boolean ai = typed && AiBridge.enabled() && HBConfig.AI_FOR_COMMANDS.get() && !instant(text);
        // what it feels: kind words cheer it up, insults hurt (the AI says it in its own words, the built-in brain here)
        MoodCore.Heard heard = MoodCore.hear(text);
        boolean answered = typed && h.brain().pranks().hear(p, heard, !ai);
        Nlu.Intent kind = Nlu.parse(text);
        if (!h.brain().pranks().order(p, kind.k, text, heard)) return;
        if (ai) {
            aiUnderstand(p, h, text, true);
            return;
        }
        // just kind words (it has already answered them)
        if (answered && (kind.k.equals("thanks") || kind.k.equals("hello") || kind.k.equals("unknown"))) return;
        local(p, h, text, true);
    }

    /** Its character: "random", a trait id, or "?" (which one is it). */
    static void cmdTrait(ServerPlayer p, HelperEntity h, @Nullable String what) {
        com.helperbuddy.entity.Feelings f = h.feelings();
        if (what == null || what.equals("?")) {
            say(p, h, "ผมนิสัย" + f.trait().th + " ตอนนี้" + f.feel().th + " (เปลี่ยนได้ เช่น \"นิสัยขี้อ้อน\" หรือ \"นิสัยสุ่ม\")",
                    "I'm " + f.trait().en + ", feeling " + f.feel().en + " right now (you can change it: \"personality clingy\" or \"personality random\")");
            return;
        }
        MoodCore.Trait t = what.equals("random") ? MoodCore.Trait.random(Persona.R) : MoodCore.Trait.of(what);
        if (t == null) return;
        f.trait = t;
        f.chosen = !what.equals("random");
        // a new character settles in slowly: the mood moves halfway toward its usual self
        f.mood = (f.mood + t.base) / 2;
        String[] l = switch (t) {
            case CHEERFUL -> new String[] {"เย้! ต่อไปนี้ผมจะร่าเริงสุดๆ", "Yay! Sunshine mode on!"};
            case LAZY -> new String[] {"ได้... หาวว ขอนอนก่อนนะ", "Okay... *yawn*... can I nap first?"};
            case GRUMPY -> new String[] {"เหอะ ก็ได้ ขี้บ่นก็ขี้บ่น", "Hmph. Fine. Grumpy it is."};
            case PLAYFUL -> new String[] {"อิอิ ระวังตัวไว้ให้ดีนะ", "Hehe, better watch your back."};
            case SHY -> new String[] {"อ...อืม ได้ครับ", "O-okay..."};
            case CLINGY -> new String[] {"ต่อไปนี้จะติดคุณแจเลย ห้ามทิ้งกันนะ", "I'm sticking to you now. Don't you dare leave me!"};
        };
        say(p, h, l[0] + (what.equals("random") ? " (สุ่มได้นิสัย" + t.th + ")" : ""), l[1] + (what.equals("random") ? " (rolled: " + t.en + ")" : ""));
    }

    /** "How are you feeling?": its mood in its own words. */
    static boolean feelingAnswer(ServerPlayer p, HelperEntity h, String text) {
        if (!MoodCore.hear(text).asksFeeling()) return false;
        com.helperbuddy.entity.Feelings f = h.feelings();
        String[] l = MoodCore.feelingLine(f.feel(), f.trait(), f.bond, Persona.R);
        say(p, h, l[0], l[1]);
        return true;
    }

    static net.minecraft.nbt.CompoundTag plantSpec(Nlu.Intent it) {
        net.minecraft.nbt.CompoundTag s = com.helperbuddy.brain.Wreck.plant(it.item, it.n);
        if (it.full) s.putBoolean("grow", true);
        return s;
    }

    /** "birch" for minecraft:birch_sapling (the words the parser knows), "" for any. */
    static String treeWord(@Nullable String sapling) {
        if (sapling == null) return "";
        return sapling.replace("minecraft:", "").replace("_sapling", "").replace("_propagule", "").replace('_', ' ');
    }

    /** The built-in Thai/English brain. */
    static void local(ServerPlayer p, HelperEntity h, String text, boolean allowAi) {
        if (feelingAnswer(p, h, text)) return;
        // questions first (knowledge / small talk)
        if (Nlu.isQuestion(text)) {
            String kb = SmallTalk.reply(Nlu.norm(text), ctx(h, p), th(p));
            if (kb != null) {
                Say.raw(p, h, Persona.of(h) == Persona.Style.POLITE ? kb : (th(p) ? Persona.th(Persona.of(h), kb, Persona.R) : Persona.en(Persona.of(h), kb, Persona.R)));
                return;
            }
        }
        Nlu.Intent first = Nlu.parse(text);
        if (first.k.equals("repeat")) {
            String prev = LAST_ORDER.get(h.getUUID());
            if (prev == null) {
                say(p, h, "ยังไม่มีงานก่อนหน้าให้ทำซ้ำเลยครับ สั่งงานใหม่ได้เลย", "There's no earlier order to repeat yet");
                return;
            }
            say(p, h, "ได้ครับ ทำซ้ำ: \"" + prev + "\"", "Sure, again: \"" + prev + "\"");
            handle(p, h, prev);
            return;
        }
        if (!NOT_ORDERS.contains(first.k) && !first.k.equals("unknown")) LAST_ORDER.put(h.getUUID(), text);
        if (tryPlan(p, h, text)) return;
        single(p, h, first, text, allowAi);
    }

    static final List<String> NOT_ORDERS = List.of("help", "status", "level", "hello", "thanks", "hungry", "book", "name", "repeat", "cancel", "resume",
            "locate", "remember", "recall", "forget", "persona", "chatty", "lang", "whatis", "around", "mods", "speed", "outfit", "trait", "pranks", "sulk");
    /** answered or done on the spot, also in the middle of a chain of orders */
    static final List<String> QUERY = List.of("help", "status", "level", "hello", "thanks", "hungry", "book", "name", "remember", "recall", "forget", "persona", "chatty", "lang", "whatis",
            "around", "mods", "speed", "outfit", "fightback", "trait", "pranks", "sulk");
    static final List<String> PLAN_ONLY = List.of("goto", "wait", "deposit", "eat", "cook", "guard");

    static SmallTalk.Ctx ctx(HelperEntity h, ServerPlayer p) {
        long dt = h.level().getDayTime();
        double hour = ((dt / 1000.0 + 6) % 24 + 24) % 24;
        return new SmallTalk.Ctx(h.helperName(), (int) Math.ceil(h.shownHp()), h.maxHp(), h.helperLevel(), h.mode().label(th(p)), hour, dt / 24000L);
    }

    // ------------------------------------------------------------------ one order
    static void single(ServerPlayer p, HelperEntity h, Nlu.Intent it, String text, boolean allowAi) {
        boolean th = th(p);
        switch (it.k) {
            case "gather" -> {
                // only in another dimension (soul sand from the Overworld)? then the trip there is part of the job
                Fetch.Result far = Fetch.gather(h, it.ids, it.block == null ? "บล็อก" : it.block.th(), it.block == null ? "blocks" : it.block.en(), null, false, th);
                if (!far.ok()) say(p, h, far.th(), far.en());
                else if (!far.steps().isEmpty()) h.brain().plan().start(far.steps());
                else cmdGather(p, h, it);
            }
            case "get" -> cmdGet(p, h, it.item, it.n, it.full);
            case "slay" -> run(p, h, Fetch.slay(h, it.mobs, it.n));
            case "pickup" -> {
                say(p, h, "ได้ครับ จะเก็บของที่ตกอยู่แถวนี้ให้", "Sure, I'll pick up what's lying around here");
                h.brain().tasks().start(Tasks.pickup(false));
            }
            case "recover" -> cmdRecover(p, h);
            case "speed" -> cmdSpeed(p, h, it.text);
            case "outfit" -> cmdOutfit(p, h, it.text);
            case "findFood" -> cmdFood(p, h, it);
            case "help" -> help(p);
            case "come" -> cmdCome(p, h);
            case "rescue" -> {
                cmdCome(p, h);
                cmdFight(p, h, true);
            }
            case "follow" -> cmdStop(p, h, Mode.FOLLOW, false);
            case "stay" -> cmdStop(p, h, Mode.STAY, false);
            case "mine" -> {
                Fetch.Result far = Fetch.mine(h, it.ores, null, false);
                if (!far.ok()) say(p, h, far.th(), far.en());
                else if (!far.steps().isEmpty()) h.brain().plan().start(far.steps());
                else cmdMine(p, h, it);
            }
            case "chop" -> cmdWork(p, h, Mode.CHOP);
            case "dig" -> cmdDig(p, h, it);
            case "house" -> cmdHouse(p, h, it, text);
            case "aibuild" -> aiBuild(p, h, it.text != null ? it.text : text);
            case "fight" -> cmdFight(p, h, it.on);
            case "attack" -> cmdAttack(p, h, it.mobs);
            case "fightback" -> {
                h.settings.set("fightBack", it.on);
                say(p, h, it.on ? "โอเค ถ้ามีใครตีผม ผมจะสู้กลับ" : "โอเค ผมจะไม่สู้กลับแล้ว (แต่ยังหลบได้นะ)",
                        it.on ? "OK, if anything hits me I'll fight back" : "OK, I won't fight back anymore");
            }
            case "level" -> say(p, h, levelText(h, true), levelText(h, false));
            case "status" -> status(p, h);
            case "give" -> cmdGive(p, h, it);
            case "resume" -> {
                if (!cmdResume(p, h)) say(p, h, "ไม่มีงานค้างไว้เลยครับ สั่งงานใหม่ได้เลย (พิมพ์ \"ช่วย\" เพื่อดูคำสั่ง)", "Nothing to resume. Give me a new order (type \"help\")");
            }
            case "cancel" -> cmdCancel(p, h);
            case "name" -> {
                String old = h.helperName();
                h.setHelperName(it.name);
                say(p, h, "จากนี้ไปเรียกผมว่า §e" + h.helperName() + "§r นะครับ (ชื่อเดิม " + old + ")", "From now on call me §e" + h.helperName() + "§r (was " + old + ")");
            }
            case "book" -> {
                if (!CommandBookItem.give(p)) say(p, h, "กระเป๋าคุณเต็มอยู่ ทำที่ว่างก่อนนะ", "Your inventory is full");
                else say(p, h, "นี่ครับ หนังสือสั่งงาน ใช้สั่งผมได้จากทุกที่", "Here's the command book: order me from anywhere");
            }
            case "hungry" -> {
                if (h.isKO()) say(p, h, "§cผมสลบอยู่ หิวมาก...§r ส่งอาหารมาให้หน่อยนะ", "§cI'm knocked out and starving...§r Please feed me");
                else if (h.getHealth() < h.getMaxHealth() - 0.5f)
                    say(p, h, "เลือดผม " + (int) Math.ceil(h.shownHp()) + "/" + h.maxHp() + " ถ้าได้กินอะไรหน่อยจะดีมาก (หรือสั่ง \"หาอาหาร\" ให้ผมหาเอง)",
                            "My health is " + (int) Math.ceil(h.shownHp()) + "/" + h.maxHp() + ". Some food would help (or tell me \"find food\")");
                else say(p, h, "ยังอิ่มอยู่ครับ เลือดเต็มแล้ว", "I'm full, health is at max");
            }
            case "hello" -> say(p, h, "สวัสดีครับ! ตอนนี้ผมกำลัง" + h.mode().label(true) + " เลือด " + (int) Math.ceil(h.shownHp()) + "/" + h.maxHp() + " (เลเวล " + h.helperLevel() + ") มีอะไรให้ช่วยไหม?",
                    "Hi! I'm " + h.mode().label(false) + " right now, health " + (int) Math.ceil(h.shownHp()) + "/" + h.maxHp() + " (level " + h.helperLevel() + "). What can I do for you?");
            case "thanks" -> {
                String[] a = {"ยินดีครับ!", "เพื่อคุณ ผมทำได้ทุกอย่าง!", "ขอบคุณที่ชมครับ อิอิ", "งานสบายมากครับ!"};
                String[] b = {"You're welcome!", "Anything for you!", "Thanks, that means a lot!", "Easy work!"};
                int i = h.getRandom().nextInt(a.length);
                say(p, h, a[i], b[i]);
                h.act("cheer");
            }
            case "craft" -> {
                int n = it.n == null ? 1 : it.n;
                Item item = BuiltInRegistries.ITEM.get(HelperBuddy.rl(it.item));
                String name = new ItemStack(item).getHoverName().getString();
                // what it is made of is fetched first when the bag does not have it (ore, wood, drops ...)
                List<Plan.Step> pre = Fetch.craft(p, h, item, n);
                if (pre != null && !pre.isEmpty()) {
                    pre.add(Plan.task(Tasks.craft(it.item, n), "คราฟต์ " + name + (n > 1 ? " " + n + " ชิ้น" : "") + " แล้วเอามาให้คุณ", "craft " + (n > 1 ? n + " " : "") + name + " and bring it to you"));
                    h.brain().plan().start(pre);
                    return;
                }
                say(p, h, "ได้ครับ จะคราฟต์ §e" + name + "§r " + n + " ชิ้นให้", "Sure, crafting §e" + n + " " + name);
                h.brain().tasks().start(Tasks.craft(it.item, n));
            }
            case "smelt" -> {
                say(p, h, "ได้ครับ จะถลุงของในกระเป๋าให้ (ต้องมีเชื้อเพลิงด้วยนะ)", "Sure, I'll smelt what's in my bag (I need fuel too)");
                h.brain().tasks().start(Tasks.smelt(it.text, it.n));
            }
            case "fetch" -> h.brain().tasks().start(Tasks.fetch(it.text, it.n));
            case "breed" -> {
                say(p, h, "ได้ครับ จะให้อาหารสัตว์ให้มันออกลูก", "Sure, I'll feed the animals so they breed");
                h.brain().tasks().start(Tasks.breed(it.animal == null ? null : it.animal[0]));
            }
            case "shear" -> {
                say(p, h, "ได้ครับ จะตัดขนแกะแถวนี้ให้", "Sure, shearing the sheep around here");
                h.brain().tasks().start(Tasks.spec("shear"));
            }
            case "torch" -> {
                say(p, h, "ได้ครับ จะปักคบเพลิงตรงที่มืดๆ แถวนี้ให้", "Sure, I'll put torches in the dark spots around here");
                h.brain().tasks().start(Tasks.spec("torch"));
            }
            case "planttree" -> {
                int n = it.n == null ? 5 : it.n;
                String sap = it.item;
                boolean have = sap == null ? Bag.count(h, st -> st.is(net.minecraft.tags.ItemTags.SAPLINGS)) > 0 : Bag.count(h, BuiltInRegistries.ITEM.get(HelperBuddy.rl(sap))) > 0;
                if (!have) {
                    // no saplings: it gets them first (from trees nearby), then plants
                    say(p, h, "ผมยังไม่มีต้นกล้า เดี๋ยวไปหามาก่อนแล้วปลูกให้นะ", "I have no saplings yet, I'll get some first and then plant them");
                    tryPlanForced(p, h, "get " + n + " " + (sap == null ? "minecraft:oak_sapling" : sap) + " then plant " + n + " " + treeWord(sap) + " trees" + (it.full ? " grow them" : ""));
                    return;
                }
                say(p, h, "ได้ครับ จะปลูกต้นไม้ " + n + " ต้นแถวนี้", "Sure, planting " + n + " trees around here");
                if (h.distanceTo(p) > 8 && h.level() == p.level()) h.brain().mover().bringTo(p);
                h.brain().tasks().start(plantSpec(it));
            }
            case "wreck" -> {
                say(p, h, it.home ? "ได้ครับ จะรื้อที่ผมเพิ่งสร้างออก" : "ได้ครับ จะรื้อสิ่งก่อสร้างนี้ออก", it.home ? "Sure, I'll tear down what I built" : "Sure, I'll tear this building down");
                h.brain().tasks().start(com.helperbuddy.brain.Wreck.wreck(p, it.home));
            }
            case "breakblocks" -> {
                if (it.item != null && !BuiltInRegistries.BLOCK.containsKey(HelperBuddy.rl(it.item))) {
                    say(p, h, itemName(it.item) + " ไม่ใช่บล็อกที่วางอยู่ในโลกนะ บอกชื่อบล็อกที่จะให้ทุบอีกที", itemName(it.item) + " isn't a block in the world. Tell me which block to break");
                    return;
                }
                if (it.pos != null && (long) (Math.abs(it.pos[3] - it.pos[0]) + 1) * (Math.abs(it.pos[4] - it.pos[1]) + 1) * (Math.abs(it.pos[5] - it.pos[2]) + 1) > com.helperbuddy.brain.Wreck.MAX_BLOCKS) {
                    say(p, h, "พื้นที่นั้นใหญ่เกินไป (ทุบได้ทีละไม่เกิน " + com.helperbuddy.brain.Wreck.MAX_BLOCKS + " บล็อก) ลองแบ่งเป็นส่วนๆ นะ",
                            "That area is too big (at most " + com.helperbuddy.brain.Wreck.MAX_BLOCKS + " blocks at a time). Try it in parts");
                    return;
                }
                say(p, h, "ได้ครับ จะทุบให้", "Sure, breaking them");
                if (it.pos == null && it.item != null && h.distanceTo(p) > 8 && h.level() == p.level()) h.brain().mover().bringTo(p);
                h.brain().tasks().start(com.helperbuddy.brain.Wreck.breakBlocks(p, it.item, it.n, it.pos));
            }
            case "flatten" -> {
                say(p, h, "ได้ครับ จะปรับพื้นที่รอบๆ ตรงนี้ให้เรียบ", "Sure, flattening the ground around here");
                if (h.distanceTo(p) > 8 && h.level() == p.level()) h.brain().mover().bringTo(p);
                h.brain().tasks().start(Tasks.spec("flatten"));
            }
            case "farm" -> {
                h.brain().leaveJob();
                h.setHome(p.level() == h.level() && p.distanceTo(h) < 24 ? p.blockPosition() : h.blockPosition());
                h.setMode(Mode.FARM);
                say(p, h, "§aทำฟาร์มแล้วนะ!§r ผมจะเก็บเกี่ยวพืชที่สุก ปลูกคืน หว่านเมล็ดบนแปลงว่าง" + (Bag.hasKind(h, Bag.Kind.HOE) ? " และไถดินข้างน้ำทำแปลงใหม่" : " (ให้§eจอบ§rผมด้วย จะไถแปลงใหม่ให้)"),
                        "§aFarming now!§r I'll harvest ripe crops, replant and sow empty farmland" + (Bag.hasKind(h, Bag.Kind.HOE) ? " and till new fields next to water" : " (give me a §ehoe§r for new fields)"));
            }
            case "goto", "wait", "deposit", "eat", "cook", "guard" -> tryPlanForced(p, h, text);
            case "locate" -> cmdLocate(p, h, it);
            case "remember" -> {
                if (it.text == null || it.text.isBlank()) say(p, h, "จะให้จำอะไรล่ะ? พิมพ์ \"จำไว้ว่า ...\"", "Remember what? Say \"remember that ...\"");
                else {
                    Memory.remember(p, it.text);
                    say(p, h, "จำไว้แล้วครับ: §e" + it.text + "§r (จำได้ทุกโลก ทุกเซิร์ฟเวอร์ในเครื่องนี้)", "Got it, I'll remember: §e" + it.text + "§r (in every world on this computer)");
                }
            }
            case "recall" -> Say.raw(p, h, Memory.summary(p, th));
            case "forget" -> {
                int n = Memory.forget(p, it.text);
                if (it.all) say(p, h, "ลืมหมดแล้วครับ เหมือนเพิ่งเจอกันครั้งแรก", "Forgotten. It's like we just met");
                else say(p, h, n > 0 ? "ลืมเรื่อง \"" + it.text + "\" แล้วครับ (" + n + " เรื่อง)" : "ผมไม่ได้จำเรื่อง \"" + it.text + "\" ไว้เลย",
                        n > 0 ? "Forgot " + n + " thing(s) about \"" + it.text + "\"" : "I didn't remember anything about \"" + it.text + "\"");
            }
            case "lang" -> {
                Say.setSpeak(p, it.text);
                if (it.text.equals("th")) say(p, h, "ได้เลย ต่อจากนี้ผมจะพูดภาษาไทยนะครับ", "ได้เลย ต่อจากนี้ผมจะพูดภาษาไทยนะครับ");
                else if (it.text.equals("en")) say(p, h, "OK, from now on I'll speak English", "OK, from now on I'll speak English");
                else if (it.text.isEmpty()) say(p, h, "โอเค ผมจะพูดตามภาษาของเกมนะครับ", "OK, I'll speak the language your game is set to");
                else say(p, h, "OK, from now on I'll talk to you in " + it.text + (AiBridge.enabled() ? " (my built-in messages stay in English)" : " when the AI is on (my built-in messages are English)"),
                        "OK, from now on I'll talk to you in " + it.text + (AiBridge.enabled() ? " (my built-in messages stay in English)" : " when the AI is on (my built-in messages are English)"));
            }
            case "chatty" -> {
                h.settings.set("chatty", it.on);
                if (it.on) say(p, h, "ได้ครับ คุยเล่นได้เหมือนเดิมแล้วนะ", "Alright, small talk is back on");
                else say(p, h, "ได้ครับ ต่อไปนี้ผมจะพูดเท่าที่จำเป็น", "Got it. I'll only say what's needed from now on");
            }
            case "trait" -> cmdTrait(p, h, it.text);
            case "pranks" -> {
                h.feelings().pranks = it.on;
                if (!it.on) h.brain().pranks().cancel(true);
                say(p, h, it.on ? "เย้! เตรียมตัวโดนแกล้งได้เลย อิอิ" : "โอเค ไม่แกล้งแล้วก็ได้... (เสียดาย)", it.on ? "Yes! Watch your back, hehe" : "Okay, no more pranks... (boo)");
            }
            case "sulk" -> {
                int n = it.n == null ? 2 : Math.max(0, Math.min(3, it.n));
                h.feelings().sulk = n;
                if (n == 0) h.feelings().mood = Math.max(h.feelings().mood, 0);
                say(p, h, n == 0 ? "ได้ครับ ต่อไปนี้ไม่งอนแล้ว สั่งอะไรก็ทำ" : "ได้ครับ ต่อไปนี้" + MoodCore.SULK_NAMES[n][0] + "นะ",
                        n == 0 ? "Okay, no more sulking. Whatever you say goes" : "Okay, from now on I " + MoodCore.SULK_NAMES[n][1]);
            }
            case "persona" -> {
                h.setPersona(it.text);
                if ("auto".equals(it.text)) {
                    say(p, h, "ได้ครับ ต่อไปนี้ผมจะพูดตามสไตล์ของคุณเลย", "Sure, from now on I'll talk the way you do");
                    return;
                }
                switch (Persona.of(h)) {
                    case POLITE -> say(p, h, "ได้ครับ ต่อจากนี้ผมจะพูดสุภาพนะครับ", "Of course, I'll be polite from now on");
                    case SASSY -> say(p, h, "เข้าทางข้าเลย! เตรียมโดนแซวได้", "Oh, you're gonna regret this. Sassy mode on");
                    case RUDE -> say(p, h, "ได้เลย ต่อไปนี้กูพูดตรงๆ ไม่ต้องมาเสียใจทีหลังนะมึง", "Fine. Gloves off, you asked for it");
                }
            }
            case "whatis" -> Say.raw(p, h, Knowledge.whatIs(p, h, th));
            case "around" -> Say.raw(p, h, Knowledge.around(p, h, th));
            case "fish" -> {
                say(p, h, "ได้ครับ ไปตกปลาให้" + (it.n != null ? " " + it.n + " ตัว" : "") + " (หาน้ำใกล้ๆ เอง)", "Sure, going fishing" + (it.n != null ? " for " + it.n + " fish" : "") + " (I'll find water nearby)");
                h.brain().tasks().start(Tasks.fish(it.n));
            }
            case "trade" -> {
                String want = it.item == null ? "minecraft:emerald" : it.item;
                String wn = itemName(want);
                if (it.text != null) say(p, h, "ได้ครับ จะเอา " + itemName(it.text) + " ไปขายชาวบ้านแลกมรกต", "Sure, I'll sell " + itemName(it.text) + " to the villagers for emeralds");
                else say(p, h, "ได้ครับ จะไปแลก " + wn + " กับชาวบ้านแถวนี้ (ใช้ของในกระเป๋าผมจ่าย)", "Sure, I'll trade with the villagers around here for " + wn + " (paying with what's in my bag)");
                h.brain().tasks().start(Tasks.trade(want, it.text, it.n));
            }
            case "enchant" -> {
                say(p, h, "ได้ครับ จะไปร่ายมนตร์ที่โต๊ะร่ายมนตร์ให้ (ใช้ลาพิสในกระเป๋าผม กับเลเวลของคุณ)", "Sure, I'll enchant it at the enchanting table (my lapis, your levels)");
                h.brain().tasks().start(Tasks.enchant(it.item, it.text));
            }
            case "brew" -> {
                if (it.text == null) {
                    say(p, h, "จะเอายาอะไรล่ะ? เช่น ยาวิ่งเร็ว ยาเพิ่มเลือด ยาพลัง ยากันไฟ ยามองกลางคืน ยาหายใจใต้น้ำ ยาล่องหน ยากระโดดสูง ยาตกช้า ยาฟื้นฟู (เติม \"นานขึ้น\" \"แรงขึ้น\" หรือ \"แบบปา\" ได้)",
                            "Which potion? e.g. swiftness, healing, strength, fire resistance, night vision, water breathing, invisibility, leaping, slow falling, regeneration (add \"long\", \"strong\" or \"splash\")");
                    return;
                }
                String id = "minecraft:" + (it.name == null ? "" : it.name) + it.text;
                if (com.helperbuddy.compat.Compat.potion(net.minecraft.world.item.Items.POTION, id).isEmpty()) id = "minecraft:" + it.text;
                ItemStack goal = com.helperbuddy.compat.Compat.potion(it.item == null ? net.minecraft.world.item.Items.POTION : BuiltInRegistries.ITEM.get(HelperBuddy.rl(it.item)), id);
                say(p, h, "ได้ครับ จะไปต้ม " + goal.getHoverName().getString() + " ที่แท่นต้มยาให้", "Sure, I'll brew " + goal.getHoverName().getString() + " at the brewing stand");
                h.brain().tasks().start(Tasks.brew(id, it.item, it.n));
            }
            case "machine" -> {
                BlockPos at = null;
                String words = it.text == null ? "" : it.text;
                if (Nlu.has(words, "นี้", "นั้น", "this", "that") || words.replaceAll("เครื่อง|machine|the|\\s", "").isEmpty()) {
                    var hit = Knowledge.looked(p);
                    if (hit instanceof net.minecraft.world.phys.BlockHitResult bh && hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK) at = bh.getBlockPos();
                    words = "";
                }
                if (it.on) say(p, h, "ได้ครับ จะเอา" + (it.item != null ? " " + itemName(it.item) : "ของ") + " ไปใส่เครื่องแล้วรอเก็บของที่ได้ให้", "Sure, I'll load the machine" + (it.item != null ? " with " + itemName(it.item) : "") + " and collect what it makes");
                else say(p, h, "ได้ครับ จะไปเก็บของออกจากเครื่องให้", "Sure, I'll collect what's in the machine");
                h.brain().tasks().start(Tasks.machine(it.item, it.n, words, at, it.on ? "run" : "collect"));
            }
            case "boss" -> {
                h.brain().combat().startBoss();
                boolean bow = Bag.has(h, s -> s.getItem() instanceof net.minecraft.world.item.BowItem) && Bag.has(h, s -> s.getItem() instanceof net.minecraft.world.item.ArrowItem);
                h.setMode(Mode.FOLLOW);
                say(p, h, bow ? "ลุย! ผมจะยิงคริสตัลก่อน แล้วค่อยจัดการบอส (ตามคุณไปนะ)" : "ลุย! แต่ผมไม่มีธนูกับลูกธนู ยิงคริสตัลไม่ได้ จะฟันตอนบอสลงมาใกล้ๆ นะ (ส่งธนูกับลูกธนูมาจะดีกว่า)",
                        bow ? "Let's go! I'll shoot the crystals first, then the boss (I'm following you)" : "Let's go! But I have no bow and arrows, so no crystals: I'll hit the boss when it comes down (a bow would help)");
            }
            case "redstone" -> say(p, h, "งานเรดสโตนที่ผมสร้างได้: §e\"สร้างประตูอัตโนมัติ\"§r (ประตูเหล็ก + แผ่นกด), §e\"สร้างเตาเผาอัตโนมัติ\"§r (เตา + ฮอปเปอร์ + หีบ ใส่ของบนสุด เชื้อเพลิงด้านข้าง), §e\"สร้างไฟพื้นเปิดปิด\"§r (โคมเรดสโตน + คันโยก), §e\"สร้างฟาร์มอ้อย\"§r (observer + ลูกสูบ เก็บลงหีบเอง ปลูกบนโคลน), §e\"สร้างซูเปอร์สเมลเตอร์ 8 เตา\"§r (เตาเรียงหลายเตา ของบนหีบบน เชื้อเพลิงหีบหลัง), §e\"สร้างเครื่องเล่นเพลง จิงเกิ้ลเบล\"§r (กดปุ่มแล้วเล่นทั้งเพลง: ดาวน้อยระยิบ, โอดทูจอย, จิงเกิ้ลเบล), §e\"สร้างฟาร์มฟักทอง\"§r หรือ §e\"สร้างฟาร์มแตงโม\"§r (เก็บผลเข้าหีบเอง), §e\"สร้างเครื่องปั๊มหิน\"§r (ขุดแล้วหินขึ้นใหม่), §e\"สร้างเครื่องบินสไลม์\"§r (กดปุ่มแล้วบินไปเองจนชนอะไร), §e\"สร้างเครื่องคัดแยกของ 8 ช่อง\"§r (ใส่ของบนหีบ แต่ละช่องจำของชนิดแรกแล้วคัดลงถังเอง), §e\"สร้างฟาร์มเหล็ก\"§r (ชาวบ้าน + ซอมบี้ + ลาวา เหล็กลงหีบเอง), §e\"สร้างฟาร์มม็อบ\"§r (ห้องมืด ม็อบตกลงมาเหลือเลือดนิดเดียว ได้ XP), §e\"สร้างฟาร์มผักอัตโนมัติ\"§r (ข้าวสาลี แครอท มันฝรั่ง กดปุ่มน้ำเก็บลงหีบ), §e\"สร้างเครื่องอบไก่\"§r (ไก่ออกไข่ ฟักแล้วโตมาโดนลาวา ได้ไก่สุกลงหีบ), §e\"สร้างห้องค้าขายชาวบ้าน 5 ห้อง\"§r (ชาวบ้านอยู่ในห้องพร้อมบล็อกงาน), §e\"สร้างฟาร์มน้ำผึ้ง 3 รัง\"§r (กรรไกรตัดรวงผึ้งเองตอนรังเต็ม), §e\"สร้างฟาร์มไผ่\"§r (observer + ลูกสูบ ตัดไผ่ลงหีบเอง), §e\"สร้างฟาร์มกระบองเพชร 6 ต้น\"§r (observer + ลูกสูบ งอกถึงแล้วหักลงหีบเอง)",
                    "Redstone builds I know: §e\"build an automatic door\"§r (iron door + pressure plates), §e\"build an auto smelter\"§r (furnace + hoppers + chests: items on top, fuel at the side), §e\"build a light switch\"§r (redstone lamps + lever), §e\"build a sugar cane farm\"§r (observers + pistons, collects into a chest, cane on mud), §e\"build a super smelter with 8 furnaces\"§r (things on top, fuel at the back), §e\"build a note block song player jingle bells\"§r (press the button for the whole song: Twinkle Twinkle, Ode to Joy, Jingle Bells), §e\"build a pumpkin farm\"§r or §e\"build a melon farm\"§r (collects into a chest), §e\"build a cobblestone generator\"§r (mine it and it comes back), §e\"build a flying machine\"§r (press the button and it flies until something stops it), §e\"build an item sorter with 8 kinds\"§r (things go in the chest on top; each slot keeps the first kind it sees and sorts it into a barrel), §e\"build an iron farm\"§r (villagers + a zombie + lava, iron into a chest), §e\"build a mob farm\"§r (dark room, monsters fall and land with almost no health: XP), §e\"build a crop farm\"§r (wheat, carrots, potatoes; a button washes them into a chest), §e\"build a chicken cooker\"§r (eggs hatch, grown chickens touch lava, cooked chicken in a chest), §e\"build a trading hall with 5 cells\"§r (villagers in cells with job blocks), §e\"build a honey farm with 3 hives\"§r (shears take the honeycomb when a hive is full), §e\"build a bamboo farm\"§r (observers + pistons cut the bamboo into a chest), §e\"build a cactus farm with 6 cacti\"§r (observers + pistons break it off into a chest)");
            case "mods" -> {
                List<String> mods = Knowledge.mods();
                Say.raw(p, h, (th ? "มอดที่ลงไว้ (" + mods.size() + "): " : "Installed mods (" + mods.size() + "): ") + String.join(", ", mods));
            }
            default -> unknown(p, h, text, allowAi);
        }
    }

    // ------------------------------------------------------------------ where is ... / take me to ...
    static void cmdLocate(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        boolean th = th(p);
        Nlu.Place pl = it.place;
        Navigator.Found f;
        if (pl.kind().equals("last")) {
            f = Navigator.LAST.get(p.getUUID());
            if (f == null) {
                say(p, h, "จะไปไหนล่ะ? ถามก่อนสิว่าอยากไปที่ไหน เช่น \"หมู่บ้านอยู่ไหน\" หรือ \"พาไปทะเลทราย\"",
                        "Where to? Ask me first, like \"where's the village\" or \"take me to a desert\"");
                return;
            }
        } else {
            f = null;
            if (pl.kind().equals("search")) {
                // a player's name: "where is Bob"
                for (ServerPlayer o : p.server.getPlayerList().getPlayers()) {
                    String n = o.getGameProfile().getName().toLowerCase(java.util.Locale.ROOT);
                    if (o != p && pl.text().toLowerCase(java.util.Locale.ROOT).contains(n))
                        f = new Navigator.Found(o.getGameProfile().getName(), o.getGameProfile().getName(), o.blockPosition(), o.level().dimension());
                }
            }
            if (f == null) {
                if (pl.kind().equals("structure") || pl.kind().equals("biome") || pl.kind().equals("search") || pl.kind().equals("thing"))
                    Say.hint(p, "กำลังหา" + pl.th() + "...", "looking for " + pl.en() + "...");
                String[] why = new String[2];
                f = Navigator.find(p, h, pl, why);
                if (f == null) {
                    say(p, h, why[0], why[1]);
                    return;
                }
            }
            Navigator.LAST.put(p.getUUID(), f);
        }
        if (pl.kind().equals("me")) {
            BlockPos at = p.blockPosition();
            String biome = p.level().getBiome(at).unwrapKey().map(k -> k.location().getPath()).orElse("?");
            String face = Navigator.compass((p.getYRot() + 180 + 360) % 360, th);
            say(p, h, "คุณอยู่ที่ §ex " + at.getX() + ", y " + at.getY() + ", z " + at.getZ() + "§r (" + p.level().dimension().location().getPath() + ", ไบโอม " + biome + ") หันหน้าไปทาง" + face,
                    "You're at §ex " + at.getX() + ", y " + at.getY() + ", z " + at.getZ() + "§r (" + p.level().dimension().location().getPath() + ", " + biome + "), facing " + face);
            return;
        }
        String desc = Navigator.describe(p, f, th);
        if (it.lead) {
            Navigator.startGuide(p, h, f);
            say(p, h, desc + "\n§aตามผมมาเลย!§r ผมจะพาไปเอง (บอกระยะให้เรื่อยๆ)", desc + "\n§aFollow me!§r I'll lead the way (and tell you how far)");
            if ("end".equals(it.text))
                say(p, h, "ประตูไปเอนด์อยู่ในสตรองโฮลด์ใต้ดิน ต้องใช้§eตาเอนเดอร์ 12 ลูก§rใส่กรอบประตู เตรียมธนู อาหาร และบล็อกไว้ด้วยนะ",
                        "The End portal is inside the stronghold underground: it takes §e12 eyes of ender§r. Bring a bow, food and blocks");
            if (pl.kind().equals("portal")) say(p, h, "ถึงประตูแล้วเดินเข้าไปเลย ผมตามไปด้วย", "When we get there just walk in, I'll come with you");
        } else say(p, h, desc + "\n§7(อยากให้พาไป พิมพ์ \"พาไป\")", desc + "\n§7(say \"take me there\" and I'll lead you)");
    }

    /** Being called names: a cheeky helper answers back. */
    static final String INSULT = "(โง่|ควาย|กาก|ห่วย|ไร้ประโยชน์|ใช้ไม่ได้|ไม่ได้เรื่อง|ปัญญาอ่อน|ไอ้เวร|ไอ้บ้า|เหี้ย|สัส|สัด|ไปตาย|หุบปาก|stupid|dumb|useless|idiot|moron|noob|trash|loser|shut up)";

    static void unknown(ServerPlayer p, HelperEntity h, String text, boolean allowAi) {
        boolean th = th(p);
        Persona.Style st = Persona.of(h);
        if (st != Persona.Style.POLITE && Nlu.test(INSULT, Nlu.norm(text))) {
            if (allowAi && AiBridge.enabled() && HBConfig.AI_FOR_CHAT.get()) {
                aiUnderstand(p, h, text, false);
                return;
            }
            String[] q = Persona.quip(st, "insulted", Persona.R);
            if (q != null) {
                Say.raw(p, h, Say.t(p, q[0], q[1]));
                return;
            }
        }
        String reply = SmallTalk.reply(Nlu.norm(text), ctx(h, p), th);
        if (reply != null) {
            say(p, h, reply, reply);
            return;
        }
        if (allowAi && AiBridge.enabled() && (HBConfig.AI_FOR_COMMANDS.get() || HBConfig.AI_FOR_CHAT.get())) {
            aiUnderstand(p, h, text, false);
            return;
        }
        say(p, h, "ขอโทษครับ ผมไม่แน่ใจว่า \"§f" + text + "§r\" หมายถึงอะไร ลองพูดแบบอื่น หรือพิมพ์ \"§eช่วย§r\" เพื่อดูตัวอย่างคำสั่ง",
                "Sorry, I'm not sure what \"§f" + text + "§r\" means. Try saying it another way, or type \"§ehelp§r\" for examples");
    }

    // ------------------------------------------------------------------ commands
    static void cmdStop(ServerPlayer p, HelperEntity h, Mode m, boolean quiet) {
        h.brain().leaveJob();
        h.setMode(m);
        if (!quiet) say(p, h, m == Mode.FOLLOW ? "หยุดงานแล้ว จะเดินตามคุณไปนะครับ" : "โอเค ผมจะหยุดรออยู่ตรงนี้", m == Mode.FOLLOW ? "OK, I'll follow you" : "OK, I'll wait here");
    }

    static void cmdCome(ServerPlayer p, HelperEntity h) {
        h.brain().leaveJob();
        h.setMode(Mode.FOLLOW);
        if (h.level() != p.level() || h.distanceTo(p) > 6) h.brain().mover().bringTo(p);
        say(p, h, "มาแล้วครับ! จะเดินตามคุณไปนะ", "Coming! I'll follow you");
    }

    static void cmdWork(ServerPlayer p, HelperEntity h, Mode m) {
        h.brain().leaveJob();
        if (h.isKO()) say(p, h, "§cผมยังสลบอยู่...§r ให้อาหารผมก่อนนะ แล้วผมจะไปทำงานต่อ", "§cI'm still knocked out...§r Feed me first, then I'll go");
        h.setMode(m);
        h.setHome(h.blockPosition());
        int r = HBConfig.SEARCH_RADIUS.get();
        if (m == Mode.MINE) {
            boolean has = Bag.hasKind(h, Bag.Kind.PICKAXE);
            say(p, h, has ? "§6ไปหาแร่แล้วนะ!§r ผมจะหาแร่แถวนี้ก่อน แล้วเดินหรือขุดทางไปเอง ถ้าหมดจะไปหาไกลขึ้นเรื่อยๆ ไม่จำกัดระยะ" + (Bag.hasKind(h, Bag.Kind.SHOVEL) ? "" : "\n§7ถ้าส่ง§eพลั่ว§7มาด้วย ขุดดิน/ทราย/กรวดจะเร็วขึ้น")
                            : "§6โหมดขุดแร่!§r แต่ผมยังไม่มี§eอีเต้อ§rเลย ส่งให้ผมหน่อยนะ",
                    has ? "§6Off to mine!§r I'll look for ores around here and walk or dig my way there, then further and further away (no distance limit)" : "§6Mining mode!§r But I have no §epickaxe§r yet. Please give me one");
        } else {
            boolean has = Bag.hasKind(h, Bag.Kind.AXE);
            say(p, h, "§2ไปตัดไม้แล้วนะ!§r ผมจะหาต้นไม้แถวนี้ก่อน (หมดแล้วไปไกลขึ้นเรื่อยๆ ไม่จำกัดระยะ) ตัดทั้งต้น เก็บกิ่งกับต้นกล้า แล้วปลูกคืนให้" + (has ? "" : "\n§7(ยังไม่มีขวาน จะใช้มือไปก่อน ส่ง§eขวาน§7มาจะเร็วขึ้นมาก)"),
                    "§2Off to chop wood!§r I'll find trees around here, then further away (no distance limit), fell them whole, collect saplings and replant" + (has ? "" : "\n§7(no axe yet: by hand for now, an §eaxe§7 makes it much faster)"));
        }
    }

    static void cmdMine(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        Settings s = h.settings;
        if (it.all) {
            for (String g : Settings.ORES) s.setOre(g, true);
            say(p, h, "ตั้งให้ขุด §eทุกแร่§r แล้ว", "I'll mine §eevery ore§r");
        } else if (!it.ores.isEmpty()) {
            StringBuilder th = new StringBuilder(), en = new StringBuilder();
            for (String g : Settings.ORES) s.setOre(g, it.ores.contains(g));
            for (String g : it.ores) {
                th.append(th.length() > 0 ? ", " : "").append(Nlu.oreName(g, true));
                en.append(en.length() > 0 ? ", " : "").append(Nlu.oreName(g, false));
            }
            say(p, h, "ตั้งให้ขุด §eเฉพาะ " + th + "§r แล้ว §7(พิมพ์ \"ขุดทุกแร่\" เพื่อกลับไปขุดทุกอย่าง)", "I'll mine §eonly " + en + "§r §7(say \"mine all ores\" to mine everything again)");
        }
        cmdWork(p, h, Mode.MINE);
    }

    static void cmdGather(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        h.brain().leaveJob();
        h.brain().work().setGather(it.ids);
        h.setMode(Mode.GATHER);
        h.setHome(h.blockPosition());
        String th = it.block == null ? "บล็อก" : it.block.th(), en = it.block == null ? "blocks" : it.block.en();
        say(p, h, "§eไปเก็บ" + th + "แล้วนะ!§r ผมจะหา" + th + "แถวนี้ก่อน หมดแล้วไปหาไกลขึ้นเรื่อยๆ ไม่จำกัดระยะ" + (isPlant(it) ? " (เหลือโคนไว้ให้มันงอกใหม่ด้วย)" : ""),
                "§eOff to collect " + en + "!§r I'll look around here, then further away (no distance limit)" + (isPlant(it) ? " (leaving the roots so they grow back)" : ""));
    }

    static boolean isPlant(Nlu.Intent it) {
        if (it.ids == null) return false;
        for (String id : it.ids) if (id.equals("bamboo") || id.equals("sugar_cane") || id.equals("cactus")) return true;
        return false;
    }

    static void cmdFood(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        h.brain().leaveJob();
        String animal = it.animal == null ? null : it.animal[0];
        h.brain().food().setOptions(it.hunt, it.crops, animal);
        h.setMode(Mode.FOOD);
        h.setHome(h.blockPosition());
        say(p, h, "§cไปหาอาหารแล้วนะ!§r (" + h.brain().food().describe(true) + ") แถวนี้ก่อน หมดแล้วไปไกลขึ้นเรื่อยๆ ไม่จำกัดระยะ\n§7ไม่ล่าลูกสัตว์ สัตว์เลี้ยง หรือสัตว์ที่มีชื่อ เก็บผักที่สุกแล้วปลูกคืนให้ (มีถ่านหินในกระเป๋า ผมจะย่างเนื้อให้สุกเอง)",
                "§cOff to find food!§r (" + h.brain().food().describe(false) + ") around here, then further away (no distance limit)\n§7I never hunt babies, pets or named animals, and I replant crops (with coal in my bag I cook the meat too)");
    }

    static void cmdDig(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        h.brain().leaveJob();
        Nlu.MineOpts o = it.mine == null ? new Nlu.MineOpts() : it.mine.o();
        boolean near = p.level() == h.level() && p.distanceTo(h) <= 48;
        BlockPos at = null;
        net.minecraft.core.Direction dir = h.getDirection();
        if (!o.atHelper && near) {
            at = p.blockPosition();
            dir = p.getDirection();
            if (p.distanceTo(h) > 8) h.brain().mover().bringTo(p);
        }
        h.brain().dig().start(o, dir, at);
        h.setMode(Mode.DIG);
        h.setHome(at != null ? at : h.blockPosition());
        boolean th = th(p);
        StringBuilder lack = new StringBuilder();
        if (!Bag.hasKind(h, Bag.Kind.PICKAXE)) lack.append(th ? "§eอีเต้อ§r (ขุดหิน)" : "a §epickaxe§r");
        say(p, h, "§8§lสร้างเหมือง!§r " + h.brain().dig().describe(true) + (lack.length() > 0 ? "\n§cต้องใช้ " + lack + "§r ส่งมาให้ผมด้วยนะ ผมจะรอจนกว่าจะได้เครื่องมือ" : "")
                        + "\n§7(ใส่คบเพลิงในกระเป๋าผม ผมจะปักไฟให้ / เจอแร่ข้างทางผมจะขุดเก็บให้ด้วย)",
                "§8§lBuilding a mine!§r " + h.brain().dig().describe(false) + (lack.length() > 0 ? "\n§cI need " + lack + "§r, I'll wait until I get one" : "")
                        + "\n§7(put torches in my bag and I'll light it / I mine the ores I pass too)");
    }

    static void cmdCancel(ServerPlayer p, HelperEntity h) {
        boolean did = h.brain().plan().active() || h.brain().dig().active() || h.brain().build().active() || h.brain().tasks().active();
        h.brain().leaveJob();
        h.brain().dig().cancel();
        h.brain().build().cancel();
        h.setMode(Mode.STAY);
        say(p, h, did ? "ยกเลิกงานแล้ว ผมรออยู่ตรงนี้นะ (ส่วนที่สร้างไปแล้วยังอยู่)" : "โอเค ไม่มีงานค้างอยู่ ผมรออยู่ตรงนี้นะ",
                did ? "Cancelled. I'll wait here (whatever was built stays)" : "OK, nothing to cancel. I'll wait here");
    }

    static boolean cmdResume(ServerPlayer p, HelperEntity h) {
        if (h.brain().dig().active()) {
            h.setMode(Mode.DIG);
            say(p, h, "ไปสร้างเหมืองต่อละนะ!", "Back to the mine!");
            return true;
        }
        if (h.brain().build().active()) {
            h.setMode(Mode.BUILD);
            say(p, h, "ไปสร้างต่อละนะ!", "Back to building!");
            return true;
        }
        return false;
    }

    static void cmdFight(ServerPlayer p, HelperEntity h, boolean on) {
        h.settings.set("fight", on);
        if (!on) {
            h.brain().combat().setTarget(null, false, false);
            h.brain().mover().stop();
            say(p, h, "โอเค ผมจะไม่เข้าไปสู้กับมอนสเตอร์แล้ว (แต่ถ้าโดนตี ผมยังสู้กลับนะ ถ้าไม่อยากให้สู้กลับ พิมพ์ \"ไม่ต้องสู้กลับ\")",
                    "OK, I won't attack monsters (I still fight back when hit; say \"don't fight back\" to stop that too)");
            return;
        }
        if (h.isKO()) {
            say(p, h, "ผมสลบอยู่ ยังสู้ไม่ได้ ให้อาหารผมก่อนนะ", "I'm knocked out, feed me first");
            return;
        }
        LivingEntity best = null;
        // what the player is fighting right now comes first (whatever it is), then the nearest monster
        LivingEntity last = p.getLastHurtMob(), by = p.getLastHurtByMob();
        if (last != null && last.isAlive() && p.tickCount - p.getLastHurtMobTimestamp() < 20 * 20 && last.distanceTo(p) < 32 && h.brain().combat().canTarget(last, true)) best = last;
        else if (by != null && by.isAlive() && by.distanceTo(p) < 32 && !(by instanceof HelperEntity) && h.brain().combat().canTarget(by, true)) best = by;
        if (best == null && p.level() == h.level()) {
            double bd = 99;
            for (LivingEntity e : p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(16), e -> e instanceof Enemy && e.isAlive())) {
                double d = e.distanceTo(p);
                if (d < bd) {
                    bd = d;
                    best = e;
                }
            }
        }
        if (best != null) {
            if (h.distanceTo(p) > 24) h.brain().mover().bringTo(p);
            h.brain().combat().setTarget(best, true, false);
            say(p, h, "§cลุยเลย!§r จัดการ " + best.getName().getString() + " ให้เอง", "§cOn it!§r I'll deal with the " + best.getName().getString());
        } else say(p, h, "พร้อมสู้ครับ! ถ้ามีมอนสเตอร์เข้าใกล้คุณหรือผม ผมจะเข้าไปจัดการเอง (ครีปเปอร์ผมตีแล้วถอย)",
                "Ready to fight! Any monster near you or me gets dealt with (creepers: hit and back off)");
    }

    /**
     * "Kill it", "ตีตัวนั้น", "attack the iron golem": the creature the player looks at, else the one they hit or that
     * hit them last, else the nearest of the kind named, else the nearest monster. Golems and villagers too, when asked.
     */
    static void cmdAttack(ServerPlayer p, HelperEntity h, @Nullable String[] mobs) {
        if (h.isKO()) {
            say(p, h, "ผมสลบอยู่ ยังสู้ไม่ได้ ให้อาหารผมก่อนนะ", "I'm knocked out, feed me first");
            return;
        }
        LivingEntity best = null;
        java.util.Set<String> kinds = new java.util.HashSet<>();
        if (mobs != null) for (String m : mobs) kinds.add(m.contains(":") ? m : "minecraft:" + m);
        java.util.function.Predicate<net.minecraft.world.entity.Entity> ok = e -> e instanceof LivingEntity le && le.isAlive() && e != p && !(e instanceof HelperEntity)
                && (kinds.isEmpty() || kinds.contains(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString())) && h.brain().combat().canTarget(le, true);
        {
            var hit = Knowledge.looked(p);
            if (hit instanceof net.minecraft.world.phys.EntityHitResult eh && ok.test(eh.getEntity())) best = (LivingEntity) eh.getEntity();
            if (best == null && kinds.isEmpty()) {
                LivingEntity last = p.getLastHurtMob();
                if (last != null && p.tickCount - p.getLastHurtMobTimestamp() < 20 * 30 && last.distanceTo(p) < 48 && ok.test(last)) best = last;
                LivingEntity by = p.getLastHurtByMob();
                if (best == null && by != null && by.distanceTo(p) < 48 && ok.test(by)) best = by;
            }
            if (best == null) {
                double bd = Double.MAX_VALUE;
                for (LivingEntity e : p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(48, 24, 48),
                        e -> ok.test(e) && (!kinds.isEmpty() || e instanceof net.minecraft.world.entity.monster.Enemy))) {
                    double d = e.distanceToSqr(p);
                    if (d < bd) {
                        bd = d;
                        best = e;
                    }
                }
            }
        }
        if (best == null) {
            if (!kinds.isEmpty()) {
                String nm = String.join(" / ", kinds).replace("minecraft:", "").replace('_', ' ');
                say(p, h, "แถวนี้ (48 บล็อก) ไม่เห็น §e" + nm + "§r เลย (อยากให้ออกไปล่า สั่ง \"ล่า " + nm + " 5 ตัว\")",
                        "I don't see any §e" + nm + "§r within 48 blocks (to go hunting for them: \"kill 5 " + nm + "\")");
            } else say(p, h, "ไม่เห็นว่าจะให้ตีตัวไหน มองไปที่ตัวนั้นแล้วสั่งใหม่ หรือตีมันก่อนแล้วผมจะเข้าไปช่วย",
                    "I can't tell which one. Look at it and ask again, or hit it and I'll join in");
            return;
        }
        if (h.level() != p.level() || h.distanceTo(best) > 28) h.brain().mover().bringTo(p);
        h.settings.set("fight", true);
        h.brain().combat().setTarget(best, true, false);
        say(p, h, "§cลุยเลย!§r จัดการ " + best.getName().getString() + " ให้", "§cOn it!§r Going after the " + best.getName().getString());
    }

    static void cmdGive(ServerPlayer p, HelperEntity h, Nlu.Intent it) {
        if (it.item == null) {
            if (h.level() != p.level() || h.distanceTo(p) > 8) h.brain().mover().bringTo(p);
            int n = Bag.giveAllTo(h, p, s -> true);
            say(p, h, n > 0 ? "ส่งของคืนให้แล้ว " + n + " ชิ้น" : "กระเป๋าผมว่างอยู่ ไม่มีของจะให้เลย", n > 0 ? "Gave you " + n + " items" : "My bag is empty");
            return;
        }
        Item item = BuiltInRegistries.ITEM.get(HelperBuddy.rl(it.item));
        int want = it.n == null ? 1 : it.n;
        String name = new ItemStack(item).getHoverName().getString();
        int have = Bag.count(h, item);
        if (have > 0) {
            if (h.level() != p.level() || h.distanceTo(p) > 8) h.brain().mover().bringTo(p);
            final Item fi = item;
            int left = Math.min(want, have);
            int given = 0;
            if (h.tool().is(fi) && left > 0) {
                Bag.giveTo(p, h.tool().copy());
                given += h.tool().getCount();
                left -= h.tool().getCount();
                h.setTool(ItemStack.EMPTY);
            }
            for (int i = 0; i < h.bag.getContainerSize() && left > 0; i++) {
                ItemStack s = h.bag.getItem(i);
                if (!s.is(fi)) continue;
                int t = Math.min(left, s.getCount());
                Bag.giveTo(p, s.split(t));
                left -= t;
                given += t;
            }
            h.bag.setChanged();
            say(p, h, "นี่ครับ §e" + name + "§r " + given + " ชิ้น", "Here you go: §e" + given + " " + name);
            return;
        }
        if (Crafter.craftable(h.level(), item) && !Sources.natural(net.minecraft.world.level.block.Block.byItem(item))) {
            say(p, h, "ผมไม่มี " + name + " อยู่ เดี๋ยวลองคราฟต์ให้นะ", "I don't have " + name + ", let me try to craft it");
            h.brain().tasks().start(Tasks.craft(it.item, want));
            return;
        }
        // not in the bag: go and get it, wherever it comes from
        say(p, h, "ผมไม่มี " + name + " อยู่กับตัว เดี๋ยวไปหามาให้", "I don't have any " + name + " on me, let me go and get it");
        cmdGet(p, h, it.item, it.n, false);
    }

    // ------------------------------------------------------------------ getting anything, speed, outfits
    static void run(ServerPlayer p, HelperEntity h, Fetch.Result r) {
        if (!r.ok()) {
            say(p, h, r.th(), r.en());
            return;
        }
        if (h.isKO()) say(p, h, "§cผมยังสลบอยู่...§r ให้อาหารผมก่อนนะ แล้วผมจะไปทำให้", "§cI'm still knocked out...§r Feed me first, then I'll go");
        if (!r.steps().isEmpty()) h.brain().plan().start(r.steps());
    }

    /** "Get me X": whatever X is, the helper works out where it comes from and goes (see Fetch). */
    static void cmdGet(ServerPlayer p, HelperEntity h, String itemId, @Nullable Integer n, boolean full) {
        run(p, h, Fetch.plan(p, h, itemId, n, full, true));
    }

    /** "Get my stuff back": to where the player died, pick everything up, bring it. */
    static void cmdRecover(ServerPlayer p, HelperEntity h) {
        var d = p.getLastDeathLocation();
        if (d.isEmpty()) {
            say(p, h, "คุณยังไม่เคยตายในโลกนี้เลย ไม่มีของให้ไปเก็บ", "You haven't died in this world, there's nothing to get back");
            return;
        }
        BlockPos at = d.get().pos();
        List<Plan.Step> steps = new ArrayList<>();
        steps.add(Plan.gotoStep(at, d.get().dimension().location().toString(), "ไปที่ที่คุณตาย (" + at.getX() + " " + at.getY() + " " + at.getZ() + ")", "go to where you died (" + at.getX() + " " + at.getY() + " " + at.getZ() + ")"));
        steps.add(Plan.task(Tasks.pickup(true), "เก็บของที่ตกอยู่", "pick up what's lying there"));
        steps.add(Plan.simple("deliver", "เอาของมาให้คุณ", "bring you the items"));
        h.brain().plan().start(steps);
    }

    static void cmdSpeed(ServerPlayer p, HelperEntity h, String how) {
        int was = h.speedLevel();
        int to = switch (how) {
            case "max" -> 3;
            case "up" -> Math.min(3, was + 1);
            case "down" -> Math.max(0, was - 1);
            default -> 1;
        };
        h.setSpeedLevel(to);
        String th = HelperEntity.SPEED_NAMES[to][0], en = HelperEntity.SPEED_NAMES[to][1];
        if (to == was && how.equals("up")) say(p, h, "นี่ก็เร็วสุดแล้วนะ (เทอร์โบ)!", "This is as fast as I go (turbo)!");
        else if (to == 3) say(p, h, "§bโหมดเทอร์โบ!§r ทำงานเร็วสุดขีด (ขุดเร็วขึ้น 10 เท่า เดินเร็วขึ้น) สั่ง \"ทำงานปกติ\" ถ้าอยากให้ช้าลง", "§bTurbo mode!§r As fast as I can (10x digging, faster on my feet). Say \"normal speed\" to slow me down");
        else say(p, h, "ได้ ตอนนี้ผมทำงานแบบ §b" + th + "§r (เร็วกว่านี้ได้อีก: \"เร็วสุดๆ\")", "OK, I'm working §b" + en + "§r now (I can go faster: \"turbo\")");
    }

    static void cmdOutfit(ServerPlayer p, HelperEntity h, String which) {
        boolean th = th(p);
        if (which.equals("?")) {
            StringBuilder sb = new StringBuilder(th ? "ผมมี " + HelperEntity.SKINS + " ชุด: " : "I have " + HelperEntity.SKINS + " outfits: ");
            for (int i = 0; i < HelperEntity.SKINS; i++) sb.append(i > 0 ? ", " : "").append(i == h.skin() ? "§e" : "§f").append(HelperEntity.OUTFIT_NAMES[i][th ? 0 : 1]).append("§r");
            sb.append(th ? "\n§7(สั่ง \"ใส่ชุดนินจา\" หรือ \"เปลี่ยนชุด\" เพื่อสลับไปชุดถัดไป)" : "\n§7(say \"wear the ninja outfit\", or \"change outfit\" for the next one)");
            Say.raw(p, h, sb.toString());
            return;
        }
        int to = which.isEmpty() ? h.skin() + 1 : which.equals("random") ? h.getRandom().nextInt(HelperEntity.SKINS) : HelperEntity.outfitIndex(which);
        if (to < 0) to = h.skin() + 1;
        if (which.equals("random") && Math.floorMod(to, HelperEntity.SKINS) == h.skin()) to++;
        h.setSkin(to);
        h.act("cheer");
        say(p, h, "เปลี่ยนเป็น§d" + h.outfitName(true) + "§rแล้ว เป็นไง เท่ไหม", "Changed into my §d" + h.outfitName(false) + "§r outfit. How do I look?");
    }

    // ------------------------------------------------------------------ buildings
    static final Map<String, Integer> NEW_FLOORS = Map.of("hotel", 3, "hospital", 3, "prison", 1, "school", 2, "library", 2, "church", 1, "barn", 1, "market", 1, "statue", 1, "portal", 1);

    /** Last design + what the player said now; everything not said is chosen at random (so every building is different). */
    public static Gen.Opts mergeHouse(HelperEntity h, Nlu.HouseReq r) {
        Gen.Opts said = r.o;
        Gen.Opts last = h.brain().build().lastOpts();
        Gen.Opts o;
        if ((r.same || r.rel()) && last != null) {
            o = last.copy();
            if (!r.same) {
                // "bigger" / "one more floor": a designer house keeps its look, with a new layout
                o.variant = last.style != null && last.style == 4 && last.variant != null ? Math.floorMod(last.variant, com.helperbuddy.gen.DesignGen.THEMES.length) : null;
                o.model = null;
            }
        } else {
            o = new Gen.Opts();
            o.light = true;
            o.furniture = true;
        }
        String type = said.type != null ? said.type : o.type;
        if (said.type != null && said.mat == null) o.mat = null;
        if (said.type != null || said.style != null || said.size != null) {
            o.w = null;
            o.d = null;
            o.height = null;
        }
        // what was said wins
        if (said.type != null) o.type = said.type;
        if (said.style != null) o.style = said.style;
        if (said.size != null) o.size = said.size;
        if (said.floors != null) o.floors = said.floors;
        if (said.wood != null) o.wood = said.wood;
        if (said.roof != null) o.roof = said.roof;
        if (said.mat != null) o.mat = said.mat;
        if (said.variant != null) o.variant = said.variant;
        if (said.model != null) o.model = said.model;
        if (said.w != null) o.w = said.w;
        if (said.d != null) o.d = said.d;
        if (said.height != null) o.height = said.height;
        if (said.light != null) o.light = said.light;
        if (said.furniture != null) o.furniture = said.furniture;
        if (said.porch != null) o.porch = said.porch;
        if (said.chimney != null) o.chimney = said.chimney;
        if (said.pool != null) o.pool = said.pool;
        if (said.floorsExact != null) o.floorsExact = said.floorsExact;
        if (said.people != null) o.people = said.people < 0 ? Math.max(1, h.getServer() == null ? 1 : h.getServer().getPlayerCount()) : said.people;
        else if (said.type != null && !"standard".equals(said.type)) o.people = null;
        if (said.speed != null) o.speed = said.speed == 0 ? 0 : said.speed == 1 ? 2 : 3;
        if (said.type == null && said.style != null) o.type = "standard";
        if (o.type == null) o.type = type == null ? "standard" : type;
        if (r.relSize != null && said.size == null) o.size = Math.max(0, Math.min(2, (o.size == null ? 1 : o.size) + r.relSize));
        if (r.relFloors != null && said.floors == null) o.floors = Math.max(1, Math.min(com.helperbuddy.gen.DesignGen.MAX_FLOORS, (o.floors == null ? 2 : o.floors) + r.relFloors));
        if (o.floors == null) o.floors = NEW_FLOORS.getOrDefault(o.type, o.type.equals("standard") ? 1 + h.getRandom().nextInt(2) : null);
        if (o.size == null && o.type.equals("standard")) o.size = h.getRandom().nextInt(3) == 0 ? 2 : 1;
        BuildJob.randomize(o, h.getRandom());
        return o;
    }

    public static String houseName(Gen.Opts o, boolean th) {
        String n = ExtraGen.typeName(o.type == null ? "standard" : o.type, th);
        String v = ExtraGen.variantName(o, th);
        if ("standard".equals(o.type) && o.style != null)
            n = o.style == 4 ? com.helperbuddy.gen.DesignGen.name(o, th) : HouseGen.STYLES[Math.max(0, Math.min(3, o.style))][th ? 0 : 1];
        return v == null ? n : n + " (" + v + ")";
    }

    static void cmdHouse(ServerPlayer p, HelperEntity h, Nlu.Intent it, String text) {
        Nlu.HouseReq r = it.house;
        Gen.Opts o = mergeHouse(h, r);
        String[] wait = HouseCooldown.waitText(p, o);
        if (wait != null) {
            say(p, h, wait[0], wait[1]);
            return;
        }
        if (p.level() != h.level() || p.distanceTo(h) > 48) h.brain().mover().bringTo(p);
        Integer askedFloors = o.floorsExact != null && o.floorsExact ? o.floors : null;
        BuildJob.Site s = h.brain().build().begin(p, o, null, "");
        boolean th = th(p);
        if (!s.ok()) {
            say(p, h, "§cสร้างตรงนี้ไม่ได้:§r " + s.th(), "§cI can't build here:§r " + s.en());
            return;
        }
        if (s.job() != null && s.job().opts() != null) o = s.job().opts(); // what is really built (floors for everyone's beds, or cut to the top of the world)
        String extraTh = "", extraEn = "";
        if (o.people != null && o.people > 0) {
            extraTh += " • เตียง " + o.people + " เตียง";
            extraEn += " • " + o.people + (o.people == 1 ? " bed" : " beds");
        }
        if (askedFloors != null && o.floors != null && o.floors < askedFloors) {
            extraTh += "\n§eสูงได้แค่ " + o.floors + " ชั้นตรงนี้ เพราะชนเพดานโลก§r";
            extraEn += "\n§eOnly " + o.floors + " floors fit here, the top of the world is in the way§r";
        }
        int cd = HouseCooldown.counts(o) ? HouseCooldown.used(p) : 0;
        if (cd > 0 && HouseCooldown.busy(p)) {
            extraTh += "\n§7(สร้างบ่อยเลย หลังต่อไปคูลดาวน์ " + cd + " นาทีนะ)";
            extraEn += "\n§7(lots of houses lately: the next one in " + cd + " minutes)";
        }
        StringBuilder saidTh = new StringBuilder(), saidEn = new StringBuilder();
        for (Nlu.L l : r.said) {
            saidTh.append(saidTh.length() > 0 ? ", " : "").append(l.th());
            saidEn.append(saidEn.length() > 0 ? ", " : "").append(l.en());
        }
        String size = o.size == null ? "" : " • " + HouseGen.SIZE_NAMES[Math.max(0, Math.min(2, o.size))][th ? 0 : 1];
        String floors = o.floors == null ? "" : th ? " • " + o.floors + " ชั้น" : " • " + o.floors + (o.floors == 1 ? " floor" : " floors");
        String wood = o.wood == null || o.style != null && o.style == 4 && "standard".equals(o.type) ? "" : " • " + HouseGen.WOODS[Math.max(0, Math.min(8, o.wood))][th ? 1 : 2];
        boolean free = h.brain().build().free();
        String need = free ? "" : th ? "\n§eใช้บล็อกจริงจากกระเป๋าผม/หีบใกล้ๆ§r ยังขาด:" + h.brain().build().missingText(true, 6) : "\n§eUses real blocks from my bag / nearby chests.§r Missing:" + h.brain().build().missingText(false, 6);
        say(p, h, "§aรับทราบ!§r กำลังสร้าง §d" + houseName(o, true) + "§r" + size + floors + wood + extraTh + (saidTh.length() > 0 ? "\n§7(ที่คุณบอก: " + saidTh + ")" : "\n§7(ไม่ได้บอกรายละเอียด เลยสุ่มแบบให้ อยากได้แบบไหนบอกได้เลย เช่น \"บ้านโมเดิร์นหลังใหญ่ 3 ชั้น มีสระ\")") + need,
                "§aGot it!§r Building a §d" + houseName(o, false) + "§r" + size + floors + wood + extraEn + (saidEn.length() > 0 ? "\n§7(you asked for: " + saidEn + ")" : "\n§7(no details given, so I picked a random design. Tell me what you like, e.g. \"a big modern house with 3 floors and a pool\")") + need);
        if ("portal".equals(o.type))
            say(p, h, "ประตูเนเธอร์ต้องใช้ของจริง: §eออบซิเดียน 10 ก้อน + หินเหล็กไฟ (Flint and Steel)§r ใส่ในกระเป๋าผมนะ", "A nether portal needs real items: §e10 obsidian + flint and steel§r in my bag");
        h.act("wave");
    }

    /** The building designer of the menu: what was chosen there, the rest random. */
    public static void buildFromMenu(ServerPlayer p, HelperEntity h, Gen.Opts chosen) {
        Gen.Opts o = chosen.copy();
        if (o.type == null) o.type = "standard";
        if (o.floors == null) o.floors = NEW_FLOORS.getOrDefault(o.type, 2);
        if (o.light == null) o.light = true;
        if (o.furniture == null) o.furniture = true;
        String[] wait = HouseCooldown.waitText(p, o);
        if (wait != null) {
            say(p, h, wait[0], wait[1]);
            return;
        }
        BuildJob.randomize(o, h.getRandom());
        if (p.level() != h.level() || p.distanceTo(h) > 48) h.brain().mover().bringTo(p);
        BuildJob.Site s = h.brain().build().begin(p, o, null, "");
        if (!s.ok()) {
            say(p, h, "§cสร้างตรงนี้ไม่ได้:§r " + s.th(), "§cI can't build here:§r " + s.en());
            return;
        }
        if (s.job() != null && s.job().opts() != null) o = s.job().opts();
        if (HouseCooldown.counts(o)) HouseCooldown.used(p);
        boolean free = h.brain().build().free();
        say(p, h, "§aรับทราบ!§r กำลังสร้าง §d" + houseName(o, true) + "§r ตรงหน้าคุณ (ดูกรอบสีเขียว)" + (free ? "" : "\n§eใช้บล็อกจริง§r ยังขาด:" + h.brain().build().missingText(true, 6)),
                "§aGot it!§r Building a §d" + houseName(o, false) + "§r in front of you (see the green outline)" + (free ? "" : "\n§eUses real blocks.§r Missing:" + h.brain().build().missingText(false, 6)));
        h.act("wave");
    }

    // ------------------------------------------------------------------ chains of orders
    static boolean tryPlanForced(ServerPlayer p, HelperEntity h, String text) {
        return tryPlan(p, h, text, true);
    }

    static boolean tryPlan(ServerPlayer p, HelperEntity h, String text) {
        return tryPlan(p, h, text, false);
    }

    static boolean tryPlan(ServerPlayer p, HelperEntity h, String text, boolean force) {
        List<String> pieces = Nlu.splitChain(text);
        if (pieces.isEmpty()) return false;
        List<Nlu.Intent> intents = new ArrayList<>();
        for (String x : pieces) intents.add(Nlu.parse(x));
        if (pieces.size() == 1 && !force) {
            Nlu.Intent it = intents.get(0);
            Nlu.Qty q = Nlu.extractQty(Nlu.norm(pieces.get(0)));
            boolean work = it.k.equals("chop") || it.k.equals("mine") || it.k.equals("gather") || it.k.equals("findFood");
            if (!PLAN_ONLY.contains(it.k) && !(work && (q.n() != null || q.full()))) return false;
        }
        boolean allQuery = true;
        for (Nlu.Intent it : intents) if (!QUERY.contains(it.k) && !it.k.equals("unknown")) allQuery = false;
        if (allQuery) return false;
        List<Plan.Step> steps = new ArrayList<>();
        boolean th = th(p);
        for (int i = 0; i < pieces.size(); i++) {
            Nlu.Intent it = intents.get(i);
            if (QUERY.contains(it.k)) {
                single(p, h, it, pieces.get(i), false);
                continue;
            }
            // "where is ..." / "take me to ..." in the middle of a chain: answered right away
            if (it.k.equals("locate")) {
                single(p, h, it, pieces.get(i), false);
                continue;
            }
            Object st = toStep(p, h, pieces.get(i), it, steps.size());
            if (st instanceof String[] err) say(p, h, "§eข้าม \"" + pieces.get(i) + "\":§r " + err[0], "§eSkipping \"" + pieces.get(i) + "\":§r " + err[1]);
            else if (st instanceof Plan.Step s) steps.add(s);
            else if (st instanceof List<?> many) for (Object o : many) steps.add((Plan.Step) o);
            else if (it.k.equals("unknown")) say(p, h, "ไม่เข้าใจ \"§f" + pieces.get(i) + "§r\" เลยข้ามไปนะ", "I didn't understand \"§f" + pieces.get(i) + "§r\", skipping it");
        }
        if (steps.isEmpty()) return true;
        h.brain().plan().start(steps);
        return true;
    }

    /** One order as a plan step: a Plan.Step, a String[]{th, en} error, or null. */
    @Nullable
    static Object toStep(ServerPlayer p, HelperEntity h, String piece, Nlu.Intent it, int index) {
        Nlu.Qty q = Nlu.extractQty(Nlu.norm(piece));
        boolean th = th(p);
        switch (it.k) {
            case "chop":
                return Plan.work("chop", q.n(), q.full());
            case "mine": {
                Fetch.Result far = Fetch.mine(h, it.ores, q.n(), q.full());
                if (!far.ok()) return new String[] {far.th(), far.en()};
                if (!far.steps().isEmpty()) return far.steps().subList(0, far.steps().size() - 1); // (what comes after is the chain's business)
                return Plan.mine(it.ores, q.n(), q.full());
            }
            case "gather": {
                String bth = it.block == null ? "บล็อก" : it.block.th(), ben = it.block == null ? "blocks" : it.block.en();
                Fetch.Result far = Fetch.gather(h, it.ids, bth, ben, q.n(), q.full(), th);
                if (!far.ok()) return new String[] {far.th(), far.en()};
                if (!far.steps().isEmpty()) return far.steps().subList(0, far.steps().size() - 1);
                return Plan.gather(it.ids, bth, ben, q.n(), q.full(), th);
            }
            case "get": {
                Fetch.Result r = Fetch.plan(p, h, it.item, it.n, it.full, false);
                if (!r.ok()) return new String[] {r.th(), r.en()};
                return r.steps();
            }
            case "slay": {
                Fetch.Result r = Fetch.slay(h, it.mobs, it.n);
                if (!r.ok()) return new String[] {r.th(), r.en()};
                return r.steps();
            }
            case "pickup":
                return Plan.task(Tasks.pickup(false), "เก็บของที่ตกอยู่", "pick up what's lying around");
            case "recover": {
                var d = p.getLastDeathLocation();
                if (d.isEmpty()) return new String[] {"คุณยังไม่เคยตายในโลกนี้", "You haven't died in this world"};
                BlockPos at = d.get().pos();
                return List.of(Plan.gotoStep(at, d.get().dimension().location().toString(), "ไปที่ที่คุณตาย", "go to where you died"),
                        Plan.task(Tasks.pickup(true), "เก็บของที่ตกอยู่", "pick up what's lying there"));
            }
            case "findFood":
                return Plan.food(it.hunt, it.crops, it.animal == null ? null : it.animal[0], q.n(), q.full(), it.meat && q.n() != null);
            case "dig":
                return Plan.dig(p, h, it.mine == null ? new Nlu.MineOpts() : it.mine.o(), index == 0);
            case "house": {
                Gen.Opts o = mergeHouse(h, it.house);
                String[] wait = HouseCooldown.waitText(p, o);
                if (wait != null) return wait;
                BuildJob.Site s = h.brain().build().prepare(p, o, null, "");
                if (!s.ok() || s.job() == null) return new String[] {s.th(), s.en()};
                if (HouseCooldown.counts(o)) HouseCooldown.used(p);
                return Plan.house(houseName(o, true), houseName(o, false), BuildJob.savePrepared(s.job()));
            }
            case "come":
            case "rescue":
                return Plan.simple("come", "มาหาคุณ", "come to you");
            case "follow":
                return Plan.simple("follow", "เดินตามคุณ", "follow you");
            case "stay":
                return Plan.simple("stay", "รออยู่ตรงนั้น", "wait there");
            case "give":
                return Plan.simple("deliver", "เอาของมาให้คุณ", "bring you the items");
            case "deposit":
                return Plan.simple("deposit", "เก็บของเข้าหีบ", "put things in a chest");
            case "eat":
                return Plan.simple("eat", "กินอาหารในกระเป๋า", "eat something");
            case "cook":
                return Plan.simple("cook", "ทำอาหาร", "cook");
            case "guard":
                return Plan.simple("guard", "เฝ้าอยู่ตรงนั้น (สู้กับมอนสเตอร์)", "guard the spot (fight monsters)");
            case "attack":
                cmdAttack(p, h, it.mobs);
                return null;
            case "fight":
                return Plan.fight(it.on);
            case "wait":
                return Plan.waitStep(it.secs == null ? 10 : it.secs);
            case "craft": {
                int cn = it.n == null ? 1 : it.n;
                List<Plan.Step> pre = Fetch.craft(p, h, BuiltInRegistries.ITEM.get(HelperBuddy.rl(it.item)), cn);
                Plan.Step craft = Plan.task(Tasks.craft(it.item, cn), "คราฟต์ " + itemName(it.item), "craft " + itemName(it.item));
                if (pre == null || pre.isEmpty()) return craft;
                pre.add(craft);
                return pre;
            }
            case "smelt":
                return Plan.task(Tasks.smelt(it.text, it.n), "ถลุงของ", "smelt");
            case "fetch":
                return Plan.task(Tasks.fetch(it.text, it.n), "หยิบของจากหีบ", "fetch from the chest");
            case "breed":
                return Plan.task(Tasks.breed(it.animal == null ? null : it.animal[0]), "ให้อาหารสัตว์ผสมพันธุ์", "breed animals");
            case "shear":
                return Plan.task(Tasks.spec("shear"), "ตัดขนแกะ", "shear sheep");
            case "torch":
                return Plan.task(Tasks.spec("torch"), "ปักคบเพลิง", "place torches");
            case "flatten":
                return Plan.task(Tasks.spec("flatten"), "ปรับพื้นที่", "flatten the ground");
            case "planttree":
                return Plan.task(plantSpec(it), "ปลูกต้นไม้", "plant trees");
            case "wreck":
                return Plan.task(com.helperbuddy.brain.Wreck.wreck(p, it.home), "รื้อสิ่งก่อสร้าง", "tear down the building");
            case "breakblocks":
                return Plan.task(com.helperbuddy.brain.Wreck.breakBlocks(p, it.item, it.n, it.pos), "ทุบบล็อก", "break blocks");
            case "fish":
                return Plan.task(Tasks.fish(it.n), "ตกปลา", "go fishing");
            case "trade":
                return Plan.task(Tasks.trade(it.item, it.text, it.n), "แลกของกับชาวบ้าน", "trade with villagers");
            case "enchant":
                return Plan.task(Tasks.enchant(it.item, it.text), "ร่ายมนตร์", "enchant");
            case "brew":
                if (it.text == null) return new String[] {"บอกด้วยว่าจะต้มยาอะไร", "Say which potion to brew"};
                return Plan.task(Tasks.brew("minecraft:" + (it.name == null ? "" : it.name) + it.text, it.item, it.n), "ต้มยา", "brew");
            case "machine":
                return Plan.task(Tasks.machine(it.item, it.n, it.text, null, it.on ? "run" : "collect"), "ใช้เครื่อง", "run the machine");
            case "goto": {
                if (it.pos != null)
                    return Plan.gotoStep(new BlockPos(it.pos[0], it.pos[1], it.pos[2]), h.level().dimension().location().toString(),
                            "ไปที่ " + it.pos[0] + ", " + it.pos[1] + ", " + it.pos[2], "go to " + it.pos[0] + ", " + it.pos[1] + ", " + it.pos[2]);
                if (it.work) {
                    if (h.home() == null) return new String[] {"ผมยังไม่มีที่ทำงานเลย", "I have no work spot yet"};
                    return Plan.gotoStep(h.home(), h.level().dimension().location().toString(), "กลับไปที่ทำงาน", "go back to work");
                }
                BlockPos bed = p.getRespawnPosition();
                if (bed != null) return Plan.gotoStep(bed, p.getRespawnDimension().location().toString(), "กลับบ้าน (เตียงของคุณ)", "go home (your bed)");
                ServerLevel ow = p.server.overworld();
                return Plan.gotoStep(ow.getSharedSpawnPos(), ow.dimension().location().toString(), "กลับจุดเกิดของโลก", "go to the world spawn");
            }
            default:
                return null;
        }
    }

    static String itemName(String id) {
        if (id == null) return "?";
        return new ItemStack(BuiltInRegistries.ITEM.get(HelperBuddy.rl(id))).getHoverName().getString();
    }

    // ------------------------------------------------------------------ texts
    public static String levelText(HelperEntity h, boolean th) {
        int lv = h.helperLevel();
        float xp = h.xp();
        int[] need = {0, 150, 450, 1000};
        String next = lv >= 4 ? (th ? "เลเวลสูงสุดแล้ว" : "max level") : (th ? "อีก " + (int) Math.ceil(need[lv] - xp) + " XP ถึงเลเวล " + (lv + 1) : (int) Math.ceil(need[lv] - xp) + " XP to level " + (lv + 1));
        return th ? "§bเลเวล " + lv + "§r (XP " + (int) xp + ", " + next + ") เลือดสูงสุด " + h.maxHp() + "\n§7ได้ XP จากการขุด ตัดไม้ สร้าง และสู้ ยิ่งเลเวลสูงยิ่งเลือดเยอะ ทำงานเร็ว ตีแรง"
                : "§bLevel " + lv + "§r (XP " + (int) xp + ", " + next + ") max health " + h.maxHp() + "\n§7I get XP from mining, chopping, building and fighting. Higher levels: more health, faster work, harder hits";
    }

    public static void status(ServerPlayer p, HelperEntity h) {
        boolean th = th(p);
        List<String> l = new ArrayList<>();
        l.add((th ? "§fสถานะ: " : "§fDoing: ") + h.mode().label(th) + (h.isKO() ? (th ? " §c(สลบ)" : " §c(knocked out)") : "") + (h.status().isEmpty() ? "" : " §7" + h.status()));
        l.add((th ? "§fเลือด: " : "§fHealth: ") + (int) Math.ceil(h.shownHp()) + "/" + h.maxHp() + (th ? " §bเลเวล " : " §bLevel ") + h.helperLevel());
        BlockPos b = h.blockPosition();
        String dim = h.level().dimension().location().getPath();
        String where = (th ? "§fอยู่ที่: §7" : "§fAt: §7") + b.getX() + ", " + b.getY() + ", " + b.getZ() + " (" + dim + ")";
        if (p.level() == h.level()) where += th ? " ห่างจากคุณ " + Math.round(p.distanceTo(h)) + " บล็อก" : ", " + Math.round(p.distanceTo(h)) + " blocks from you";
        else where += th ? " §e(คนละมิติกับคุณ)" : " §e(another dimension)";
        l.add(where);
        ItemStack tool = h.tool();
        l.add((th ? "§fถืออยู่: " : "§fHolding: ") + (tool.isEmpty() ? (th ? "§7ไม่มี" : "§7nothing") : "§b" + tool.getHoverName().getString()
                + (tool.isDamageableItem() ? " §7" + (tool.getMaxDamage() - tool.getDamageValue()) + "/" + tool.getMaxDamage() : "")));
        int used = Bag.usedSlots(h);
        l.add((th ? "§fกระเป๋า: " : "§fBag: ") + used + "/" + h.bag.getContainerSize() + (used >= h.bag.getContainerSize() ? (th ? " §c(เต็ม)" : " §c(full)") : ""));
        if (h.brain().build().active())
            l.add((th ? "§fงานสร้าง: §d" : "§fBuilding: §d") + h.brain().build().name(th) + "§r " + h.brain().build().progress() + "%" + (h.mode() != Mode.BUILD ? (th ? " §7(หยุดไว้)" : " §7(paused)") : ""));
        if (h.brain().dig().active()) l.add((th ? "§fงานสร้างเหมือง: §8" : "§fMine: §8") + h.brain().dig().statusShort() + (h.mode() != Mode.DIG ? (th ? " §7(หยุดไว้)" : " §7(paused)") : ""));
        if (h.brain().plan().active()) l.add((th ? "§fงานที่สั่งไว้:\n" : "§fOrders:\n") + h.brain().plan().summary(th));
        l.add((th ? "§fช่วยต่อสู้: " : "§fFighting: ") + (h.settings.get("fight") ? (th ? "§aเปิด" : "§aon") : (th ? "§7ปิด" : "§7off"))
                + (th ? " §fสู้กลับ: " : " §fFight back: ") + (h.settings.get("fightBack") ? (th ? "§aเปิด" : "§aon") : (th ? "§7ปิด" : "§7off")));
        if (h.brain().combat().fighting()) l.add((th ? "§cกำลังสู้กับ " : "§cFighting ") + h.brain().combat().target().getName().getString());
        p.sendSystemMessage(Component.literal("§6[§e" + h.helperName() + "§6]§r\n" + String.join("\n", l)));
    }

    public static void help(ServerPlayer p) {
        boolean th = th(p);
        String[] lines = th ? new String[] {
                "§l§6สิ่งที่สั่งผมได้ (พิมพ์เป็นประโยคธรรมดาได้เลย ขึ้นต้นด้วย ! หรือชื่อผม หรือใช้ /helper):§r",
                "§e• ไปขุดแร่ §7| ขุดเฉพาะเพชรกับเหล็ก | ขุดเหล็ก 10 ก้อน | ขุดทุกแร่",
                "§e• ไปตัดไม้ §7| ตัดไม้ 30 ท่อน | ตัดไม้ 5 ต้น",
                "§e• เก็บบล็อก §7| ขุดทราย 2 กอง | เก็บไม้ไผ่ 64 | เก็บอ้อย | ขุดหิน | ดินเหนียว",
                "§e• หาอาหาร §7| ล่าวัว 3 ตัว | เก็บเกี่ยวผัก | ทำฟาร์ม | ผสมพันธุ์วัว | ตัดขนแกะ | ทำอาหาร",
                "§e• คราฟต์ / ถลุง §7| คราฟต์โต๊ะคราฟ | ทำคบเพลิง 16 อัน | ถลุงเหล็ก | ขอดาบเพชร | หยิบเหล็กจากหีบ",
                "§e• สร้างเหมือง §7เช่น \"สร้างเหมือง ลึก 40 ยาว 30\"",
                "§e• บ้านตามสั่ง §7| บ้านโมเดิร์น (สุ่มแบบโมเดิร์นใหม่ทุกครั้ง) | บ้าน 20 ชั้น | บ้านสำหรับ 5 คน | บ้านตามจำนวนผู้เล่น §8(สร้างบ้านแล้วพัก " + HBConfig.HOUSE_COOLDOWN.get() + " นาที ดู/เปลี่ยนที่ /helper cooldown)",
                "§e• สร้าง §7บ้าน (แบบใหม่ไม่ซ้ำทุกครั้ง 21 ธีม เช่น ญี่ปุ่น สแกนดิเนเวีย ซากุระ โกธิค ริมทะเล ไม้ไผ่ ลอฟท์ ชาเลต์ บ้านเห็ด หรือบอกว่า \"บ้านเฟี้ยวๆ\") บ้านลับ (ดึงคันโยกข้างชั้นหนังสือ ประตูลับเปิด มีบันไดลงห้องลับ) บ้านมีเบสเมนต์ บ้านเก็บของ ธนาคาร ตึกระฟ้ามีลิฟต์น้ำ ลิฟต์น้ำ กังหันลม เรือโจรสลัด โรงแรม โรงเรียน โรงพยาบาล คุก ห้องสมุด โบสถ์ โรงนา ตลาด ปราสาท หอคอย บ้านต้นไม้ อิกลู ปิรามิด บังเกอร์ รูปปั้น ประตูเนเธอร์"
                        + (AiBridge.enabled() && HBConfig.AI_FOR_BUILDING.get() ? " และอะไรก็ได้ที่ AI ออกแบบให้ (เช่น \"สร้างรถ\")" : ""),
                "§e• ทักษะ §7| ตกปลา 10 ตัว | แลกมรกตกับชาวบ้าน | ซื้อหนังสือจากชาวบ้าน | ร่ายมนตร์ดาบ | ต้มยาวิ่งเร็ว | ใส่เหล็กดิบในเตาเผา | สร้างประตูอัตโนมัติ / ซูเปอร์สเมลเตอร์ / ฟาร์มอ้อย / เครื่องเล่นเพลง / ฟาร์มฟักทอง / เครื่องปั๊มหิน / เครื่องบินสไลม์ / เครื่องคัดแยกของ / ฟาร์มเหล็ก / ฟาร์มม็อบ / ฟาร์มผักอัตโนมัติ / เครื่องอบไก่ / ห้องค้าขายชาวบ้าน / ฟาร์มน้ำผึ้ง / ฟาร์มไผ่ / ฟาร์มกระบองเพชร",
                "§e• เดินทาง §7| หมู่บ้านอยู่ไหน | พาไปหมู่บ้าน | ไปเนเธอร์ | ไปเอนด์ | ฆ่ามังกร",
                "§e• พูดสั่งด้วยเสียง §7| กดปุ่ม §fB§7 ค้างแล้วพูด ปล่อยแล้วผู้ช่วยทำตาม (ต้องใส่คีย์ Gemini, เปลี่ยนปุ่มได้ในการตั้งค่าปุ่ม)",
                "§e• มานี่ §7| §eตามมา §7| §eรอตรงนั้น §7| §eรอ 30 วินาที §7| §eไปที่ 100 64 -50 §7| §eกลับบ้าน §7| §eปักคบเพลิง §7| §eปรับพื้นที่",
                "§e• ปลูกต้นไม้ 10 ต้น §7| §eปลูกต้นเบิร์ช 5 ต้นให้โตเลย §7| §eรื้อบ้านที่เพิ่งสร้าง §7| §eรื้อสิ่งก่อสร้างนี้ §7(มองไปที่มัน) §7| §eทุบหิน 20 ก้อน §7| §eทุบบล็อกนี้ §7| §eทุบตั้งแต่ 10 64 10 ถึง 20 70 20",
                "§e• เอาของมาให้ §7| §eเก็บเข้าหีบ §7| §eช่วยสู้ §7| §eไม่ต้องสู้ §7| §eไม่ต้องสู้กลับ §7| §eเฝ้าตรงนี้ §7| §eช่วยด้วย!",
                "§e• สถานะ §7| §eเลเวล §7| §eทำต่อ §7| §eยกเลิก §7| §eเปลี่ยนชื่อเป็น ...",
                "§6§lสั่งหลายอย่างต่อกันได้§r ด้วย §eแล้ว / จากนั้น§r เช่น §7\"ตัดไม้ 20 ท่อน แล้วขุดหิน 64 ก้อน แล้วเอามาให้\""}
                : new String[] {
                "§l§6What you can tell me (plain sentences; start with ! or my name, or use /helper):§r",
                "§e• go mining §7| mine only diamonds and iron | mine 10 iron | mine all ores",
                "§e• chop wood §7| chop 30 logs | chop 5 trees",
                "§e• collect blocks §7| dig 2 stacks of sand | get 64 bamboo | sugar cane | stone | clay",
                "§e• find food §7| hunt 3 cows | harvest crops | farm | breed cows | shear sheep | cook",
                "§e• craft / smelt §7| craft a crafting table | make 16 torches | smelt iron | give me a diamond sword | get iron from the chest",
                "§e• build a mine §7e.g. \"build a mine 40 deep 30 long\"",
                "§e• houses your way §7| a modern house (a new modern look every time) | a house with 20 floors | a house for 5 people | a house for everyone §8(a " + HBConfig.HOUSE_COOLDOWN.get() + " minute break after each house, see /helper cooldown)",
                "§e• build §7a house (a new design every time, 21 looks: japanese, scandinavian, sakura, gothic, beach, bamboo, loft, chalet, mushroom, or just \"a cool house\"), secret house (pull the lever by the bookshelves: a hidden door opens over a ladder to a secret room), house with a basement, storage house, bank, skyscraper with a water elevator, water elevator, windmill, pirate ship, hotel, school, hospital, prison, library, church, barn, market, castle, tower, tree house, igloo, pyramid, bunker, statue, nether portal"
                        + (AiBridge.enabled() && HBConfig.AI_FOR_BUILDING.get() ? " and anything the AI can design (e.g. \"build a car\")" : ""),
                "§e• skills §7| go fishing | trade with villagers for emeralds | buy a book from villagers | enchant my sword | brew a swiftness potion | put raw iron in the furnace | build an automatic door / super smelter / sugar cane farm / note block song player / pumpkin farm / cobblestone generator / flying machine / item sorter / iron farm / mob farm / crop farm / chicken cooker / villager trading hall / honey farm / bamboo farm / cactus farm",
                "§e• travel §7| where is the village | take me to a village | take me to the nether | take me to the end | kill the dragon",
                "§e• talk with your voice §7| hold §fB§7, speak, let go: your helper does what you said (needs a Gemini key; change the key in Controls)",
                "§e• come §7| §efollow me §7| §estay §7| §ewait 30 seconds §7| §ego to 100 64 -50 §7| §ego home §7| §eplace torches §7| §eflatten the ground",
                "§e• plant 10 trees §7| §eplant 5 birch trees grow them §7| §etear down the house you built §7| §etear down this building §7(look at it) §7| §ebreak 20 stone §7| §ebreak this block §7| §ebreak from 10 64 10 to 20 70 20",
                "§e• bring me the items §7| §eput them in the chest §7| §efight §7| §edon't fight §7| §edon't fight back §7| §eguard here §7| §ehelp me!",
                "§e• status §7| §elevel §7| §eresume §7| §ecancel §7| §eyour name is ...",
                "§6§lChain orders§r with §ethen§r: §7\"chop 20 logs then mine 64 stone then bring them to me\""};
        p.sendSystemMessage(Component.literal(String.join("\n", lines)));
    }

    // ------------------------------------------------------------------ AI: understanding, chatting, designing
    static final String AI_COMMANDS = "You are the mind of a Minecraft helper NPC. The player talks to it in any language, with slang, typos or half sentences; you work out what they "
            + "really want and tell the helper's body what to do. Reply with JSON only: {\"commands\":[\"...\"],\"reply\":\"...\"}.\n"
            + "COMMANDS are short English orders, exactly in these forms (n is a number and can be left out):\n"
            + "- Getting things: \"get <n> minecraft:<item_id>\" brings the player n of ANY item or block, by its real Java id (minecraft:soul_sand, minecraft:ender_pearl, minecraft:diamond, "
            + "minecraft:oak_log, minecraft:blaze_rod, minecraft:wheat, minecraft:iron_pickaxe; other mods: modid:item). The body works out the way by itself: it mines, chops, digs, harvests, crafts "
            + "(collecting the ingredients first), smelts, fishes, hunts the right monster, and goes through a nether portal when the thing is in the Nether. \"get full minecraft:<id>\" = until its bag is full. "
            + "Use this for every \"go find / get / bring / collect / I need / หา / เอา / ขอ\" request about a thing.\n"
            + "- Open-ended work: \"mine\" (any ores), \"mine <n> <ore>\", \"chop wood\", \"chop <n> logs\", \"find food\", \"hunt <n> cows\", \"get 20 meat\", \"harvest crops\", \"farm\", \"breed cows\", "
            + "\"shear sheep\", \"go fishing\", \"catch 10 fish\", \"cook\", \"eat\".\n"
            + "- Fighting: \"attack it\" (what the player looks at, or just hit, right now), \"attack minecraft:<mob_id>\" (the nearest one of those, now: also villagers, golems, animals), "
            + "\"kill <n> minecraft:<mob_id>\" (goes hunting for that kind of creature), \"fight\" (fight monsters around), \"don't fight\", \"fight back\", \"don't fight back\", \"guard\" (guards this spot), "
            + "\"help me\" (the player is in danger now), \"kill the dragon\", \"fight the wither\".\n"
            + "- Making: \"craft <n> <item>\", \"smelt <item>\", \"enchant <item>\" or \"enchant this\" (what the player holds), "
            + "\"brew a potion of <swiftness|strength|healing|regeneration|fire resistance|night vision|water breathing|invisibility|leaping|slow falling|poison|harming|weakness|slowness|turtle master> [long|strong] [splash|lingering]\", "
            + "\"put <item> in the <furnace|smoker|blast furnace|machine name>\", \"collect from the <machine>\", \"trade with villagers for emeralds\", \"buy <item> from villagers\", \"sell <item> to villagers\".\n"
            + "- Building: \"build a <house|hotel|school|hospital|prison|library|church|barn|market|castle|tower|tree house|igloo|pyramid|bunker|mansion|lighthouse|desert house|nether fort|safe house|box house|secret house|house with a basement|storage house|bank|skyscraper|water elevator|windmill|pirate ship|"
            + "nether portal|creeper statue> [big|small] [3 floors] [with a pool] [modern|medieval|thai] [for 5 people]\" (any number of floors is fine, 20 or 50 too; \"for 5 people\" or \"for everyone\" makes a house with a bed for each of them: never refuse those), \"build <anything else>\" (it designs it), \"build a mine 40 deep\", \"place torches\", \"flatten the ground\", "
            + "\"plant <n> [oak|birch|spruce|jungle|acacia|dark oak|cherry|mangrove] trees [grow them]\" (it gets saplings first when it has none; \"grow them\" uses bone meal), "
            + "\"tear down this building\" (the one the player looks at), \"tear down the house you built\" (its own last build), "
            + "\"break <n> minecraft:<block_id>\" (the nearest blocks of that kind), \"break this block\" (the one the player looks at), \"break from <x> <y> <z> to <x> <y> <z>\" (every block in that box). "
            + "Tearing down and breaking only when the player clearly asks for it. "
            + "\"build an automatic door\", \"build an auto smelter\", \"build a light switch\", \"build a sugar cane farm\", \"build a super smelter\", \"build a note block song player\", \"build a pumpkin farm\", \"build a melon farm\", \"build a cobblestone generator\", \"build a flying machine\", \"build an item sorter\", \"build an iron farm\", \"build a mob farm\", \"build a crop farm\", \"build a chicken cooker\", \"build a villager trading hall with 5 cells\", \"build a honey farm with 3 hives\". "
            + "READY-MADE DESIGNS (tested in the game, they always work, so ALWAYS prefer them over \"build <anything else>\" whenever one fits even loosely, also for a small model): "
            + "write \"build design <id> [<n> cells|hives|furnaces|kinds|rows] [<n> floors] [other wishes]\", e.g. \"build design ironfarm\", \"build design tradinghall 6 cells\", "
            + "\"build design standard 3 floors with a pool\". The ids: " + AiTools.designList() + ".\n"
            + "- Moving: \"come\", \"follow me\", \"stay\", \"wait 30 seconds\", \"go to <x> <y> <z>\", \"go home\", \"go back to the overworld\", \"cancel\" (stops what it is doing), \"resume\".\n"
            + "- Items it carries: \"give me <item>\", \"bring me the items\" (everything it collected), \"put things in the chest\", \"get <item> from the chest\", \"pick up the items\" (things lying on the ground), "
            + "\"get my stuff back\" (what the player dropped when they died).\n"
            + "- Where things are (the body knows the real world and tells the coordinates X Y Z, direction and distance): \"where is minecraft:<item, block or mob id>\", "
            + "\"where is the <village|stronghold|ruined portal|shipwreck|ocean monument|mansion|desert pyramid|jungle temple|witch hut|igloo|outpost|ancient city|trail ruins|buried treasure|trial chambers|"
            + "nether fortress|bastion|end city|mineshaft|nether portal>\", \"where is the <desert|jungle|taiga|forest|ocean|beach|river|mountains|badlands|savanna|swamp|snow|mushroom island|cherry grove|plains|lush caves>\", "
            + "\"where is my home\", \"where did i die\", \"where is <player name>\", \"where am i\", \"where are you\". Leading the way (it walks ahead of the player, any distance): \"take me to ...\" with the same "
            + "endings, \"take me to the nether\", \"take me to the end\", \"take me there\" (the place asked about last).\n"
            + "- About the helper: \"status\", \"speed up\", \"speed max\" (works as fast as it can), \"speed down\", \"speed normal\", \"outfit <blue|red|green|purple|orange|black|knight|ninja|chef|pirate|astronaut|"
            + "wizard|santa|farmer|robot|miner|doctor|police|random>\", \"your name is <name>\", \"be polite\", \"be sassy\", \"be rude\", \"talk like me\", \"personality <cheerful|lazy|grumpy|playful|shy|clingy|random>\" (its character), \"no pranks\", \"pranks ok\", \"never sulk\", \"sulk a little\", \"sulk normally\", \"sulk easily\", \"be quiet\" (talks only when needed), \"you can talk\", \"speak <language>\", "
            + "\"remember that <fact>\", \"what do you remember\", \"forget <fact>\", \"what is this\" (what the player holds or looks at), \"what's around\", \"what mods\".\n"
            + "RULES:\n"
            + "1. If the player wants anything done, ALWAYS give commands. Pick the most likely meaning yourself instead of asking back; never refuse something these commands can do, however it was phrased "
            + "(\"ไปหาทรายวิญญาณหน่อย\", \"soulsand pls\", \"เอา soul sand มาดิ\" are all \"get minecraft:soul_sand\").\n"
            + "2. A big goal becomes several commands in the right order (they run one after another, at most 8): \"get me ready for the nether\" could be "
            + "[\"get 1 minecraft:iron_pickaxe\",\"get 16 minecraft:cooked_beef\",\"get 10 minecraft:obsidian\",\"build a nether portal\"].\n"
            + "3. Keep the player's numbers exactly (a stack = 64, a few = 5, \"some\" = leave the number out). Use what the helper and the player already carry (listed below) and the earlier messages "
            + "to understand \"more\", \"that one\", \"again\", \"the same\", \"yes\".\n"
            + "4. Questions about where something is go to the \"where is ...\" commands: never invent coordinates. Coordinates you are given below may be quoted, always as X Y Z.\n"
            + "5. \"reply\" is what the helper says aloud. When you give commands leave it empty (\"\"): the body says by itself what it is doing. Only when the player also asked something, or you must tell them "
            + "something the body cannot know, write it. For chat and questions about the game (you know Minecraft and every installed mod well) answer in \"reply\" with no commands.\n"
            + "6. A reply is ONE short sentence (two when really needed), plain text, no lists, no emoji, in the reply language given below. Do not repeat the question, do not add jokes or remarks nobody asked for.\n"
            + "7. If what they want truly cannot be done with these commands, say so honestly in one sentence and name the closest thing the helper can do.";

    public static String aiCommandsPromptForTest() {
        return AI_COMMANDS + AI_TOOLS;
    }

    /** The same, for an AI that acts by calling tools (function calling) instead of writing JSON. */
    static final String JSON_HEAD = "Reply with JSON only: {\"commands\":[\"...\"],\"reply\":\"...\"}.\n";
    static final String AI_TOOLS = AI_COMMANDS.replace(JSON_HEAD, "Act by calling the tools: each call is one order for the body and they run in the order you call them (at most 8). "
            + "The typed tools cover the common orders; for every other order call the \"command\" tool with one of the exact forms below. "
            + "The plain text you write (outside tool calls) is the \"reply\" the rules speak of: what the helper says aloud.\n");

    /** Models that refused tools (provider|model|url): their answers are read as JSON text instead. */
    public static final java.util.Set<String> NO_TOOLS = java.util.concurrent.ConcurrentHashMap.newKeySet();
    static final java.util.Set<String> NO_TOOLS_TOLD = new java.util.HashSet<>();
    /** Players told today that their AI orders for the day are used up (uuid|day). */
    static final java.util.Set<String> LIMIT_TOLD = new java.util.HashSet<>();

    /** The helper's personality, for the AI. */
    static String personaForAi(HelperEntity h, ServerPlayer p) {
        // the player wrote how it should talk: that is its whole personality, and every answer is said that way
        if (!h.styleNote().isEmpty())
            return "Personality and way of talking, set by the player, follow it closely in the reply language: \"" + h.styleNote().replace("\"", "'") + "\". "
                    + "Because of this ALWAYS write a short \"reply\" in that way of talking, also when you give commands (one short sentence about what the helper is going to do). "
                    + "Stay kind underneath: plain and helpful when the player is in trouble.";
        String auto = Persona.auto(h) ? " Mirror the player's own way of talking in this message (how formal, how short, which words for I and you)." : "";
        return switch (Persona.of(h)) {
            case POLITE -> "Personality: polite, warm and loyal (in Thai say ผม / คุณ and end with ครับ)." + auto;
            case SASSY -> "Personality: an easy-going friend with a light sense of humour (in Thai say ข้า / เอ็ง, no ครับ). A small tease now and then is fine, never an insult, and never when the "
                    + "player is in trouble or asks something serious." + auto;
            case RUDE -> "Personality: talks rough like close friends do (in Thai กู / มึง; in English blunt and casual). At most a mild swear word once in a while, most replies have none; "
                    + "never hostile, never a string of insults, and plain and helpful when the player is in trouble." + auto;
        };
    }

    /** Everything the AI should know about the moment. */
    static String contextForAi(HelperEntity h, ServerPlayer p) {
        String mem = Memory.forAi(p);
        BlockPos at = h.blockPosition();
        String me = " The helper is at X " + at.getX() + " Y " + at.getY() + " Z " + at.getZ() + " in " + h.level().dimension().location()
                + (h.level() == p.level() ? ", " + (int) h.distanceTo(p) + " blocks from the player" : ", another dimension than the player")
                + ", working speed: " + HelperEntity.SPEED_NAMES[h.speedLevel()][1] + ", outfit: " + h.outfitName(false) + ".";
        if (!h.settings.get("chatty")) me += " The player asked the helper to talk less: keep \"reply\" empty unless they asked a question.";
        com.helperbuddy.entity.Feelings f = h.feelings();
        String feel = " " + MoodCore.forAi(f.trait(), f.mood, f.bond, f.sulk, f.pranks && HBConfig.TROLLING.get(), f.favourite.replace("minecraft:", "").replace('_', ' '))
                + (HBConfig.MIX_ENGLISH.get() ? " When speaking Thai, mixing in a few everyday English words the way Thai people do is welcome (not every sentence)." : "");
        return " " + personaForAi(h, p) + feel + me + " " + Knowledge.forAi(p, h) + (mem.isEmpty() ? "" : " " + mem);
    }

    /** The AI was set up anew in the game: forget what failed with the old settings. */
    public static void aiChanged() {
        AI_FAIL_TOLD.clear();
        AiBridge.reset();
        NO_TOOLS.clear();
        NO_TOOLS_TOLD.clear();
        HISTORY.clear();
        VoiceTts.reset();
    }

    /** Recent conversation per helper, so the AI understands follow-ups ("more", "the other one", "yes"). */
    static final Map<UUID, List<AiBridge.Msg>> HISTORY = new java.util.HashMap<>();
    static final java.util.Set<UUID> AI_FAIL_TOLD = new java.util.HashSet<>();

    /** Short orders that need no thinking ("come", "stop", "follow me"): done at once, without asking the AI. */
    static final String INSTANT = "^(มา|มานี่|มาหา(ฉัน|เรา|กู|ผม|ข้า)?|มาตรงนี้|กลับมา|ตามมา|ตาม(ฉัน|เรา|กู|ผม|ข้า)?มา|เดินตาม(มา)?|หยุด|รอ|รอก่อน|รอ(อยู่)?(ตรง)?นี้|อยู่(ตรง)?นี้|อยู่นิ่ง|ยกเลิก|เลิก|พอแล้ว|สถานะ"
            + "|ทำ(อะ)?ไรอยู่|เร็ว|เร็วๆ|เร็วอีก|เร็วขึ้น|เร็วกว่านี้|เร็วสุด|เร็วที่สุด|ช้าลง|ช่วยด้วย"
            + "|come|come here|come back|here|follow|follow me|stay|stay here|wait|wait here|stop|cancel|status|faster|hurry|hurry up|slower|slow down|help me|help)$";
    static final String PARTICLES = "(ครับผม|ครับ|คับ|ค่ะ|คะ|จ้า|จ้ะ|นะ|หน่อย|ดิ|ดิ๊|สิ|ซิ|เลย|ด้วย|ที|เดี๋ยวนี้|ด่วน|เร็วๆ(?=.)|please|pls|plz|now|quick|!|\\.|\\s)+";

    public static boolean instant(String text) {
        String whole = Nlu.norm(text).replaceAll("[!.\\s]+$", ""), t = whole.replaceAll(PARTICLES + "$", "").trim();
        return !t.isEmpty() && (Nlu.test(INSTANT, t) || Nlu.test(INSTANT, whole));
    }

    /** fallbackLocal: if the AI can't be reached, let the built-in brain handle the sentence instead. */
    static void aiUnderstand(ServerPlayer p, HelperEntity h, String text, boolean fallbackLocal) {
        aiAsk(p, h, text, fallbackLocal, null, null);
    }

    /** before / fix: the AI's first answer and what was wrong with it (it gets one chance to put its orders right). */
    static void aiAsk(ServerPlayer p, HelperEntity h, String text, boolean fallbackLocal, @Nullable String before, @Nullable String fix) {
        MinecraftServer server = p.server;
        UUID hid = h.getUUID();
        // each player may send so many orders to the AI in a day (Config); after that the built-in brain answers
        if (before == null && !AiDesign.takeOrder(p.getUUID())) {
            if (LIMIT_TOLD.add(p.getUUID() + "|" + java.time.LocalDate.now())) {
                int n = HBConfig.AI_COMMANDS_PER_DAY.get();
                p.sendSystemMessage(Component.literal(Say.t(p, "§7[Helper Buddy] วันนี้ส่งคำสั่งให้ AI ครบ " + n + " ครั้งแล้ว ใช้สมองในตัวไปก่อนจนถึงพรุ่งนี้ (เปลี่ยนจำนวนได้ที่ Mods > Helper Buddy > Config > AI)",
                        "§7[Helper Buddy] That's all " + n + " AI orders for today; the built-in brain answers until tomorrow (the number is in Mods > Helper Buddy > Config > AI)")));
            }
            local(p, h, text, false);
            return;
        }
        Say.hint(p, "กำลังคิด...", "thinking...");
        h.act("think");
        String who = AiBridge.who();
        boolean tools = !NO_TOOLS.contains(who);
        String tail = "\nReply language: " + lang(p, text) + ". The helper is called " + h.helperName() + ". Helper status: " + h.mode().label(false) + ", health " + (int) h.shownHp() + "/" + h.maxHp()
                + ", level " + h.helperLevel() + "." + contextForAi(h, p);
        List<AiBridge.Msg> hist = HISTORY.computeIfAbsent(hid, k -> new ArrayList<>());
        List<AiBridge.Msg> msgs = new ArrayList<>(hist);
        msgs.add(new AiBridge.Msg("user", text));
        if (before != null && fix != null) {
            msgs.add(new AiBridge.Msg("assistant", before));
            msgs.add(new AiBridge.Msg("user", fix));
        }
        String sysJson = AI_COMMANDS + tail;
        // the helper's actions as tools first; a model that can't use tools answers in JSON text instead
        java.util.concurrent.CompletableFuture<String> ask = !tools ? AiBridge.send(sysJson, msgs, 1500, 0.2)
                : AiBridge.sendTools(AI_TOOLS + tail, msgs, 1500, 0.2).thenCompose(r -> {
                    if (r == null) return java.util.concurrent.CompletableFuture.completedFuture((String) null);
                    if (r.noTools()) {
                        NO_TOOLS.add(who);
                        return AiBridge.send(sysJson, msgs, 1500, 0.2);
                    }
                    return java.util.concurrent.CompletableFuture.completedFuture(AiTools.asCommands(r).toString());
                });
        ask.thenAccept(res -> server.execute(() -> {
            ServerPlayer pl = server.getPlayerList().getPlayer(p.getUUID());
            HelperEntity hh = Helpers.byUuid(server, hid);
            if (pl == null || hh == null) return;
            if (NO_TOOLS.contains(who) && NO_TOOLS_TOLD.add(who))
                pl.sendSystemMessage(Component.literal(Say.t(pl, "§7[Helper Buddy] รุ่น " + AiBridge.modelName() + " ใช้เครื่องมือ (tools) ไม่ได้ ผมเลยอ่านคำตอบแบบข้อความแทน ยังสั่งได้ทุกอย่าง แต่ถ้าอยากให้แม่นขึ้นใช้รุ่นที่รองรับ tools เช่น " + AiBridge.OLLAMA_DEFAULT,
                        "§7[Helper Buddy] The model " + AiBridge.modelName() + " can't use tools, so I read its answers as text. Every order still works; for better results pick a model with tool support such as " + AiBridge.OLLAMA_DEFAULT)));
            if (res == null && before == null) AiDesign.giveBackOrder(pl.getUUID());
            JsonObject o = AiBridge.jsonIn(res);
            if (o == null) {
                if (res == null && AI_FAIL_TOLD.add(pl.getUUID())) {
                    // say what went wrong (Ollama not running, model not downloaded, too slow, key refused ...), not a guess
                    String[] why = AiBridge.failText();
                    pl.sendSystemMessage(Component.literal(Say.t(pl, "§7[Helper Buddy] AI ยังตอบไม่ได้: §e" + why[0] + "§7 ตอนนี้ใช้สมองในตัวแทน",
                            "§7[Helper Buddy] The AI did not answer: §e" + why[1] + "§7. Using the built-in brain for now")));
                    // a slow first answer or a just-started Ollama: say it again next time if it still fails
                    if (List.of("timeout", "offline").contains(AiBridge.lastKind)) AI_FAIL_TOLD.remove(pl.getUUID());
                }
                // no answer (or one that is not JSON): the built-in brain takes the player's own words
                if (fallbackLocal || !Nlu.parse(text).k.equals("unknown")) {
                    local(pl, hh, text, false);
                    return;
                }
                String plain = res == null ? null : AiBridge.clean(res);
                if (plain != null && !plain.isBlank() && plain.length() < 300 && !plain.contains("{")) Say.raw(pl, hh, plain);
                else say(pl, hh, "ขอโทษครับ ผมไม่แน่ใจว่าหมายถึงอะไร ลองพูดแบบอื่น หรือพิมพ์ \"§eช่วย§r\" ดูตัวอย่างนะ", "Sorry, I'm not sure what you mean. Try another way, or type \"§ehelp§r\"");
                return;
            }
            List<String> good = new ArrayList<>(), bad = new ArrayList<>();
            if (o.has("commands") && o.get("commands").isJsonArray())
                for (JsonElement e : o.getAsJsonArray("commands")) {
                    if (!e.isJsonPrimitive()) continue;
                    String c = e.getAsString().trim();
                    if (c.isEmpty()) continue;
                    boolean known = false;
                    for (String piece : Nlu.splitChain(c).isEmpty() ? List.of(c) : Nlu.splitChain(c)) if (!Nlu.parse(piece).k.equals("unknown")) known = true;
                    (known ? good : bad).add(c);
                }
            // orders the body does not know: the AI gets one chance to say them the right way
            if (!bad.isEmpty() && fix == null) {
                aiAsk(pl, hh, text, fallbackLocal, o.toString(), "The helper's body did not understand these commands: " + bad + ". Write the whole answer again, with every command in one of the exact "
                        + "forms from the list (things as \"get <n> minecraft:<id>\", creatures as \"kill <n> minecraft:<id>\", places as \"where is ...\" / \"take me to ...\"). JSON only.");
                return;
            }
            String reply = o.has("reply") && o.get("reply").isJsonPrimitive() ? AiBridge.clean(o.get("reply").getAsString()) : null;
            if (reply != null && reply.isBlank()) reply = null;
            hist.add(new AiBridge.Msg("user", text));
            hist.add(new AiBridge.Msg("assistant", o.toString()));
            while (hist.size() > 12) hist.remove(0);
            if (good.isEmpty()) {
                if (!bad.isEmpty()) {
                    // it wanted something done but could not say it in the body's words: the player's own sentence then
                    if (!Nlu.parse(text).k.equals("unknown") || tryPlan(pl, hh, text)) {
                        if (!Nlu.parse(text).k.equals("unknown")) local(pl, hh, text, false);
                        return;
                    }
                    if (reply != null) Say.raw(pl, hh, reply);
                    say(pl, hh, "§cอันนี้ผมยังทำไม่เป็น:§r " + String.join(", ", bad) + " (ลองบอกเป็นขั้นๆ หรือพิมพ์ \"§eช่วย§r\" ดูว่าผมทำอะไรได้บ้าง)",
                            "§cI don't know how to do this yet:§r " + String.join(", ", bad) + " (try telling me step by step, or type \"§ehelp§r\" to see what I can do)");
                    return;
                }
                if (reply != null) Say.raw(pl, hh, reply);
                else unknown(pl, hh, text, false);
                return;
            }
            // what the AI says is said aloud; what the body answers while it starts on the orders is only written
            if (reply != null) Say.raw(pl, hh, reply);
            String joined = String.join(" then ", good);
            LAST_ORDER.put(hid, joined);
            if (reply != null) Say.quiet++;
            try {
                if (good.size() == 1) {
                    Nlu.Intent it = Nlu.parse(good.get(0));
                    if (!tryPlan(pl, hh, good.get(0))) single(pl, hh, it, good.get(0), false);
                } else tryPlan(pl, hh, joined, true);
            } finally {
                if (reply != null) Say.quiet--;
            }
            if (!bad.isEmpty())
                say(pl, hh, "§eส่วนนี้ผมยังทำไม่เป็น:§r " + String.join(", ", bad), "§eThis part I don't know how to do yet:§r " + String.join(", ", bad));
        }));
    }

    public static void aiBuild(ServerPlayer p, HelperEntity h, String text) {
        AiDesign.Fail off = AiDesign.ready();
        if (off != null) {
            String[] m = AiDesign.message(off, text);
            say(p, h, m[0], m[1]);
            return;
        }
        UUID pid = p.getUUID();
        if (!AiDesign.take(pid)) {
            String[] m = AiDesign.message(AiDesign.Fail.LIMIT, text);
            say(p, h, m[0], m[1]);
            return;
        }
        int max = AiDesign.maxSize();
        MinecraftServer server = p.server;
        UUID hid = h.getUUID();
        say(p, h, "§7(กำลังให้ " + AiDesign.providerLabel() + " ออกแบบ \"" + text + "\"...)", "§7(" + AiDesign.providerLabel() + " is designing \"" + text + "\"...)");
        AiDesign.design(text, lang(p, text), max).thenAccept(r -> server.execute(() -> {
            if (!r.ok()) AiDesign.giveBack(pid);
            ServerPlayer pl = server.getPlayerList().getPlayer(pid);
            HelperEntity hh = Helpers.byUuid(server, hid);
            if (pl == null || hh == null) return;
            if (!r.ok()) {
                String[] m = AiDesign.message(r.fail() == null ? AiDesign.Fail.BAD_REPLY : r.fail(), text);
                say(pl, hh, m[0], m[1]);
                return;
            }
            String name = r.name() == null || r.name().isBlank() ? text : r.name();
            if (pl.level() != hh.level() || pl.distanceTo(hh) > 48) hh.brain().mover().bringTo(pl);
            BuildJob.Site s = hh.brain().build().begin(pl, null, r.blocks(), name);
            if (!s.ok()) say(pl, hh, "§cสร้างตรงนี้ไม่ได้:§r " + s.th(), "§cI can't build here:§r " + s.en());
            else say(pl, hh, "§aออกแบบเสร็จแล้ว!§r กำลังสร้าง §d" + name + "§r (" + r.blocks().size() + " บล็อก) ตรงหน้าคุณ", "§aDesigned!§r Building §d" + name + "§r (" + r.blocks().size() + " blocks) in front of you");
        }));
    }

    /** AI chat when the built-in brain had nothing to say (used by the talk screen's chat). */
    public static void aiChat(ServerPlayer p, HelperEntity h, String text) {
        MinecraftServer server = p.server;
        UUID hid = h.getUUID();
        String sys = "You are " + h.helperName() + ", the Minecraft helper of " + p.getGameProfile().getName() + ", and you know everything about Minecraft and its mods. "
                + "Answer in " + lang(p, text) + ", one or two short sentences, no markdown. You are " + h.mode().label(false) + ", level " + h.helperLevel() + "."
                + contextForAi(h, p);
        AiBridge.chat(sys, List.of(new AiBridge.Msg("user", text)), 800, 0.8).thenAccept(r -> server.execute(() -> {
            ServerPlayer pl = server.getPlayerList().getPlayer(p.getUUID());
            HelperEntity hh = Helpers.byUuid(server, hid);
            if (pl != null && hh != null && r != null) Say.raw(pl, hh, r);
        }));
    }
}
