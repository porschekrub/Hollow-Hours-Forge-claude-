package com.helperbuddy.talk;

import com.helperbuddy.entity.HelperEntity;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Messages from a helper to its owner, in the language of the owner's game: Thai when the game is set to Thai, English for everything else. */
public final class Say {
    private Say() {}

    /** The language a player told the helpers to speak ("th" / "en"), kept even when the memory is off. */
    static final Map<UUID, String> SPEAK = new HashMap<>();

    /** What the player picked: "th", "en", a language's English name, "auto" (whatever they write in) or "" (nothing picked). */
    public static String chosen(@Nullable Player p) {
        if (!(p instanceof ServerPlayer sp)) return "";
        String s = SPEAK.get(sp.getUUID());
        if (s == null) {
            s = Memory.on() && Memory.of(sp).lang != null ? Memory.of(sp).lang : "";
            SPEAK.put(sp.getUUID(), s);
        }
        return s;
    }

    /**
     * The language the helpers speak to this player: "th", "en", a language's English name, or "" = whatever language
     * the player writes in. Nothing picked: the game's language (English, unless the game is set to Thai).
     */
    public static String speak(@Nullable Player p) {
        if (!(p instanceof ServerPlayer)) return "";
        String s = chosen(p);
        if (s.equals("auto")) return "";
        if (s.isEmpty()) return gameThai(p) ? "th" : "en";
        return s;
    }

    public static void setSpeak(ServerPlayer p, String lang) {
        SPEAK.put(p.getUUID(), lang);
        if (Memory.on()) {
            Memory.of(p).lang = lang;
            Memory.dirty = true;
        }
    }

    /** Thai when the player told the helpers to speak Thai, or their game is set to Thai; English otherwise (the built-in lines know only these two). */
    public static boolean thai(@Nullable Player p) {
        String s = speak(p);
        if (s.equals("th")) return true;
        if (!s.isEmpty()) return false;
        return gameThai(p);
    }

    /** The game's own language is Thai (menus and screens follow this, whatever the helpers were told to speak). */
    public static boolean gameThai(@Nullable Player p) {
        return p instanceof ServerPlayer sp && sp.getLanguage() != null && sp.getLanguage().toLowerCase().startsWith("th");
    }

    public static String t(@Nullable Player p, String th, String en) {
        return thai(p) ? th : en;
    }

    public static MutableComponent lit(String s) {
        return Component.literal(s);
    }

    public static MutableComponent item(Item item) {
        return Component.translatable(item.getDescriptionId()).withStyle(ChatFormatting.AQUA);
    }

    public static MutableComponent item(ItemStack st) {
        return st.getHoverName().copy().withStyle(ChatFormatting.AQUA);
    }

    /** "[Buddy] message" */
    public static void to(@Nullable Player p, HelperEntity h, Component msg) {
        if (p == null) return;
        MutableComponent head = Component.literal("[").withStyle(ChatFormatting.GOLD)
                .append(Component.literal(h.helperName()).withStyle(ChatFormatting.YELLOW))
                .append(Component.literal("] ").withStyle(ChatFormatting.GOLD));
        p.sendSystemMessage(head.append(msg));
    }

    /** While > 0 the helper's lines are written but not spoken (it has just said something aloud). */
    static int quiet;
    /** While set, the lines a helper says are kept here as well (what its body answered to an order of the AI). */
    @Nullable
    static java.util.List<String> heard;

    /** Bad news, danger, a long explanation: said straight, without teasing on top. */
    static boolean serious(Player p, HelperEntity h, String line) {
        if (line.contains("§c") || line.indexOf('\n') >= 0 || line.length() > 90) return true;
        if (p.getHealth() <= 8 || h.isKO()) return true;
        return h.brain().combat().fighting();
    }

    /** A line in the helper's own way of talking (polite / sassy / rude), spoken with its voice. */
    public static void to(@Nullable Player p, HelperEntity h, String th, String en) {
        if (p == null) return;
        Persona.Style st = Persona.of(h);
        boolean thai = thai(p);
        boolean plain = !h.settings.get("chatty") || serious(p, h, thai ? th : en);
        String line = thai ? Persona.th(st, th, Persona.R, plain) : Persona.en(st, en, Persona.R, plain);
        if (thai && !plain && com.helperbuddy.config.HBConfig.MIX_ENGLISH.get()) line = MoodCore.mixEnglish(line, Persona.R, 0.15f);
        emit(p, h, line);
    }

    /** A line exactly as given (the AI already wrote it in the helper's style). */
    public static void raw(@Nullable Player p, HelperEntity h, String text) {
        if (p == null) return;
        emit(p, h, text);
    }

    static void emit(Player p, HelperEntity h, String line) {
        to(p, h, Component.literal(line));
        if (heard != null) heard.add(line);
        if (quiet == 0) Voice.speak(p, h, line);
    }

    /** A small grey note above the hotbar (not chat, not spoken): "thinking..." */
    public static void hint(@Nullable Player p, String th, String en) {
        if (p instanceof ServerPlayer sp) sp.displayClientMessage(Component.literal(t(p, th, en)).withStyle(ChatFormatting.GRAY), true);
    }

    /** (the server smoke test: what a helper without an owner would have said goes to the log) */
    public static final boolean LOG_UNHEARD = Boolean.getBoolean("helperbuddy.smoketest");

    public static void owner(HelperEntity h, String th, String en) {
        Player p = h.owner();
        if (p != null) to(p, h, th, en);
        else if (LOG_UNHEARD) com.helperbuddy.HelperBuddy.LOG.info("[{} says] {}", h.helperName(), en);
    }

    public static void owner(HelperEntity h, Component msg) {
        Player p = h.owner();
        if (p != null) to(p, h, msg);
        else if (LOG_UNHEARD) com.helperbuddy.HelperBuddy.LOG.info("[{} says] {}", h.helperName(), msg.getString());
    }

    /** Rate limited message to the owner. */
    public static void notify(HelperEntity h, String key, int cooldownTicks, String th, String en) {
        if (!h.brain().cooldown("msg:" + key, cooldownTicks)) return;
        owner(h, th, en);
    }

    public static void notify(HelperEntity h, String key, int cooldownTicks, Component msg) {
        if (!h.brain().cooldown("msg:" + key, cooldownTicks)) return;
        owner(h, msg);
    }

    /** Builds "text1 <item> text2" for the owner's language. */
    public static MutableComponent mix(@Nullable Player p, String th, String en, Object... parts) {
        String s = t(p, th, en);
        MutableComponent out = Component.empty();
        int i = 0;
        int idx;
        int start = 0;
        while ((idx = s.indexOf("{}", start)) >= 0) {
            out.append(Component.literal(s.substring(start, idx)));
            if (i < parts.length) {
                Object o = parts[i++];
                if (o instanceof Component c) out.append(c);
                else if (o instanceof Item it) out.append(item(it));
                else if (o instanceof ItemStack st) out.append(item(st));
                else out.append(Component.literal(String.valueOf(o)));
            }
            start = idx + 2;
        }
        out.append(Component.literal(s.substring(start)));
        return out;
    }
}
