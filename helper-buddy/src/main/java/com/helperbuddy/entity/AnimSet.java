package com.helperbuddy.entity;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/**
 * Which animation Helper Buddy plays. Every kind of action has several variants and the pick avoids the ones played
 * last, so it rarely does the same move twice in a row; idle, walk, run and sit change style every so often; while it
 * stands around it now and then fidgets (stretch, yawn, air guitar, moonwalk ...). Plain Java, so it can be tested
 * without the game. The names are the part after "animation.helper." in helper.animation.json.
 */
public final class AnimSet {
    public static final String PREFIX = "animation.helper.";

    /** Kind of action -> its variants. */
    public static final Map<String, String[]> ACTIONS = new LinkedHashMap<>();
    static {
        ACTIONS.put("hello", new String[] {"hello_jump", "hello_bow", "hello_salute", "hello_spin", "wave_both"});
        ACTIONS.put("wave", new String[] {"wave", "wave_both", "wave_tiny"});
        ACTIONS.put("cheer", new String[] {"cheer", "cheer_pump", "cheer_clap", "cheer_flip", "cheer_dance"});
        ACTIONS.put("swing", new String[] {"swing", "swing_side", "swing_big"});
        ACTIONS.put("mine", new String[] {"mine_a", "mine_b"});
        ACTIONS.put("chop", new String[] {"chop_a", "chop_b"});
        ACTIONS.put("dig", new String[] {"dig_a", "dig_b"});
        ACTIONS.put("place", new String[] {"place", "place_left", "place_crouch"});
        ACTIONS.put("attack", new String[] {"attack", "attack_upper", "attack_spin"});
        ACTIONS.put("shoot", new String[] {"shoot"});
        ACTIONS.put("eat", new String[] {"eat", "eat_nom"});
        ACTIONS.put("jump", new String[] {"jump_tuck", "jump_star"});
        ACTIONS.put("hurt", new String[] {"hurt_a", "hurt_b"});
        ACTIONS.put("refuse", new String[] {"refuse_cross", "refuse_hand", "no_shake"});
        ACTIONS.put("grumble", new String[] {"grumble", "tap_foot"});
        ACTIONS.put("sulk", new String[] {"sulk_turn", "sulk_pout"});
        ACTIONS.put("gift", new String[] {"gift_hug", "gift_spin", "cheer_clap"});
        ACTIONS.put("laugh", new String[] {"laugh_belly", "laugh_point", "giggle"});
        ACTIONS.put("giggle", new String[] {"giggle"});
        ACTIONS.put("think", new String[] {"think", "scratch_head"});
        ACTIONS.put("yes", new String[] {"yes_nod", "yes_thumbs", "salute_quick"});
        ACTIONS.put("no", new String[] {"no_shake", "refuse_hand"});
        ACTIONS.put("point", new String[] {"point"});
        ACTIONS.put("beckon", new String[] {"beckon"});
        ACTIONS.put("boo", new String[] {"boo"});
        ACTIONS.put("scared", new String[] {"scared"});
        ACTIONS.put("bow", new String[] {"bow", "hello_bow"});
        ACTIONS.put("beg", new String[] {"beg"});
        ACTIONS.put("craft", new String[] {"craft"});
        ACTIONS.put("fish", new String[] {"fish_cast"});
        ACTIONS.put("plant", new String[] {"plant", "place_crouch"});
        ACTIONS.put("spin", new String[] {"spin", "gift_spin"});
        ACTIONS.put("dance", new String[] {"cheer_dance", "air_guitar", "moonwalk"});
        ACTIONS.put("tease", new String[] {"raspberry", "come_at_me", "peekaboo", "laugh_point"});
        ACTIONS.put("flex", new String[] {"flex"});
    }

    /** Little things it does on its own while it stands around. */
    public static final String[] FIDGETS = {"stretch", "yawn", "scratch_head", "look_around", "check_backpack", "shrug", "kick_pebble", "sneeze",
            "antenna_wiggle", "spin", "flex", "air_guitar", "juggle", "peekaboo", "yoga", "salute_quick", "tap_foot", "moonwalk", "raspberry", "think",
            "cheer_dance"};

    public static final String[] IDLES = {"idle", "idle_sway", "idle_hands_back", "idle_arms_crossed", "idle_bob"};
    public static final String[] WALKS = {"walk", "walk_skip", "walk_swagger", "walk_tiptoe"};
    public static final String[] RUNS = {"run", "run_ninja", "run_happy"};
    public static final String[] SITS = {"sit", "sit_swing"};
    /** Running ahead while it shows the owner the way. */
    public static final String LEAD = "lead";

    private AnimSet() {}

    /** Every action variant (registered on the action controller). */
    public static Set<String> actionAnims() {
        Set<String> s = new LinkedHashSet<>();
        for (String[] v : ACTIONS.values()) for (String a : v) s.add(a);
        return s;
    }

    /** Every animation name the entity uses. */
    public static Set<String> allAnims() {
        Set<String> s = new LinkedHashSet<>(actionAnims());
        for (String[] a : new String[][] {FIDGETS, IDLES, WALKS, RUNS, SITS, {LEAD, "ko", "swim", "work"}}) for (String n : a) s.add(n);
        return s;
    }

    /** The kind for an action name: a kind itself, or the kind a variant belongs to. null when unknown. */
    public static String kindOf(String what) {
        if (what == null) return null;
        if (ACTIONS.containsKey(what)) return what;
        for (Map.Entry<String, String[]> e : ACTIONS.entrySet()) for (String a : e.getValue()) if (a.equals(what)) return e.getKey();
        return null;
    }

    /** A variant of `kind` that is not among the last ones played (most recent first in `recent`, which this updates). */
    public static String pick(String kind, Random r, Deque<String> recent, int keep) {
        String[] v = ACTIONS.get(kind);
        if (v == null || v.length == 0) return null;
        return pickFrom(v, r, recent, keep);
    }

    /** Picks from `options`, skipping the last ones played; never the very last one when there is a choice. */
    public static String pickFrom(String[] options, Random r, Deque<String> recent, int keep) {
        List<String> c = new ArrayList<>();
        for (String o : options) if (!recent.contains(o)) c.add(o);
        if (c.isEmpty()) for (String o : options) if (!o.equals(recent.peekFirst())) c.add(o);
        if (c.isEmpty()) c.add(options[0]);
        String got = c.get(r.nextInt(c.size()));
        recent.remove(got);
        recent.addFirst(got);
        while (recent.size() > keep) recent.removeLast();
        return got;
    }

    /** Another index into an array of `len` styles, never the same as `prev` when there is a choice. */
    public static int nextStyle(int len, int prev, Random r) {
        if (len <= 1) return 0;
        if (prev < 0 || prev >= len) return r.nextInt(len);
        int n = r.nextInt(len - 1);
        return n >= prev ? n + 1 : n;
    }

    /** How long a style lasts before it changes (ticks). */
    public static int styleTicks(Random r) {
        return 240 + r.nextInt(360);
    }

    /** Ticks until the next fidget. */
    public static int fidgetTicks(Random r) {
        return 120 + r.nextInt(200);
    }

    /** A fresh history for the picks above. */
    public static Deque<String> history() {
        return new ArrayDeque<>();
    }
}
